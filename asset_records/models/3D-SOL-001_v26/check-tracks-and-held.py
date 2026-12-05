
"""Compare v25 and v26 animation and front visibility from the retained native evidence."""
import hashlib
import json
from pathlib import Path
import runpy
import sys

import numpy as np
from PIL import Image

repo, old, new, evidence = map(Path, sys.argv[1:])
base = repo / "asset_records/models/3D-VMD-008_v01/runtime-attachment-v01"
fixture = runpy.run_path(str(base / "equipment-follow/build-equipment-follow.py"))["fixture"]
reader = runpy.run_path(str(repo / "asset_records/models/3D-ENM-004_v01/appearance-v14-review/fit-coat-motion.py"))
a, ab = fixture.read_glb(old)
b, bb = fixture.read_glb(new)

def tracks(doc, raw):
    access = reader["accessor"]
    result = {}
    for clip in doc["animations"]:
        for channel in clip["channels"]:
            node = doc["nodes"][channel["target"]["node"]]["name"]
            sampler = clip["samplers"][channel["sampler"]]
            key = (clip["name"], node, channel["target"]["path"])
            assert key not in result
            result[key] = (
                sampler["interpolation"],
                access(doc, raw, sampler["input"]).tobytes(),
                access(doc, raw, sampler["output"]).tobytes(),
            )
    return result

aa, ba = tracks(a, ab), tracks(b, bb)
assert aa == ba and len(aa) == 78
assert a["nodes"] == b["nodes"]

def shape_targets(doc, raw):
    access = reader["accessor"]
    result = {}
    for node in doc["nodes"]:
        if "mesh" not in node:
            continue
        mesh = doc["meshes"][node["mesh"]]
        for primitive in mesh["primitives"]:
            values = primitive.get("targets")
            if values:
                target, = values
                result[node["name"]] = {
                    key: access(doc, raw, value).tobytes() for key, value in target.items()
                }
    return result

ma, mb = shape_targets(a, ab), shape_targets(b, bb)
assert ma.keys() == mb.keys()
changed = [name for name in ma if ma[name] != mb[name]]
assert set(changed) == {"front skirt panel L", "front skirt panel R"}

def rgb(tag):
    with Image.open(evidence / "frames" / (tag + ".png")) as frame:
        return np.asarray(frame.convert("RGB"))

bare_before, bare_after = (rgb("DEEP_FRONT_" + v) for v in ("OLD", "NEW"))
held_before, held_after = (rgb("DEEP_HELD_FRONT_" + v) for v in ("OLD", "NEW"))
bare = np.any(bare_before != bare_after, axis=2)
held = np.any(held_before != held_after, axis=2)
assert np.array_equal(bare, held)
assert np.array_equal(bare_after[bare], held_after[held])
y, x = np.where(bare)
sha = lambda path: hashlib.sha256(path.read_bytes()).hexdigest()
record = {
    "comparison_sha256": sha(old),
    "runtime_sha256": sha(new),
    "unchanged_tracks": len(aa),
    "changed_morph_meshes": changed,
    "front_worn_and_hidden_bow": {
        "changed_pixels": int(bare.sum()),
        "region": [int(x.min()), int(y.min()), int(x.max()), int(y.max())],
        "masks_identical": True,
        "candidate_pixels_on_masks_identical": True,
    },
}
(evidence / "TRACKS_AND_HELD_VISIBILITY.json").write_text(json.dumps(record, indent=2) + "\n", encoding="utf-8")
