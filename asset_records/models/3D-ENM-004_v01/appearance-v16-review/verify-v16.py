import json
from pathlib import Path
import runpy
import sys

import numpy as np


base, tools, candidate = map(Path, sys.argv[1:])
verify = runpy.run_path(str(tools / "ground-walk.py"))
export = verify["exported_curves"]
gltf = verify["glb"]
old_doc, old_data = gltf(base / "character.glb")
doc, data = gltf(candidate)
a, b = export(old_doc, old_data), export(doc, data)
assert a.keys() == b.keys()
changed = [
    [clip, doc["nodes"][node]["name"], field]
    for (clip, node, field), (mode, time, path) in a.items()
    if (mode != b[(clip,node,field)][0] or
        not np.array_equal(time,b[(clip,node,field)][1]) or
        not np.array_equal(path,b[(clip,node,field)][2]))
]
assert changed == [["DeepBend", "SkirtL", "translation"]]
baseline_walk = verify["sample"](base / "character.glb", 479, 16/34.65)
candidate_walk = verify["sample"](candidate, 479, 16/34.65)
assert baseline_walk["samples"] == candidate_walk["samples"]
test = runpy.run_path(str(tools / "fit-coat-motion.py"))
model = test["Model"](candidate)
clearance = {}
for clip in ("Walk", "DeepBend", "BendKnee"):
    curves = model.curves(clip)
    rows = [
        [t, *(int(np.count_nonzero(test["score"](model, curves, bone, t))) for bone in test["SKIRTS"])]
        for t in np.linspace(0,1,480).tolist()
    ]
    assert all(row[1:] == [0,0] for row in rows), clip
    clearance[clip] = rows
print(json.dumps({
    "input_sha256": candidate_walk["input_sha256"],
    "unchanged_animation_channels": len(a)-len(changed),
    "changed_animation_channels": changed,
    "identical_walk_sole_samples": len(baseline_walk["samples"]),
    "walk_metrics": verify["metrics"](candidate_walk),
    "clearance_samples_hz": 479,
    "clearance_points": clearance,
}, indent=2))
