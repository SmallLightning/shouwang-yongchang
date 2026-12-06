"""Extract the upper physical forge shells for Dora's static mesh cooker."""

import argparse
from collections import Counter
import json
from pathlib import Path

import numpy as np

from build_props import GAME, surface
from build_workshop_assets import forge
from restore_gable_panels import indices


SOURCE = "models/smith-main-forge.glb"
TARGET = "scene_new/collision/smith-forge-upper.glb"
SOLIDS = ("Rear hood frame post", "Right hood frame post", "Open capture hood ",
          "Open masonry flue ", "Spigot joining the roof stack ")


def triangles(part):
    points = np.asarray(part["vertices"], dtype=np.float32)
    for face in part["faces"]:
        for i in range(1, len(face)-1):
            yield points[[face[0], face[i], face[i+1]]]


def face_codes(tris):
    quantized = np.rint(np.asarray(tris)*100000).astype(np.int32)
    return Counter(tuple(sorted(map(tuple, tri))) for tri in quantized)


def export(out):
    existing = surface.GLB(GAME/SOURCE)
    visible = Counter()
    for mesh in existing.d["meshes"]:
        for primitive in mesh["primitives"]:
            vertices = existing.read(primitive["attributes"]["POSITION"])
            faces = indices(existing, primitive, len(vertices)).reshape(-1, 3)
            visible.update(face_codes(vertices[faces]))
    selected = [part for part in forge().parts if part["name"].startswith(SOLIDS)]
    parts = np.array([tri for part in selected for tri in triangles(part)])
    codes = face_codes(parts)
    if len(selected) != 11 or codes-visible:
        raise ValueError("Physics mesh does not match the active forge surface")
    vertices, order = np.unique(parts.reshape(-1, 3), axis=0, return_inverse=True)
    model = surface.GLB()
    xyz = model.acc(vertices, "VEC3")
    faces = model.acc(order, "SCALAR", 5123)
    model.d["asset"]["generator"] = "YC forge sight collision"
    model.d["nodes"] = [{"name": "Hollow forge cap and duct", "mesh": 0}]
    model.d["meshes"] = [{"primitives": [{"attributes": {"POSITION": xyz}, "indices": faces}]}]
    path = out/TARGET
    path.parent.mkdir(parents=True, exist_ok=True)
    model.save(path)
    return {"render_source": SOURCE, "collision_asset": TARGET, "parts": len(selected),
            "vertices": len(vertices), "triangles": len(parts), "exact_source_triangles": sum(codes.values()),
            "local_bounds_H": [vertices.min(0).tolist(), vertices.max(0).tolist()]}


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--output", type=Path, required=True)
    config = cli.parse_args()
    print(json.dumps(export(config.output), indent=2))
