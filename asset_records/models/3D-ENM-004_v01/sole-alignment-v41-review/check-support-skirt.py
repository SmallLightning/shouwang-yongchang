"""Recompute the continuous skirt bounds on the new exported support clips."""
import json
from pathlib import Path
import runpy
import sys

asset, output = map(Path, sys.argv[1:])
profile = json.loads((output / "SUPPORT_PROFILE.json").read_bytes())
fit = runpy.run_path(str(asset / "appearance-v14-review/fit-coat-motion.py"))
proof = runpy.run_path(str(asset / "appearance-v18-review/verify-continuous-clearance.py"))
durations = {row["clip"]: row["duration"] for row in profile["cases"].values()}

class UnitTimeModel(fit["Model"]):
    def curves(self, name):
        tracks = super().curves(name)
        return {node: {field: (times.astype(float) / durations[name], values)
                       for field, (times, values) in by_field.items()} for node, by_field in tracks.items()}

model = UnitTimeModel(output / "character.glb")
model.boxes = proof["enclose_exported_cubes"](model)
summary = {}
for clip in durations:
    detail = proof["analyze"](model, fit, clip, .1 / proof["BLOCKBENCH_UNITS"])
    summary[clip] = detail
    print(clip, detail["certified_intervals"], detail["certified_projection_gap_lower_bound_blockbench_units"], flush=True)
(output / "CONTINUOUS_SKIRT_CLEARANCE.json").write_text(json.dumps(summary, indent=2)+"\n", encoding="utf-8")
assert all(d["certified_projection_gap_lower_bound_blockbench_units"] is not None
           and d["certified_projection_gap_lower_bound_blockbench_units"] >= .1 for d in summary.values())

