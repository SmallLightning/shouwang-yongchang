"""Bake continuous V6 ground color and soft edges from the original terrain textures."""
import argparse
import csv
from hashlib import sha256
from io import BytesIO
from pathlib import Path
from shutil import copyfile
import sys

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

ROOT = Path(__file__).resolve().parent
CHAPTER = ROOT.parent
TASKS = ROOT.parents[2]
sys.path.insert(0, str(TASKS / "YC-012A/tools"))
from glb import GLB

SEARCH = [ROOT, *(CHAPTER / f"full_campaign_v{i}" for i in (4, 3, 2)),
          CHAPTER / "full_campaign", *(CHAPTER / f"r{i}" for i in range(8, 1, -1)),
          CHAPTER, CHAPTER.parent, TASKS / "YC-012A"]
TERRAIN = Path("quality_models")
ORIGINAL_PAVING = ("streets", "market-bridge-plaza")
ATLAS = TERRAIN / "static-terrain.glb"


def source(path, baseline=None):
    if baseline and (baseline / path).is_file():
        return baseline / path
    return next(directory / path for directory in SEARCH if (directory / path).is_file())


def primitive(model):
    value, = model.d["meshes"][0]["primitives"]
    return value


def image_view(model):
    image, = model.d["images"]
    return model.d["bufferViews"][image["bufferView"]]


def albedo(model):
    view = image_view(model)
    start = view.get("byteOffset", 0)
    return Image.open(BytesIO(model.buf[start:start + view["byteLength"]])).convert("RGBA")


def save_albedo(model, image, target):
    view = image_view(model)
    start, length = view.get("byteOffset", 0), view["byteLength"]
    end = start + (length + 3) // 4 * 4
    assert not any(start < other.get("byteOffset", 0) < end for other in model.d["bufferViews"])
    stream = BytesIO()
    image.save(stream, format="PNG", optimize=True)
    data = stream.getvalue()
    padded = data + bytes(-len(data) % 4)
    model.buf[start:end] = padded
    for other in model.d["bufferViews"]:
        if other.get("byteOffset", 0) >= end:
            other["byteOffset"] += len(padded) - (end - start)
    view["byteLength"] = len(data)
    target.parent.mkdir(parents=True, exist_ok=True)
    model.save(target)


def replace_rgb(image, rgb):
    result = np.array(image)
    result[:, :, :3] = np.rint(np.clip(rgb, 0, 255)).astype(np.uint8)
    return Image.fromarray(result)


def triangle_mask(model, size, transform):
    mesh = primitive(model)
    points = model.read(mesh["attributes"]["POSITION"])[:, [0, 2]]
    uv = np.column_stack((points, np.ones(len(points)))) @ transform
    points = uv * size
    indices = model.read(mesh["indices"]).ravel() if "indices" in mesh else np.arange(len(points))
    image = Image.new("L", size)
    draw = ImageDraw.Draw(image)
    for ids in indices.reshape(-1, 3):
        draw.polygon([tuple(point) for point in points[ids]], fill=255)
    return image


def outside_falloff(mask, radius):
    coverage = np.asarray(mask, dtype=np.float32) / 255
    spread = np.asarray(mask.filter(ImageFilter.GaussianBlur(radius)), dtype=np.float32) / 255
    fade = np.clip((spread - .06) / .40, 0, 1)
    return fade * fade * (3 - 2 * fade) * (1 - coverage)


def land_albedo(model, streets, bank, river):
    image = albedo(model)
    attributes = primitive(model)["attributes"]
    upward = model.read(attributes["NORMAL"])[:, 1] > .9
    xz = model.read(attributes["POSITION"])[upward][:, [0, 2]]
    world = np.column_stack((xz, np.ones(len(xz))))
    uv = model.read(attributes["TEXCOORD_0"])[upward]
    transform = np.linalg.lstsq(world, uv, rcond=None)[0]
    assert np.max(np.abs(world @ transform - uv)) < .0001, "Land top UVs changed"
    road_edge = outside_falloff(triangle_mask(streets, image.size, transform), 4)
    bank_edge = outside_falloff(triangle_mask(bank, image.size, transform), 5)
    water_mask = triangle_mask(river, image.size, transform)
    water_edge = outside_falloff(water_mask, 5)
    wet_edge = np.maximum(bank_edge, .65 * water_edge)
    wet_edge *= 1 - np.asarray(water_mask, dtype=np.float32) / 255
    road_edge *= 1 - wet_edge

    original = image.convert("RGB")
    surface = np.asarray(original, dtype=np.float32)
    local_color = np.asarray(original.filter(ImageFilter.GaussianBlur(17)), dtype=np.float32)
    meadow_color = np.asarray(original.filter(ImageFilter.GaussianBlur(54)), dtype=np.float32)
    # Keep broad existing color slopes while reducing the short-range patches.
    grass = .12 * surface + .44 * local_color + .44 * meadow_color
    grass += road_edge[:, :, None] * np.array([8, 4, -2], dtype=np.float32)
    grass += wet_edge[:, :, None] * np.array([-10, -8, -4], dtype=np.float32)
    return replace_rgb(image, grass)


def bank_albedo(image):
    rgb = np.asarray(image, dtype=np.float32)[:, :, :3]
    return replace_rgb(image, rgb * .964 + np.array([.5, 0, -1], dtype=np.float32))


def atlas_placements(rows, baseline):
    """Reproduce the terrain group's padded shelf layout from build_static_world.py."""
    entries = []
    for row in rows:
        path = source(Path(row["path"]), baseline)
        assert sha256(path.read_bytes()).hexdigest() == row["sha256"], path
        model = GLB(path)
        mesh = primitive(model)
        uv = model.read(mesh["attributes"]["TEXCOORD_0"])
        ids = model.read(mesh["indices"]).ravel() if "indices" in mesh else np.arange(len(uv))
        triangles = uv[ids].reshape(-1, 3, 2)
        uv_max = (triangles - np.floor(triangles.min(axis=1, keepdims=True))).max(axis=(0, 1))
        image = albedo(model)
        size = np.ceil((uv_max * image.size + 256) / 128).astype(int) * 128
        entries.append((row, model, image, *size))
    x = y = shelf_height = 0
    for row, model, image, width, height in sorted(entries, key=lambda entry: -entry[4]):
        if x + width > 4096:
            x, y, shelf_height = 0, y + shelf_height, 0
        yield row, model, image, (x, y, x + width, y + height)
        x += width
        shelf_height = max(shelf_height, height)


def repeat_patch(image, width, height):
    tile = np.asarray(image)
    return tile[(np.arange(height)[:, None] - 128) % image.height,
                (np.arange(width) - 128) % image.width]


def bake(output, baseline):
    assert output.resolve() != ROOT.resolve(), "Bake into an isolated override directory"
    atlas_model = GLB(source(ATLAS, baseline))
    atlas = albedo(atlas_model)
    assert atlas.size == (4096, 4096)
    with (ROOT / "static_sources.csv").open(encoding="utf-8", newline="") as manifest:
        rows = [row for row in csv.DictReader(manifest) if row["group"] == "terrain"]
    row, model, image, bounds = next(entry for entry in atlas_placements(rows, baseline) if entry[0]["id"] == "bank")
    left, top, right, bottom = bounds
    width, height = right - left, bottom - top
    assert np.array_equal(repeat_patch(image, width, height), np.asarray(atlas.crop(bounds))), "bank atlas baseline"
    revised = bank_albedo(image)
    atlas.paste(Image.fromarray(repeat_patch(revised, width, height)), (left, top))
    save_albedo(model, revised, output / row["path"])
    save_albedo(atlas_model, atlas, output / ATLAS)
    print("bank atlas rectangle", bounds)

    for name in ORIGINAL_PAVING:
        paving = TERRAIN / (name + ".glb")
        copyfile(baseline / paving, output / paving)

    path = TERRAIN / "land.glb"
    land = GLB(source(path, baseline))
    streets = GLB(source(TERRAIN / "streets.glb", baseline))
    bank = GLB(source(TERRAIN / "bank.glb", baseline))
    river = GLB(source(TERRAIN / "river.glb", baseline))
    save_albedo(land, land_albedo(land, streets, bank, river), output / path)
    print("land: original UVs and image dimensions retained")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--baseline", type=Path, required=True, help="Unmodified runtime asset snapshot")
    args = parser.parse_args()
    bake(args.output, args.baseline)
