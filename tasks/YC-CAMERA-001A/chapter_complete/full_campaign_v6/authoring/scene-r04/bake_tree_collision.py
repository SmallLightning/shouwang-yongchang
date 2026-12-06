"""Fit one low trunk box per tree in the nine rendered village tree batches."""
import json
import struct
from pathlib import Path

import numpy as np


GAME = Path(__file__).resolve().parents[2]
TRUNK_BASE_Y = -0.01
BOX_TOP = 1.08


def vertices(path):
    data = path.read_bytes()
    magic, version, size, n, kind = struct.unpack_from("<4sIIII", data)
    assert (magic, version, size, kind) == (b"glTF", 2, len(data), 0x4E4F534A)
    doc = json.loads(data[20:20 + n])
    assert len(doc["nodes"]) == 1
    node = doc["nodes"][0]
    assert not set(("matrix", "translation", "rotation", "scale")) & node.keys()
    for primitive in doc["meshes"][node["mesh"]]["primitives"]:
        accessor = doc["accessors"][primitive["attributes"]["POSITION"]]
        view = doc["bufferViews"][accessor["bufferView"]]
        assert accessor["componentType"] == 5126 and accessor["type"] == "VEC3"
        offset = 28 + n + view.get("byteOffset", 0) + accessor.get("byteOffset", 0)
        yield np.ndarray((accessor["count"], 3), dtype="<f4", buffer=data,
                         offset=offset, strides=(view.get("byteStride", 12), 4))



def placed_tree_ranges(path):
    """Return ordered mesh ranges and measured collision boxes on rebuilt batches."""
    with path.open("rb") as raw:
        magic, version, _, size, kind = struct.unpack("<4sIIII", raw.read(20))
        assert (magic, version, kind) == (b"glTF", 2, 0x4E4F534A)
        document = json.loads(raw.read(size))
    return document.get("asset", {}).get("extras", {}).get("ycBroadleafTreeParts")


def bounds(path):
    rebuilt=placed_tree_ranges(path)
    if rebuilt:
        for row in rebuilt:
            x, _, z, w, _, d = row['box']
            yield x, z, w, d
        return
    xyz = np.concatenate(list(vertices(path)))
    low = xyz[xyz[:, 1] < .055][:, [0, 2]]
    groups = []
    for point in np.unique(low.round(5), axis=0):
        group = next((cluster for cluster in groups
                      if np.linalg.norm(cluster[0] - point) < .7), None)
        if group is None:
            groups.append([point])
        else:
            group.append(point)
    for group in groups:
        # The seven-sided base is wider than the upper end of the leaning trunk.
        # Inset each face slightly to avoid an invisible snag at the box corners.
        assert len(group) == 7
        low, high = np.min(group, axis=0), np.max(group, axis=0)
        x, z = (low + high) / 2
        width, depth = (high - low) * .93
        assert .16 < width < .40 and .16 < depth < .40
        assert np.count_nonzero(xyz[:, 1] > BOX_TOP) > 0
        yield x, z, width, depth


def build(paths=None, output=GAME):
    if paths is None:
        paths = sorted((GAME / "quality_models").glob("trees-*.glb"))
    assert len(paths) == 9
    lines = ["-- Fitted from the runtime GLBs by authoring/scene-r04/bake_tree_collision.py.",
             "return {"]
    middle = (BOX_TOP + TRUNK_BASE_Y) / 2
    height = BOX_TOP - TRUNK_BASE_Y
    for path in paths:
        lines.append(' {"' + path.stem + '",{')
        rebuilt=placed_tree_ranges(path)
        if rebuilt:
            lines.extend("  {"+",".join(f"{value:.5f}" for value in row["box"])+"}," for row in rebuilt)
        else:
            for x, z, width, depth in bounds(path):
                lines.append(f"  {{{x:.5f},{middle:.3f},{z:.5f},{width:.5f},{height:.3f},{depth:.5f}}},")
        lines.append(" }},")
    lines.append("}")
    (output / "TreeTrunkCollision.lua").write_text("\n".join(lines) + "\n", encoding="utf-8")


if __name__ == "__main__":
    build()
