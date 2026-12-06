"""Bake the active skinned mesh into static mid and grouped overview variants."""
import io
from pathlib import Path
import sys
import numpy as np
from PIL import Image

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT.parents[2] / "YC-012A" / "tools"))
from glb import GLB

CATALOG = ROOT / "catalog_battle"
OUTPUT = CATALOG / "lod"
SOURCES = {
    "archer": ("SOL-001.draw", 1.00 / 2.1718, 1),
    "spear": ("SOL-002.equipped", 1.00 / 2.1681, 2),
    "shield": ("SOL-003.equipped", 1.02 / 2.2182, 3),
    "raiderBow": ("ENM-002.equipped", 1.00 / 2.0969, 5),
    "raider": ("ENM-001.equipped", 1.02 / 2.1594, 6),
    "commander": ("ENM-004.equipped", 1.22 / 2.2081, None),
}


def source(file):
    model = GLB(CATALOG / f"{file}.glb")
    scene = model.d["scenes"][model.d.get("scene", 0)]
    # Only the final skin is in the scene. Some exporter inputs also
    # contain unused, unrigged source primitives outside of that scene.
    node, = (model.d["nodes"][i] for i in scene["nodes"] if "skin" in model.d["nodes"][i])
    assert not {"matrix", "translation", "rotation", "scale"} & node.keys()
    mesh, = model.d["meshes"][node["mesh"]]["primitives"]
    xyz, normals, uv = [model.read(mesh["attributes"][key]) for key in ("POSITION", "NORMAL", "TEXCOORD_0")]
    faces = model.read(mesh["indices"]).reshape(-1, 3).astype(int)
    m = model.d["materials"][mesh["material"]]["pbrMetallicRoughness"]
    texture = model.d["textures"][m["baseColorTexture"]["index"]]
    image = model.d["images"][texture["source"]]
    view = model.d["bufferViews"][image["bufferView"]]
    offset = view["byteOffset"]
    pixels = Image.open(io.BytesIO(model.buf[offset:offset + view["byteLength"]])).convert("RGBA")
    return xyz, normals, uv, faces, pixels


def write(path, xyz, normals, uv, faces, texture, masked=False):
    result = GLB()
    result.texture(texture)
    material = result.d["materials"][0]
    if masked:
        material.update(alphaMode="MASK", alphaCutoff=.5)
    result.d["nodes"] = [{"mesh": 0}]
    result.d["meshes"] = [{"primitives": [{
        "attributes": {
            "POSITION": result.acc(xyz, "VEC3"),
            "NORMAL": result.acc(normals, "VEC3"),
            "TEXCOORD_0": result.acc(uv, "VEC2"),
        },
        "indices": result.acc(faces.ravel(), "SCALAR", 5123 if len(xyz) <= 65536 else 5125),
        "material": 0,
    }]}]
    result.save(path)


def overview(xyz, normals, uv, faces, texture):
    cell = .12
    cells = np.rint(xyz / cell).astype(int)
    snapped = cells[faces]
    area = np.cross(snapped[:, 1] - snapped[:, 0], snapped[:, 2] - snapped[:, 0])
    faces = faces[np.any(area, axis=1)]
    # Bake the source texel colors to a small nearest-sampled palette.
    # Use each original triangle's UV center, before grid simplification.
    sample = np.floor((uv[faces].mean(1) % 1) * texture.size).astype(int)
    colors = np.asarray(texture)[sample[:, 1], sample[:, 0]]
    visible = colors[:, 3] >= 128
    faces, colors = faces[visible], colors[visible, :3]
    colors = np.clip((colors.astype(int) + 8) // 16 * 16, 0, 255).astype(np.uint8)
    palette, color_ids = np.unique(colors, axis=0, return_inverse=True)
    normal_keys = np.rint(normals[faces] * 3).astype(int)
    keys = np.column_stack((
        cells[faces].reshape(-1, 3), normal_keys.reshape(-1, 3),
        np.repeat(color_ids, 3),
    ))
    unique, index = np.unique(keys, axis=0, return_inverse=True)
    indices = index.reshape(-1, 3)
    _, keep = np.unique(np.sort(indices, axis=1), axis=0, return_index=True)
    out_positions = unique[:, :3] * cell
    out_positions[:, 1] -= out_positions[:, 1].min()
    out_normals = unique[:, 3:6].astype(float)
    out_normals /= np.maximum(.001, np.linalg.norm(out_normals, axis=1)[:, None])
    out_uv = np.column_stack(((unique[:, 6] + .5) / len(palette), np.full(len(unique), .5)))
    return out_positions, out_normals, out_uv, indices[np.sort(keep)], Image.fromarray(palette[None])


def main():
    OUTPUT.mkdir(parents=True, exist_ok=True)
    for kind, (file, scale, skin) in SOURCES.items():
        xyz, normals, uv, faces, pixels = source(file)
        # Exactly the same pose, source texture, heading and floor offset as Catalog.actor.
        xyz[:, 1] -= xyz[:, 1].min()
        xyz *= [-scale, scale, -scale]
        normals *= [-1, 1, -1]
        write(OUTPUT / f"{kind}.glb", xyz, normals, uv, faces, pixels, True)
        if skin is None:
            continue
        xyz, normals, uv, faces_low, palette = overview(xyz, normals, uv, faces, pixels)
        for count in range(1, 9):
            offsets = []
            for i in range(count):
                row, col = divmod(i, 4)
                row_count = min(count - row * 4, 4)
                offsets.append(((col - (row_count - 1) / 2) * .48, 0, row * .52 - (.26 if count > 4 else 0)))
            write(
                OUTPUT / f"group-{skin}-{count}.glb",
                np.concatenate([xyz + offset for offset in offsets]),
                np.tile(normals, (count, 1)), np.tile(uv, (count, 1)),
                np.concatenate([faces_low + i * len(xyz) for i in range(count)]),
                palette,
            )
        print(f"{kind}: {len(faces)} source triangles, {len(faces_low)} per overview soldier")


if __name__ == "__main__":
    main()
