"""Translate a single tree away from the north courtyard fence in both render variants."""
import sys

import numpy as np

from bake_tree_collision import GAME, build

sys.path.insert(0, str(GAME))
from build_npc_locomotion import Glb


TREE = GAME / "quality_models/trees-housing_n.glb"
BATCH = GAME / "scene_new/static-decor.glb"
ORIGINAL_XZ = (42.57404, 27.92155)
SHIFT_X = -.77
TREE_VERTICES = 987


def positions(glb):
    """Return mutable float views without disturbing normals, UVs, or indices."""
    used = dict.fromkeys(p["attributes"]["POSITION"]
                         for mesh in glb.doc["meshes"] for p in mesh["primitives"])
    for index in used:
        acc = glb.doc["accessors"][index]
        view = glb.doc["bufferViews"][acc["bufferView"]]
        assert acc["componentType"] == 5126 and acc["type"] == "VEC3"
        yield acc, np.ndarray((acc["count"], 3), dtype="<f4", buffer=glb.bin,
                             offset=view.get("byteOffset", 0) + acc.get("byteOffset", 0),
                             strides=(view.get("byteStride", 12), 4))


def keys(rows):
    return np.ascontiguousarray(rows).view("V12").reshape(-1)


def relocate():
    original = Glb(TREE)
    batched = Glb(BATCH)
    _, rows = next(positions(original))
    x, z = ORIGINAL_XZ
    root = rows[(abs(rows[:, 1] + .01) < .001) & (abs(rows[:, 2] - z) < .24)]
    assert len(root) > 0
    base_x = float((root[:, 0].min() + root[:, 0].max()) / 2)
    if abs(base_x - (x + SHIFT_X)) < .015:
        tree = rows[np.square(rows[:, [0, 2]] - (x + SHIFT_X, z)).sum(axis=1) < 1.7 ** 2]
        tree_keys = keys(tree)
        assert len(tree) == TREE_VERTICES and sum(
            np.count_nonzero(np.isin(keys(arr), tree_keys)) for _, arr in positions(batched)
        ) == TREE_VERTICES
        return
    assert abs(base_x - x) < .015
    tree = rows[np.square(rows[:, [0, 2]] - (x, z)).sum(axis=1) < 1.7 ** 2]
    assert len(tree) == TREE_VERTICES
    known = keys(tree)
    for glb in (original, batched):
        moved = 0
        for accessor, array in positions(glb):
            mask = np.isin(keys(array), known)
            moved += int(mask.sum())
            if mask.any():
                array[mask, 0] += SHIFT_X
                accessor["min"] = array.min(axis=0).tolist()
                accessor["max"] = array.max(axis=0).tolist()
        assert moved == TREE_VERTICES
        del array
    original.save(TREE)
    batched.save(BATCH)


if __name__ == "__main__":
    relocate()
    build()
