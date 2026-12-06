"""Blend the existing perimeter slopes into the playable ground material."""
import argparse
import io
import json
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw

from blend_horizon_ground import GAME, channels, land_color, rgb_linear, smooth, surface


LAYOUT = Path("scene_new/layout_r02/map-batch.glb")


def texture_view(glb, primitive):
    mat = glb.d["materials"][primitive["material"]]["pbrMetallicRoughness"]
    texture = glb.d["textures"][mat["baseColorTexture"]["index"]]
    return glb.d["bufferViews"][glb.d["images"][texture["source"]]["bufferView"]]


def replace_image(glb, view, png):
    start = view.get("byteOffset", 0)
    length = view["byteLength"]
    end = start + (length + 3) // 4 * 4
    assert not any(start < other.get("byteOffset", 0) < end for other in glb.d["bufferViews"])
    padded = png + bytes(-len(png) % 4)
    glb.buf[start:end] = padded
    for other in glb.d["bufferViews"]:
        if other.get("byteOffset", 0) >= end:
            other["byteOffset"] += len(padded) - (end - start)
    view["byteLength"] = len(png)


def set_float_accessor(glb, index, values):
    accessor = glb.d["accessors"][index]
    view = glb.d["bufferViews"][accessor["bufferView"]]
    raw = np.asarray(values, dtype="<f4").tobytes()
    assert accessor["componentType"] == 5126 and values.shape[0] == accessor["count"]
    assert "byteStride" not in view and not accessor.get("byteOffset", 0)
    assert len(raw) == view["byteLength"]
    start = view.get("byteOffset", 0)
    glb.buf[start:start+len(raw)] = raw
    accessor["min"] = values.min(0).tolist()
    accessor["max"] = values.max(0).tolist()


def adjust_shading(glb, attrs, xyz, sloped):
    index = np.repeat(sloped, 3)
    normal = glb.read(attrs["NORMAL"])
    tangent = glb.read(attrs["TANGENT"])
    # Gentler normals at the foot; preserve directional light on the upper banks.
    shift = .26 + .30 * smooth(.02, 2.7, xyz[index, 1])
    up = np.array((0., 1., 0.))
    remapped = up + (normal[index] - up) * shift[:, None]
    remapped /= np.linalg.norm(remapped, axis=1)[:, None]
    tangent_xyz = tangent[index, :3]
    tangent_xyz -= (tangent_xyz * remapped).sum(1)[:, None] * remapped
    tangent_xyz /= np.linalg.norm(tangent_xyz, axis=1)[:, None]
    normal[index] = remapped
    tangent[index, :3] = tangent_xyz
    assert abs((normal[index] * tangent[index, :3]).sum(1)).max() < 1.e-6
    set_float_accessor(glb, attrs["NORMAL"], normal)
    set_float_accessor(glb, attrs["TANGENT"], tangent)


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--output", type=Path, required=True)
    cli.add_argument("--baseline", type=Path, default=GAME)
    args = cli.parse_args()
    assert args.output.resolve() != args.baseline.resolve()
    glb = surface.GLB(args.baseline / LAYOUT)
    prim, props = glb.d["meshes"][0]["primitives"]
    attrs = prim["attributes"]
    assert "indices" not in prim
    xyz = glb.read(attrs["POSITION"])
    uv = glb.read(attrs["TEXCOORD_0"])
    height = xyz[:, 1].reshape(-1, 3)
    sloped = (np.isin(np.round(height, 3), np.float32([.006, .74, 1.7, 3.28])).all(1)
              & (height.max(1) >= .739))
    assert 80 < sloped.sum() < 300
    xy = np.column_stack((xyz[:, [0, 2]], np.ones(len(xyz))))
    mapping = np.linalg.lstsq(xy, uv, rcond=None)[0]
    assert abs(xy @ mapping - uv).max() < 1.e-6
    view = texture_view(glb, prim)
    start = view.get("byteOffset", 0)
    image = Image.open(io.BytesIO(glb.buf[start:start+view["byteLength"]]))
    rgb = np.array(image.convert("RGBA"))
    mask = Image.new("L", image.size)
    draw = ImageDraw.Draw(mask)
    size = np.array(image.size)
    for face in uv.reshape(-1, 3, 2)[sloped]:
        draw.polygon([tuple(px) for px in face*size-.5], fill=255)
    row, col = np.nonzero(np.asarray(mask))
    point = (np.column_stack((col+.5, row+.5))/size - mapping[2]) @ np.linalg.inv(mapping[:2])
    world = np.column_stack((point[:, 0], np.zeros(len(point)), point[:, 1]))
    land = surface.GLB(GAME / "quality_models/land.glb")
    _, land_attrs = channels(land)
    matched, _, _ = land_color(land, land_attrs, world)
    color = rgb_linear(rgb[row, col, :3].astype(float)/255)
    linear = .84*matched + .16*color
    converted = np.where(linear > .0031308, 1.055*linear**(1/2.4)-.055, 12.92*linear)
    rgb[row, col, :3] = np.rint(np.clip(converted, 0, 1)*255).astype(np.uint8)
    updated = io.BytesIO()
    Image.fromarray(rgb).save(updated, format="PNG", compress_level=5)
    adjust_shading(glb, attrs, xyz, sloped)
    replace_image(glb, view, updated.getvalue())

    path = args.output / LAYOUT
    path.parent.mkdir(parents=True, exist_ok=True)
    glb.save(path)
    base = surface.GLB(args.baseline / LAYOUT)
    assert np.array_equal(base.read(attrs["POSITION"]), glb.read(attrs["POSITION"]))
    assert np.array_equal(base.read(attrs["TEXCOORD_0"]), glb.read(attrs["TEXCOORD_0"]))
    for name, i in props["attributes"].items():
        assert np.array_equal(base.read(i), glb.read(i)), name
    stats = {"slope_triangles": int(sloped.sum()), "affected_albedo_pixels": len(row),
             "layout_primitives": 2, "positions_and_uvs_unchanged": True,
             "other_primitive_unchanged": True}
    (args.output.parent / "perimeter-check.json").write_text(json.dumps(stats, indent=2)+"\n", encoding="utf-8")
    print(stats)


if __name__ == "__main__":
    main()
