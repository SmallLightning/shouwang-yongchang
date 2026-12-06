"""Finish the village riverbank wet edge with the existing terrain atlas and draw."""
import argparse
import io
import json
from pathlib import Path

import numpy as np
from PIL import Image

from blend_land_edge import coordinate_axes
from blend_perimeter_slopes import replace_image, set_float_accessor, texture_view
from finish_riverbank_transition import LAND, RIVER, RiverProfile, encode_linear, png, rgb_linear, smooth, surface


def interior(x):
    # The previously finished ends already use the damp clay profile.
    # Give the central finish the complementary fade through the junctions.
    return smooth(13., 31., x) * (1. - smooth(142., 163., x))


def riverbanks(profile, x, z):
    return np.interp(x, profile.x, profile.left) - z, z - np.interp(x, profile.x, profile.right)


def bank_pixels(old, x_axis, z_axis, profile):
    x, z = np.meshgrid(x_axis, z_axis)
    lower, upper = riverbanks(profile, x, z)
    side = upper > lower
    signed = np.maximum(lower, upper)
    # The varying width breaks up the turf transition while the water edge
    # stays fixed to the tessellated river outline.
    width = .98 + .20 * np.sin(.37*x + .49*z) + .12 * np.cos(1.09*x - .31*z)
    exposure = interior(x) * smooth(-.57, -.22, signed) * (1. - smooth(.05, width, signed))
    scope = exposure > 1.e-6
    original = rgb_linear(old[scope, :3] / 255.)
    clay = rgb_linear(np.array([108., 101., 80.]) / 255.)
    silt = rgb_linear(np.array([124., 116., 92.]) / 255.)
    xx, zz = x[scope], z[scope]
    sediment = np.clip(.35 + .28 * np.sin(.38*xx + .47*zz) + .19 * np.cos(1.17*xx - .64*zz), 0., 1.)
    dry = .55 * smooth(-.05, .72, signed[scope])
    blend = np.clip(sediment * .62 + dry, 0., 1.)
    palette = clay + (silt - clay) * blend[:, None]
    mix = .47 * exposure[scope, None]
    result = old.copy()
    result[scope, :3] = encode_linear(original + (palette - original) * mix)
    assert np.array_equal(old[:, :, 3], result[:, :, 3])
    assert np.array_equal(old[~scope], result[~scope])
    changed = (result[:, :, :3] != old[:, :, :3]).any(axis=2)
    assert changed.any() and abs(signed[changed]).max() < 1.32
    return result, {
        "changed_texels": int(changed.sum()),
        "changed_lower_bank_texels": int((changed & ~side).sum()),
        "changed_upper_bank_texels": int((changed & side).sum()),
        "landward_extent_H": float(signed[changed].max()),
        "riverward_extent_H": float(-signed[changed].min()),
        "alpha_exact": True,
    }


def shade_cut(model, primitive, profile):
    attrs = primitive["attributes"]
    xyz = model.read(attrs["POSITION"])
    x, y, z = xyz.T
    normal = model.read(attrs["NORMAL"])
    edge = np.abs(profile.edge(x, z))
    vertical_water_edge = (np.abs(normal[:, 1]) < .15) & (edge < .015) & (y <= .005)
    weight = interior(x) * vertical_water_edge
    wet = 1. - smooth(-.113, -.024, y)
    modulator = np.array([.80, .70, .80]) - wet[:, None] * np.array([.13, .135, .115])
    old = model.read(attrs["COLOR_0"]).copy()
    cap = np.minimum(old[:, :3], modulator)
    new = old.copy()
    new[:, :3] = old[:, :3] + weight[:, None] * (cap - old[:, :3])
    changed = (old != new).any(axis=1)
    assert changed.any() and not np.any(changed & ~vertical_water_edge)
    assert np.array_equal(old[x <= 13], new[x <= 13])
    assert np.array_equal(old[x >= 163], new[x >= 163])
    set_float_accessor(model, attrs["COLOR_0"], new)
    lower, upper = riverbanks(profile, x, z)
    return {
        "changed_wall_vertices": int(changed.sum()),
        "changed_lower_wall_vertices": int((changed & (lower > upper)).sum()),
        "changed_upper_wall_vertices": int((changed & (upper >= lower)).sum()),
        "possible_wall_vertices_entire_river": int(vertical_water_edge.sum()),
        "largest_vertex_edge_error_H": float(edge[changed].max()),
        "horizontal_terrain_colors_exact": True,
    }


def bake(game, source, output):
    assert source.resolve(strict=True) != output.resolve()
    model = surface.GLB(source)
    primitive, = model.d["meshes"][0]["primitives"]
    attrs = primitive["attributes"]
    view = texture_view(model, primitive)
    start = view.get("byteOffset", 0)
    with Image.open(io.BytesIO(model.buf[start:start + view["byteLength"]])) as image:
        original = np.array(image.convert("RGBA"))
    axes, _, _ = coordinate_axes(model, attrs, (original.shape[1], original.shape[0]))
    profile = RiverProfile(game / RIVER)
    updated, pixels = bank_pixels(original, *axes, profile)
    replace_image(model, view, png(updated))
    colors = shade_cut(model, primitive, profile)
    output.parent.mkdir(parents=True, exist_ok=True)
    model.save(output)

    original_model, final = surface.GLB(source), surface.GLB(output)
    for index in (attrs["POSITION"], attrs["NORMAL"], attrs["TEXCOORD_0"], primitive["indices"]):
        assert np.array_equal(final.read(index), original_model.read(index)), index
    assert original_model.d["materials"] == final.d["materials"]
    assert original_model.d.get("samplers") == final.d.get("samplers")
    assert original_model.d["nodes"] == final.d["nodes"]
    assert original_model.d["meshes"] == final.d["meshes"]
    stats = pixels | colors | {
        "atlas": [original.shape[1], original.shape[0]],
        "geometry_and_UV_exact": True,
        "terrain_triangles": int(len(final.read(primitive["indices"])) // 3),
        "draws": 1,
        "before_bytes": source.stat().st_size,
        "after_bytes": output.stat().st_size,
    }
    return stats


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("review", type=Path)
    cli.add_argument("--source", type=Path)
    args = cli.parse_args()
    game = Path.cwd()
    stats = bake(game, args.source or game / LAND, args.review / "candidate-assets" / LAND)
    (args.review / "material-check.json").write_text(json.dumps(stats, indent=2) + "\n", encoding="utf8")
    print(stats)
