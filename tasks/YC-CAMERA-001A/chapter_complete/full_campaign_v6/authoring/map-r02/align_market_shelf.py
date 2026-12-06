"""Apply the authored shelf transform to its vertices in the current map batch."""
import argparse
import json
from pathlib import Path
import sys

import numpy as np

HERE = Path(__file__).resolve().parent
GAME = HERE.parents[1]
sys.path.insert(0, str(GAME.parents[2] / "YC-012A/tools"))
from glb import GLB


def attributes(model, primitive):
    return model.d["meshes"][0]["primitives"][primitive]["attributes"]


def replace_values(model, index, data):
    accessor = model.d["accessors"][index]
    view = model.d["bufferViews"][accessor["bufferView"]]
    payload = data.astype("<f4").tobytes()
    assert accessor["componentType"] == 5126 and "byteStride" not in view
    assert len(payload) == view["byteLength"] and not accessor.get("byteOffset")
    offset = view.get("byteOffset", 0)
    model.buf[offset:offset + len(payload)] = payload
    accessor.update(min=data.min(axis=0).tolist(), max=data.max(axis=0).tolist())


def align(source, output):
    layout = json.loads((HERE / "layout-r02-additions.json").read_bytes())
    shelf = next(item for item in layout["placements"] if item["id"] == "B-SHELF")
    single = GLB(GAME / "scene_new/layout_r02/B-SHELF.glb")
    batch = GLB(source)
    local, merged = attributes(single, 0), attributes(batch, 1)
    uv = batch.read(merged["TEXCOORD_0"])
    # The shelf occupies the second of the eight atlas tiles in finish_layout.py.
    selected = (uv[:, 0] > .25) & (uv[:, 0] < .50) & (uv[:, 1] > 0) & (uv[:, 1] < .50)
    np.testing.assert_allclose(
        uv[selected], (single.read(local["TEXCOORD_0"]) + [1, 0]) / [4, 2], atol=1e-6)

    angle = np.radians(shelf["yaw"])
    c, s = np.cos(angle), np.sin(angle)
    rotation = np.array(((c, 0, s), (0, 1, 0), (-s, 0, c)))
    x, z = shelf["center"]
    for key in ("POSITION", "NORMAL", "TANGENT"):
        values = batch.read(merged[key])
        unplaced = single.read(local[key])
        authored = unplaced[:, :3] @ rotation
        if key == "POSITION":
            authored += (x, 0, z)
            original = unplaced + (66.26, 0, 74.67)
        else:
            original = unplaced[:, :3]
        existing = values[selected, :3]
        if not np.allclose(existing, authored, rtol=0, atol=1e-5):
            np.testing.assert_allclose(existing, original, rtol=0, atol=1e-5)
            values[selected, :3] = authored
            replace_values(batch, merged[key], values)
    output.parent.mkdir(parents=True, exist_ok=True)
    batch.save(output)
    print(f"{selected.sum()} shelf vertices aligned to {x}, {z} at {shelf['yaw']} degrees")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source", type=Path)
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    align(args.source, args.output)
