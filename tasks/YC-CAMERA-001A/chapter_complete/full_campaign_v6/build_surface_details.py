"""Author V6 surface textures from the unmodified natural-lighting playdata."""
import argparse
from io import BytesIO
from math import ceil, log2, sqrt
from pathlib import Path
import sys

import numpy as np
from PIL import Image

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT.parents[2] / "YC-012A/tools"))
from glb import GLB


FORT = {
    "stone": [*range(10), 27, 31, *range(34, 40)],
    "wood": [*range(12, 20), *range(40, 45)],
    "plaster": [20, 21],
    "tile": [*range(22, 26)],
    "iron": [26, 45, 46],
}
ASSETS = {
    "quality_models/berth.glb": {},
    "quality_models/moored-skiff.glb": {"wood": [3, 4, 5, 6], "fibre": [31]},
    "quality_models/dock-landing-tiles.glb": {"wood": [3], "tile": [13, 14, 15, 16]},
    "v3models/villa-roof.glb": {"tile": [0, 1]},
    "v3models/carved-gallery.glb": {"wood": [0, 3], "stone": [1], "tile": [2]},
    "v3models/villa-front.glb": {"plaster": [0], "wood": [1, 2]},
    "motion/future-gate-set.glb": FORT,
    "motion/future-gate-leaf.glb": FORT,
    "motion/future-courtyard.glb": FORT,
}
ROUGHNESS = {"wood": .76, "tile": .70, "stone": .88, "plaster": .93,
             "iron": .57, "fibre": .91, "plain": .91}
CELL, PAD = 64, 4


def noise(rng, width, height, columns, rows):
    grid = Image.fromarray(rng.random((rows, columns), dtype=np.float32))
    data = np.asarray(grid.resize((width, height), Image.Resampling.BILINEAR))
    return data * 2 - 1


def finish(kind, width, height, seed):
    rng = np.random.default_rng(seed)
    u, v = np.meshgrid((np.arange(width) + .5) / width, (np.arange(height) + .5) / height)
    base = noise(rng, width, height, 9, 9)
    flecks = noise(rng, width, height, 26, 26)
    if kind == "wood":
        waviness = .6 * np.sin(u * 7.5 + rng.uniform(0, 6))
        line = np.sin(v * 88 + waviness + noise(rng, width, height, 4, 27))
        grain = noise(rng, width, height, 4, 20)
        relief = .22 * base + .38 * grain + .31 * line + .13 * flecks
        amount, variation = .14, .13
    elif kind == "tile":
        run = noise(rng, width, height, 5, 20)
        relief = .55 * base + .25 * run + .14 * flecks
        amount, variation = .15, .19
    elif kind == "stone":
        grains = noise(rng, width, height, 16, 16)
        relief = .38 * base + .36 * grains + .26 * flecks
        amount, variation = .19, .11
    elif kind in ("plaster", "iron", "fibre"):
        relief = .63 * base + .37 * flecks
        amount, variation = .085, .085
    else:
        relief = base * 0
        amount, variation = 0, 0
    relief -= relief.mean()
    return 1 + relief * amount, np.clip(ROUGHNESS[kind] + relief * variation, .38, .98)


def palette_image(model, texture):
    ref = model.d["images"][texture["source"]]["bufferView"]
    view = model.d["bufferViews"][ref]
    offset = view.get("byteOffset", 0)
    image = bytes(model.buf[offset:offset + view["byteLength"]])
    return Image.open(BytesIO(image)).convert("RGB")


def encoded(image, model):
    stream = BytesIO()
    Image.fromarray(image).save(stream, format="PNG", optimize=True)
    return {"bufferView": model.view(stream.getvalue()), "mimeType": "image/png"}


def atlas(palette, kind_by_swatch, asset_seed, swatches):
    columns = 2 ** ceil(log2(sqrt(len(swatches))))
    rows = 2 ** ceil(log2(ceil(len(swatches) / columns)))
    colors = [palette.getpixel((int(index), 0)) for index in swatches]
    color = np.empty((rows * CELL, columns * CELL, 3), dtype=np.uint8)
    color[:] = np.rint(np.mean(colors, axis=0))
    rough = np.full(color.shape[:2], 233, dtype=np.uint8)
    inner = CELL - PAD * 2
    starts = {}
    for slot, swatch in enumerate(swatches):
        role = kind_by_swatch.get(swatch, "plain")
        multiplier, finish_values = finish(role, inner, inner, asset_seed + swatch * 29)
        base = np.array(colors[slot], dtype=float)
        patch = np.rint(np.clip(base[None, None, :] * multiplier[:, :, None], 0, 255)).astype(np.uint8)
        rough_patch = np.rint(finish_values * 255).astype(np.uint8)
        x, y = (slot % columns) * CELL, (slot // columns) * CELL
        starts[swatch] = np.array([x, y])
        color[y:y+CELL, x:x+CELL] = np.pad(patch, ((PAD, PAD), (PAD, PAD), (0, 0)), mode="edge")
        rough[y:y+CELL, x:x+CELL] = np.pad(rough_patch, PAD, mode="edge")
    return color, rough, starts


def faces(model, primitive, count):
    if "indices" not in primitive:
        assert count % 6 == 0, "Expected the villa export's six-vertex quad layout"
        return np.arange(count).reshape(-1, 6)
    tris = model.read(primitive["indices"]).reshape(-1, 3)
    starts = np.r_[0, np.flatnonzero(np.diff(tris[:, 0])) + 1]
    return [np.unique(tris[a:b]) for a, b in zip(starts, np.r_[starts[1:], len(tris)])]


def projected_uv(model, primitive, swatches, kind_by_swatch, name, starts, size):
    attributes = primitive["attributes"]
    position = model.read(attributes["POSITION"])
    normal = model.read(attributes["NORMAL"])
    groups = faces(model, primitive, len(position))
    used = np.zeros(len(position), dtype=np.uint8)
    result = np.empty((len(position), 2), dtype=np.float32)
    for indices in groups:
        used[indices] += 1
        swatch = swatches[indices[0]]
        assert np.all(swatches[indices] == swatch), f"Mixed palette face in {name}"
        role = kind_by_swatch.get(swatch, "plain")
        if "indices" not in primitive:
            assert len(np.unique(position[indices], axis=0)) == 4, f"Invalid quad in {name}"
        dominant = np.argmax(np.abs(normal[indices[0]]))
        axes = [axis for axis in range(3) if axis != dominant]
        spans = np.ptp(position[indices], axis=0)
        if role == "wood":
            if name.endswith("future-gate-leaf.glb") and 1 in axes:
                first = 1
            else:
                first = max(axes, key=lambda axis: spans[axis])
        elif role == "tile":
            first = 2 if 2 in axes else 1
        else:
            first = axes[0]
        order = [first, axes[1] if first == axes[0] else axes[0]]
        plane = position[indices][:, order]
        length = spans[order]
        fraction = (plane - plane.min(axis=0)) / np.maximum(length, 1e-6)
        stretch = .24 + .71 * np.sqrt(np.minimum(1, length / [1.7, 1.15]))
        center = position[indices].mean(axis=0)
        offset = np.mod(np.array([.47, .73]) + center @ np.array([[.37, .11], [.06, .37], [.16, .61]]), 1)
        local = offset * (1 - stretch) + fraction * stretch
        result[indices] = (starts[swatch] + PAD + .5 + local * (CELL-2*PAD-1)) / size
    assert np.all(used == 1), f"{name} does not have independent face islands"
    return result


def change_uv(model, index, uv):
    accessor = model.d["accessors"][index]
    view = model.d["bufferViews"][accessor["bufferView"]]
    assert accessor["type"] == "VEC2" and accessor["componentType"] == 5126
    assert len(uv) == accessor["count"] and view.get("byteStride", 8) == 8
    at = view.get("byteOffset", 0) + accessor.get("byteOffset", 0)
    model.buf[at:at + len(uv)*8] = uv.astype("<f4").tobytes()
    accessor.update(min=uv.min(axis=0).tolist(), max=uv.max(axis=0).tolist())


def bake_asset(source, output, name, roles, seed):
    model = GLB(source / name)
    assert len(model.d["materials"]) == 1 and len(model.d["meshes"]) == 1
    primitive, = model.d["meshes"][0]["primitives"]
    pbr = model.d["materials"][0]["pbrMetallicRoughness"]
    assert "metallicRoughnessTexture" not in pbr, "Use the untouched baseline materials"
    texture = model.d["textures"][pbr["baseColorTexture"]["index"]]
    source_image = palette_image(model, texture)
    if source_image.height == 1:
        kind_by_swatch = {i: kind for kind, indices in roles.items() for i in indices}
        old_uv = model.read(primitive["attributes"]["TEXCOORD_0"])
        assert np.allclose(old_uv[:, 1], .5), f"Expected a palette strip in {name}"
        swatches = np.clip((old_uv[:, 0] * source_image.width).astype(int), 0, source_image.width - 1)
        base, rough, starts = atlas(source_image, kind_by_swatch, seed, np.unique(swatches))
        uv = projected_uv(model, primitive, swatches, kind_by_swatch, name, starts,
                          np.array([base.shape[1], base.shape[0]]))
        change_uv(model, primitive["attributes"]["TEXCOORD_0"], uv)
        wrap = 33071
    else:
        assert name.endswith("berth.glb") and source_image.size == (192, 192)
        multiplier, values = finish("wood", *source_image.size, seed)
        base = np.rint(np.clip(np.asarray(source_image) * multiplier[:, :, None], 0, 255)).astype(np.uint8)
        rough = np.rint(values * 255).astype(np.uint8)
        wrap = 10497
    zeros = np.zeros_like(rough)
    packed = np.stack((np.full_like(rough, 255), rough, zeros), axis=2)
    color_index = texture["source"]
    model.d["images"][color_index] = encoded(base, model)
    rough_index = len(model.d["images"])
    model.d["images"].append(encoded(packed, model))
    sampler = texture.setdefault("sampler", 0)
    model.d["samplers"][sampler].update(magFilter=9728, minFilter=9987, wrapS=wrap, wrapT=wrap)
    pbr["metallicRoughnessTexture"] = {"index": len(model.d["textures"])}
    model.d["textures"].append({"source": rough_index, "sampler": sampler})
    pbr.update(roughnessFactor=1, metallicFactor=0)
    target = output / name
    target.parent.mkdir(parents=True, exist_ok=True)
    model.save(target)
    print(f"{name}: {base.shape[1]}x{base.shape[0]} color + roughness")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--baseline", type=Path, required=True, help="Natural-lighting package playdata directory")
    parser.add_argument("--output", type=Path, required=True, help="Destination runtime-model tree")
    args = parser.parse_args()
    for index, (name, roles) in enumerate(ASSETS.items()):
        bake_asset(args.baseline, args.output, name, roles, 1556 + 728 * index)


if __name__ == "__main__":
    main()
