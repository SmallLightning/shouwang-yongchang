"""Continue the playable ground's material into the existing horizon mesh."""
import argparse
from copy import deepcopy
import io
import json
from pathlib import Path

import numpy as np
from PIL import Image, ImageFilter

from build_curtain_masonry import surface


GAME = Path(__file__).resolve().parents[2]


def channels(glb):
    primitive, = glb.d["meshes"][0]["primitives"]
    return primitive, primitive["attributes"]


def rgb_linear(rgb):
    return np.where(rgb > .04045, ((rgb + .055) / 1.055) ** 2.4, rgb / 12.92)


def smooth(low, high, value):
    a = np.clip((value - low) / (high - low), 0, 1)
    return a * a * (3 - 2 * a)


def land_color(land, attrs, positions):
    albedo = land.d["materials"][0]["pbrMetallicRoughness"]["baseColorTexture"]["index"]
    image = land.d["images"][land.d["textures"][albedo]["source"]]
    view = land.d["bufferViews"][image["bufferView"]]
    start = view.get("byteOffset", 0)
    source = Image.open(io.BytesIO(land.buf[start:start+view["byteLength"]])).convert("RGB")
    rgb = np.asarray(source.filter(ImageFilter.GaussianBlur(4)), dtype=np.float64) / 255
    land_xyz = land.read(attrs["POSITION"])
    top = land.read(attrs["NORMAL"])[:, 1] > .9
    points = np.column_stack((land_xyz[top][:, [0, 2]], np.ones(top.sum())))
    uv = land.read(attrs["TEXCOORD_0"])[top]
    mapping = np.linalg.lstsq(points, uv, rcond=None)[0]
    assert np.abs(points @ mapping - uv).max() < 1.e-5
    coords = np.column_stack((positions[:, [0, 2]], np.ones(len(positions)))) @ mapping
    # Reflect the texture in the edge to continue the same local tones.
    coords = 1 - np.abs(np.mod(coords, 2) - 1)
    px = np.clip(coords * (rgb.shape[1], rgb.shape[0]) - .5, 0, (rgb.shape[1] - 1, rgb.shape[0] - 1))
    u, v = np.floor(px).astype(int).T
    du, dv = (px - np.floor(px)).T
    u1, v1 = np.minimum(u+1, rgb.shape[1]-1), np.minimum(v+1, rgb.shape[0]-1)
    value = ((rgb[v, u] * (1-du)[:, None] + rgb[v, u1] * du[:, None]) * (1-dv)[:, None]
             + (rgb[v1, u] * (1-du)[:, None] + rgb[v1, u1] * du[:, None]) * dv[:, None])
    return rgb_linear(value), land_xyz[:, [0, 2]].min(0), land_xyz[:, [0, 2]].max(0)


def terrain_normals(positions, faces, field):
    # Bottom caps must not affect the lighting across the land surface.
    triangles = positions[faces]
    normal = np.cross(triangles[:, 1]-triangles[:, 0], triangles[:, 2]-triangles[:, 0])
    ceiling = triangles[:, :, 1].min(1) > -5.8
    normal = np.where(normal[:, 1, None] < 0, -normal, normal)
    accum = np.zeros_like(positions, dtype=np.float64)
    for i in range(3):
        np.add.at(accum, faces[ceiling, i], normal[ceiling])
    length = np.linalg.norm(accum, axis=1)
    up = np.array((0., 1., 0.))
    fitted = np.divide(accum, length[:, None], out=np.broadcast_to(up, accum.shape).copy(),
                       where=length[:, None] > 1.e-10)
    mixed = up + (fitted - up) * (.20 + .38 * field[:, None])
    return mixed / np.linalg.norm(mixed, axis=1)[:, None]


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, required=True)
    output = parser.parse_args().output.resolve()
    assert output != GAME
    output.mkdir(parents=True, exist_ok=True)
    land = surface.GLB(GAME / "quality_models/land.glb")
    _, land_attrs = channels(land)
    horizon = surface.GLB(GAME / "landscape.glb")
    mesh, attrs = channels(horizon)
    xyz = horizon.read(attrs["POSITION"])
    original = horizon.read(attrs["COLOR_0"])
    faces = horizon.read(mesh["indices"]).reshape(-1, 3)
    reflected, lower, upper = land_color(land, land_attrs, xyz)
    plane = xyz[:, [0, 2]]
    distance = np.linalg.norm(np.maximum(np.maximum(lower - plane, plane - upper), 0), axis=1)
    transition = smooth(6, 40, distance)
    mud = 1 - smooth(-.35, -.10, xyz[:, 1])
    near = reflected * (1-mud[:, None]) + reflected * (.76 * mud[:, None])
    albedo = near * (1-transition[:, None]) + original * (.93 * transition[:, None])
    assert np.all(albedo >= 0) and np.all(albedo <= 1)
    normals = terrain_normals(xyz, faces, transition)

    out = surface.GLB()
    out.d["asset"]["generator"] = "Yongchang terrain material transition"
    material = deepcopy(land.d["materials"][0])
    material["pbrMetallicRoughness"].pop("baseColorTexture")
    out.d["materials"] = [material]
    out.d["nodes"] = [{"mesh": 0, "name": "Horizon and grassland transition"}]
    out.d["meshes"] = [{"primitives": [{
        "attributes": {"POSITION": out.acc(xyz, "VEC3"), "COLOR_0": out.acc(albedo, "VEC3"),
                       "NORMAL": out.acc(normals, "VEC3")},
        "indices": out.acc(faces, "SCALAR", 5123), "material": 0,
    }]}]
    target = output / "landscape.glb"
    out.save(target)
    packed = surface.GLB(target)
    output_mesh, output_attrs = channels(packed)
    assert np.array_equal(xyz, packed.read(output_attrs["POSITION"]))
    assert np.array_equal(faces, packed.read(output_mesh["indices"]).reshape(-1, 3))
    stats = {"positions_exact": True, "indices_exact": True, "mesh_draws": 1,
             "vertices": len(xyz), "triangles": len(faces), "material_transition_H": [6, 40]}
    (output.parent / "horizon-check.json").write_text(json.dumps(stats, indent=2) + "\n", encoding="utf-8")
    print(stats)


if __name__ == "__main__":
    main()
