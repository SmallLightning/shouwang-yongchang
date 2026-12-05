"""Prove skirt-to-leg clearance between the exported slope-settle keyframes."""
import json
from pathlib import Path
import runpy
import sys

asset, output = map(Path, sys.argv[1:])
author = runpy.run_path(str(output / "author-stance.py"))
fit = runpy.run_path(str(asset / "appearance-v14-review/fit-coat-motion.py"))
proof = runpy.run_path(str(asset / "appearance-v18-review/verify-continuous-clearance.py"))

class UnitTimeModel(fit["Model"]):
    def curves(self, name):
        return {node: {kind: (times / author["DURATION"], values) for kind, (times, values) in tracks.items()}
                for node, tracks in super().curves(name).items()}

model = UnitTimeModel(output / "character.glb")
model.boxes = proof["enclose_exported_cubes"](model)
summary = {}
for clip in author["CLIPS"].values():
    detail = proof["analyze"](model, fit, clip, 0.1 / proof["BLOCKBENCH_UNITS"])
    assert not detail["unresolved_intervals"] and not detail["intersecting_midpoint_intervals"]
    assert not detail["target_gap_unproven_intervals"]
    summary[clip] = detail
    print(clip, detail["certified_intervals"], detail["certified_projection_gap_lower_bound_blockbench_units"])
(output / "CONTINUOUS_SKIRT_CLEARANCE.json").write_text(json.dumps(summary, indent=2) + "\n", encoding="utf-8")

