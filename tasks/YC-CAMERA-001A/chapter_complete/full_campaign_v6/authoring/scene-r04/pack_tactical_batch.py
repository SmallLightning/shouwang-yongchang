"""Compact static scene batches without altering their rendered geometry or materials."""

import argparse
import copy
import io
import json
from pathlib import Path
import sys

import numpy as np

GAME = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(GAME.parents[2] / "YC-012A/tools"))
from glb import GLB


def read_view(model, index):
    view = model.d["bufferViews"][index]
    start = view.get("byteOffset", 0)
    return bytes(model.buf[start:start + view["byteLength"]])


def constant_png(payload):
    from PIL import Image

    with Image.open(io.BytesIO(payload)) as image:
        if image.format != "PNG" or image.mode not in ("RGB", "RGBA") or image.info:
            return None
        if image.size == (1, 1) or any(low != high for low, high in image.getextrema()):
            return None
        output = io.BytesIO()
        Image.new(image.mode, (1, 1), image.getpixel((0, 0))).save(output, format="PNG")
        return output.getvalue(), image.size


def indices(model, primitive, count):
    if "indices" in primitive:
        return model.read(primitive["indices"]).ravel()
    return np.arange(count, dtype=np.uint32)


def geometry(model, primitive):
    return {name: model.read(index) for name, index in primitive["attributes"].items()}


def compact_primitive(source, target, original, primitive):
    assert original.get("mode", 4) == 4 and "targets" not in original
    attributes = geometry(source, original)
    count = len(attributes["POSITION"])
    assert all(len(values) == count for values in attributes.values())
    corners = indices(source, original, count)
    vertex_ids, inverse = np.unique(corners, return_inverse=True)
    rows = np.ascontiguousarray(np.column_stack([values[vertex_ids] for values in attributes.values()]))
    keys = rows.view(np.dtype((np.void, rows.dtype.itemsize * rows.shape[1]))).ravel()
    _, first, remap = np.unique(keys, return_index=True, return_inverse=True)
    order = np.argsort(first)
    canonical = vertex_ids[first[order]]
    sorted_remap = np.argsort(order)[remap[inverse]]
    primitive["attributes"] = {}
    for name, index in original["attributes"].items():
        accessor = source.d["accessors"][index]
        assert accessor["componentType"] == 5126 and "sparse" not in accessor
        new = target.acc(attributes[name][canonical], accessor["type"], accessor["componentType"])
        primitive["attributes"][name] = new
        target.d["bufferViews"][target.d["accessors"][new]["bufferView"]]["target"] = 34962
    component = 5123 if len(canonical) <= 65536 else 5125
    new_indices = target.acc(sorted_remap, "SCALAR", component)
    primitive["indices"] = new_indices
    target.d["bufferViews"][target.d["accessors"][new_indices]["bufferView"]]["target"] = 34963
    return {"vertices_before": count, "vertices_after": len(canonical), "triangles": len(corners) // 3}


def verify(source, packed, constant_images=()):
    for name in ("materials", "nodes", "scene", "scenes", "textures", "samplers"):
        assert source.d.get(name) == packed.d.get(name), name
    for index, (old, new) in enumerate(zip(source.d.get("images", []), packed.d.get("images", []), strict=True)):
        original = read_view(source, old["bufferView"])
        compacted = read_view(packed, new["bufferView"])
        if index in constant_images:
            assert compacted == constant_png(original)[0], index
        else:
            assert original == compacted, index
    for old, new in zip(source.d["meshes"], packed.d["meshes"], strict=True):
        for a, b in zip(old["primitives"], new["primitives"], strict=True):
            before, after = geometry(source, a), geometry(packed, b)
            ida = indices(source, a, len(before["POSITION"]))
            idb = indices(packed, b, len(after["POSITION"]))
            assert before.keys() == after.keys() and a["material"] == b["material"]
            for name in before:
                assert before[name][ida].tobytes() == after[name][idb].tobytes(), name


def pack(input_file, output_file, shrink_constants=False):
    source = GLB(input_file)
    assert not {"animations", "skins", "extensionsRequired", "extensionsUsed"}.intersection(source.d)
    target = GLB()
    target.d = copy.deepcopy(source.d)
    target.d["accessors"], target.d["bufferViews"] = [], []
    summary = []
    for old, new in zip(source.d["meshes"], target.d["meshes"], strict=True):
        for a, b in zip(old["primitives"], new["primitives"], strict=True):
            summary.append(compact_primitive(source, target, a, b))
    constant_images = {}
    for index, (old, new) in enumerate(zip(source.d.get("images", []), target.d.get("images", []), strict=True)):
        payload = read_view(source, old["bufferView"])
        if shrink_constants and old.get("mimeType") == "image/png":
            replacement = constant_png(payload)
            if replacement is not None:
                payload, original_size = replacement
                constant_images[index] = original_size
        new["bufferView"] = target.view(payload)
    output_file.parent.mkdir(parents=True, exist_ok=True)
    target.save(output_file)
    verify(source, GLB(output_file), constant_images)
    return {"bytes_before": input_file.stat().st_size, "bytes_after": output_file.stat().st_size,
            "primitives": summary, "constant_images_reduced_to_one_texel": constant_images}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("input", type=Path)
    parser.add_argument("output", type=Path)
    parser.add_argument("--shrink-constants", action="store_true", help="replace wholly constant PNGs with one texel")
    options = parser.parse_args()
    assert options.input.resolve() != options.output.resolve(), "Use a separate output for verification"
    print(json.dumps(pack(options.input, options.output, options.shrink_constants), indent=2))


if __name__ == "__main__":
    main()
