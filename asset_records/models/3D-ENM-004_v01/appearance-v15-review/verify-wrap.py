import base64
import io
import json
from pathlib import Path
import runpy
import sys

import numpy as np
from PIL import Image


baseline, revised = map(Path, sys.argv[1:3])
old = json.loads((baseline / "model.bbmodel").read_bytes())
new = json.loads((revised / "model.bbmodel").read_bytes())
for key in old.keys() - {"elements", "textures", "outliner"}:
    assert old[key] == new[key], key
parts_old = {part["uuid"]: part for part in old["elements"]}
parts_new = {part["uuid"]: part for part in new["elements"]}
added = parts_new.keys() - parts_old.keys()


def existing_outline(nodes):
    return [
        {**node, "children": existing_outline(node["children"])} if isinstance(node, dict) else node
        for node in nodes
        if isinstance(node, dict) or node not in added
    ]


assert existing_outline(new["outliner"]) == old["outliner"]
changed = {key for key, element in parts_old.items() if element != parts_new[key]}
new_faces = [
    face["uv"] for key in changed | added
    for face in parts_new[key]["faces"].values() if face["uv"][1] >= 328
]
assert len(new_faces) == 204 and len({tuple(uv) for uv in new_faces}) == len(new_faces)
for uv in new_faces:
    assert 0 <= uv[0] < uv[2] <= 256 and 328 <= uv[1] < uv[3] <= 1024


def tex(model):
    source, = model["textures"]
    return np.asarray(Image.open(io.BytesIO(base64.b64decode(source["source"].split(",", 1)[1]))).convert("RGBA"))


before_texture, after_texture = tex(old), tex(new)
region = np.zeros(before_texture.shape[:2], dtype=bool)
for x0, y0, x1, y1 in new_faces:
    region[y0-1:y1+1, x0-1:x1+1] = True
assert np.array_equal(before_texture[~region], after_texture[~region])

tools = runpy.run_path(str(baseline / "ground-walk.py"))
glb, curves = tools["glb"], tools["exported_curves"]
a = curves(*glb(baseline / "character.glb"))
b = curves(*glb(revised / "character.glb"))
assert a.keys() == b.keys()
for channel, (mode, times, points) in a.items():
    m, t, p = b[channel]
    assert mode == m and np.array_equal(times, t) and np.array_equal(points, p)
before = tools["sample"](baseline / "character.glb", 479, 16 / 34.65)
after = tools["sample"](revised / "character.glb", 479, 16 / 34.65)
assert before["samples"] == after["samples"]
results = {
    "modified_existing_cubes": sorted(parts_new[key]["name"] for key in changed),
    "added_cubes": sorted(parts_new[key]["name"] for key in added),
    "new_unique_atlas_face_rectangles": len(new_faces),
    "texture_outside_new_faces_unchanged": True,
    "unchanged_exported_animation_channels": len(a),
    "identical_walk_support_sample_count": len(after["samples"]),
    "walk_before_sha256": before["input_sha256"],
    "walk_after_sha256": after["input_sha256"],
    "candidate_contact_metrics": tools["metrics"](after),
}
print(json.dumps(results, ensure_ascii=False, indent=2))
