"""Bake alternate static draw batches for the tactical overview."""
import argparse
from collections import defaultdict
from copy import deepcopy
import io
import json
import math
from pathlib import Path

import numpy as np
from PIL import Image

from build_curtain_masonry import surface


GAME = Path(__file__).resolve().parents[2]
SCENE = Path("scene_new")


def placed_primitives(model):
    def walk(index, rotation, offset):
        node = model.d["nodes"][index]
        assert "matrix" not in node and node.get("scale", [1, 1, 1]) == [1, 1, 1]
        x, y, z, w = node.get("rotation", (0, 0, 0, 1))
        assert x == z == 0
        r = np.array(((1 - 2*y*y, 0, 2*y*w), (0, 1, 0), (-2*y*w, 0, 1 - 2*y*y)))
        offset = rotation @ node.get("translation", (0, 0, 0)) + offset
        rotation = rotation @ r
        if "mesh" in node:
            for primitive in model.d["meshes"][node["mesh"]]["primitives"]:
                attrs = {}
                for key, i in primitive["attributes"].items():
                    source = model.d["accessors"][i]
                    assert source["componentType"] == 5126 and not source.get("normalized")
                    arr = model.read(i)
                    if key == "POSITION":
                        arr = arr @ rotation.T + offset
                    elif key == "NORMAL":
                        arr = arr @ rotation.T
                    elif key == "TANGENT":
                        arr[:, :3] = arr[:, :3] @ rotation.T
                    attrs[key] = arr
                assert primitive.get("mode", 4) == 4
                idx = (model.read(primitive["indices"]) if "indices" in primitive
                       else np.arange(len(attrs["POSITION"]))).reshape(-1, 3)
                yield primitive["material"], attrs, idx
        for child in node.get("children", []):
            yield from walk(child, rotation, offset)

    for node in model.d["scenes"][model.d.get("scene", 0)]["nodes"]:
        yield from walk(node, np.eye(3), np.zeros(3))


def material_key(src, index):
    mat = deepcopy(src.d["materials"][index])
    for group in (mat, mat["pbrMetallicRoughness"]):
        for key, tex in group.items():
            if key.endswith("Texture"):
                tex["index"] = src.d["textures"][tex["index"]]
    return json.dumps(mat, sort_keys=True)


def copy_images(source, output):
    for name in ("samplers", "textures"):
        output.d[name] = deepcopy(source.d[name])
    output.d["images"] = deepcopy(source.d["images"])
    for image in output.d["images"]:
        view = source.d["bufferViews"][image["bufferView"]]
        start = view.get("byteOffset", 0)
        image["bufferView"] = output.view(source.buf[start:start+view["byteLength"]])


def emit(output, groups):
    primitives = []
    for material, chunks in groups:
        indices, offset = [], 0
        for attrs, idx in chunks:
            indices.append(idx.astype(np.uint32).ravel() + offset)
            offset += len(attrs["POSITION"])
        buffers = {
            key: output.acc(np.concatenate([a[key] for a, _ in chunks]), f"VEC{value.shape[1]}")
            for key, value in chunks[0][0].items()
        }
        primitives.append({
            "attributes": buffers, "indices": output.acc(np.concatenate(indices), "SCALAR", 5125),
            "material": material,
        })
    output.d["nodes"] = [{"mesh": 0}]
    output.d["meshes"] = [{"primitives": primitives}]


def decor(output):
    source = surface.GLB(GAME / SCENE / "static-decor.glb")
    out = surface.GLB()
    copy_images(source, out)
    groups = defaultdict(list)
    before = 0
    for index, attrs, faces in placed_primitives(source):
        groups[(material_key(source, index), tuple(sorted(attrs)))].append((index, attrs, faces))
        before += len(faces)
    draws = []
    for group in groups.values():
        out.d["materials"].append(deepcopy(source.d["materials"][group[0][0]]))
        draws.append((len(draws), [(attrs, idx) for _, attrs, idx in group]))
    emit(out, draws)
    assert sum(out.d["accessors"][p["indices"]]["count"] // 3
               for p in out.d["meshes"][0]["primitives"]) == before
    out.save(output / "overview-static-decor.glb")
    return {"triangles": before, "before_draws": len(source.d["meshes"]), "after_draws": len(draws)}


def clip(poly, axis, cut, direction):
    result = []
    for a, b in zip(poly, poly[1:] + poly[:1]):
        da, db = (a[axis] - cut) * direction, (b[axis] - cut) * direction
        if da >= 0:
            result.append(a)
        if (da < 0 < db) or (db < 0 < da):
            result.append(a + (b - a) * (da / (da - db)))
    return result


def tile_faces(triangle, origin, size):
    lo, hi = triangle[:, 6:8].min(0), triangle[:, 6:8].max(0)
    x0, z0 = np.floor(lo).astype(int)
    x1, z1 = np.maximum(np.ceil(hi).astype(int), (x0 + 1, z0 + 1))
    for x in range(x0, x1):
        for z in range(z0, z1):
            poly = list(triangle)
            for axis, cut, direction in ((6, x, 1), (6, x+1, -1), (7, z, 1), (7, z+1, -1)):
                poly = clip(poly, axis, cut, direction)
                if len(poly) < 3:
                    break
            for i in range(1, len(poly)-1):
                a, b, c = poly[0], poly[i], poly[i+1]
                if np.linalg.norm(np.cross(b[:3]-a[:3], c[:3]-a[:3])) > 1.e-10:
                    tri = np.array((a, b, c))
                    tri[:, 6:8] = (origin + 192 * (tri[:, 6:8] - (x, z))) / size
                    yield tri


def area(triangles):
    return np.linalg.norm(np.cross(triangles[:, 1, :3] - triangles[:, 0, :3],
                                   triangles[:, 2, :3] - triangles[:, 0, :3]), axis=1).sum() * .5


def floors(output):
    source = surface.GLB(GAME / SCENE / "static-floor.glb")
    out = surface.GLB()
    size = (2048, 1024)
    atlas = Image.new("RGBA", size)
    origins = {}
    for i, mat in enumerate(source.d["materials"]):
        pbr = mat["pbrMetallicRoughness"]
        texture = source.d["textures"][pbr["baseColorTexture"]["index"]]
        assert mat["doubleSided"] and pbr["roughnessFactor"] == .92 and pbr["metallicFactor"] == 0
        assert source.d["samplers"][texture["sampler"]] == {
            "magFilter": 9729, "minFilter": 9987, "wrapS": 10497, "wrapT": 10497,
        }
        image = source.d["images"][texture["source"]]
        view = source.d["bufferViews"][image["bufferView"]]
        start = view.get("byteOffset", 0)
        pixels = np.array(Image.open(io.BytesIO(source.buf[start:start+view["byteLength"]])).convert("RGBA"))
        assert pixels.shape == (192, 192, 4) and i < 32
        gx, gy = i % 8 * 256, i // 8 * 256
        atlas.paste(Image.fromarray(np.pad(pixels, ((32,32), (32,32), (0,0)), mode="wrap")), (gx, gy))
        origins[i] = np.array((gx + 32, gy + 32))
    out.texture(atlas)
    out.d["samplers"][0] = {"magFilter": 9729, "minFilter": 9987, "wrapS": 33071, "wrapT": 33071}
    output_faces, source_count, source_area = [], 0, 0.
    for material, attrs, indices in placed_primitives(source):
        packed = np.column_stack((attrs["POSITION"], attrs["NORMAL"], attrs["TEXCOORD_0"]))
        triangles = packed[indices]
        source_count += len(triangles)
        source_area += area(triangles)
        for triangle in triangles:
            output_faces.extend(tile_faces(triangle, origins[material], size))
    faces = np.array(output_faces)
    assert abs(area(faces) - source_area) < .0001
    vertices, ids = np.unique(faces.reshape(-1, 8).astype(np.float32), axis=0, return_inverse=True)
    attrs = {"POSITION": vertices[:, :3], "NORMAL": vertices[:, 3:6], "TEXCOORD_0": vertices[:, 6:8]}
    emit(out, [(0, [(attrs, ids)])])
    out.save(output / "overview-static-floor.glb")
    return {"before_draws": len(source.d["meshes"]), "after_draws": 1, "before_triangles": source_count,
            "after_triangles": len(faces), "surface_area_H2": round(float(source_area), 6)}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    path = args.output.resolve()
    assert path != GAME
    output = path / SCENE
    output.mkdir(parents=True, exist_ok=True)
    stats = {"decor": decor(output), "floor": floors(output)}
    (path.parent / "asset-metrics.json").write_text(json.dumps(stats, indent=2) + "\n", encoding="utf-8")
    print(stats)


if __name__ == "__main__":
    main()
