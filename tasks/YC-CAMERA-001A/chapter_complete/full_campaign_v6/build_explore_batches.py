"""Split the existing tactical atlas into distant exploration groups."""
from copy import deepcopy
import json
from pathlib import Path
import sys

import numpy as np

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT.parents[2] / "YC-012A/tools"))
from glb import GLB


# Disjoint groups containing complete buildings, with clear space between them.
GROUPS = {
    "north-homes": ([(40,83,23,39)], ["north-court-home-","north-house-"]),
    "market": ([(52,70,71,88)], ["market-row-","market-stall-"]),
    "south-homes": ([(76,94,78,94)], ["south-house-"]),
    "outlying-buildings": (
        [(109,122,23,36),(137,143,38,45),(119,128,44,54),(33,38,85,91),(103.9,112,89,98),(145,150,100,107)],
        ["ancestral-main","yard-tool","smith-main","survey-tool","granary-main","farm-tool"],
    ),
}


def build():
    original = GLB(ROOT / "scene_new/tactical-scene.glb")
    assert original.d["nodes"] == [{"mesh": 0}]
    original_prims = original.d["meshes"][0]["primitives"]
    group_geometry = {name: [] for name in GROUPS}
    for primitive in original_prims:
        attributes = {key: original.read(index) for key, index in primitive["attributes"].items()}
        positions = attributes["POSITION"]
        indices = original.read(primitive["indices"]).reshape(-1, 3)
        triangles = positions[indices, :]
        for name, (boxes, _) in GROUPS.items():
            included = np.zeros(len(triangles), dtype=bool)
            for x0,x1,z0,z1 in boxes:
                inside = ((triangles[:, :, 0] > x0) & (triangles[:, :, 0] < x1)
                          & (triangles[:, :, 2] > z0) & (triangles[:, :, 2] < z1))
                assert not np.any(inside.any(axis=1) & ~inside.all(axis=1)), name
                included |= inside.all(axis=1)
            selected = indices[included].reshape(-1)
            if len(selected) > 0:
                kept, remapped = np.unique(selected, return_inverse=True)
                group_geometry[name].append((primitive["material"], {k: a[kept] for k, a in attributes.items()}, remapped))
    # The map uses one shared atlas per batch; geometry and vertex attributes are unchanged.
    for name, parts in group_geometry.items():
        assert parts and sum(len(p[2]) for p in parts) > 3000, name
        out = GLB()
        for field in ("materials", "textures", "samplers", "extensionsUsed", "extensionsRequired"):
            if field in original.d:
                out.d[field] = deepcopy(original.d[field])
        images = deepcopy(original.d["images"])
        for image in images:
            current = original.d["bufferViews"][image["bufferView"]]
            offset = current.get("byteOffset", 0)
            image["bufferView"] = out.view(original.buf[offset:offset + current["byteLength"]])
        out.d["images"] = images
        types = {key: original.d["accessors"][index]["type"]
                 for primitive in original_prims for key, index in primitive["attributes"].items()}
        primitives = []
        for material, attrs, indices in parts:
            data = {k: out.acc(values, types[k]) for k, values in attrs.items()}
            primitives.append({"attributes": data, "indices": out.acc(indices, "SCALAR", 5125), "material": material})
        out.d["nodes"] = [{"mesh": 0}]
        out.d["meshes"] = [{"primitives": primitives}]
        out.save(ROOT / f"scene_new/explore-{name}.glb")
        print(name, sum(len(part[2]) for part in parts) // 3, "source triangles")
    lua = ["return {"]
    for name, (boxes, prefixes) in GROUPS.items():
        areas = ",".join("{"+",".join(map(str, box))+"}" for box in boxes)
        ids = ",".join(map(json.dumps, prefixes))
        lua.append(f' {{id={json.dumps(name)},areas={{{areas}}},prefixes={{{ids}}}}},')
    (ROOT / "ExploreBatchData.lua").write_text("\n".join([*lua, "}"])+"\n", encoding="utf-8")


if __name__ == "__main__":
    build()
