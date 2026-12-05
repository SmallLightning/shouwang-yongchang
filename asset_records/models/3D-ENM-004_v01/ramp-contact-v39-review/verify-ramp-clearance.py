"""Bound clearance on the interpolated diagnostic GLB, not only the trace knots."""
import json
from pathlib import Path
import runpy
import sys

asset, output = map(Path, sys.argv[1:])
fit = runpy.run_path(str(asset / "appearance-v14-review/fit-coat-motion.py"))
proof = runpy.run_path(str(asset / "appearance-v18-review/verify-continuous-clearance.py"))
spec = json.loads((output / "EXPORTED_TRACES.json").read_bytes())
durations = {spec[key]["clip"]: spec[key]["duration"] for key in ("RAMP", "RAMP_RESTART")}

class UnitTimeModel(fit["Model"]):
    def curves(self, name):
        tracks = super().curves(name)
        return {node: {field: (times.astype(float) / float(times[-1]), values)
                       for field, (times, values) in by_field.items()} for node, by_field in tracks.items()}

model = UnitTimeModel(output / "character.glb")
model.boxes = proof["enclose_exported_cubes"](model)
summary = {}
for clip in durations:
    detail = proof["analyze"](model, fit, clip, .1 / proof["BLOCKBENCH_UNITS"])
    summary[clip] = detail
    print(clip, {k:v for k,v in detail.items() if not k.endswith("glb_units")}, flush=True)
(output / "CONTINUOUS_SKIRT_CLEARANCE.json").write_text(json.dumps(summary, indent=2)+"\n", encoding="utf-8")

failed = [clip for clip, detail in summary.items()
          if detail["unresolved_intervals"] or detail["intersecting_midpoint_intervals"]
          or detail["target_gap_unproven_intervals"]
          or detail["certified_projection_gap_lower_bound_blockbench_units"] is None
          or detail["certified_projection_gap_lower_bound_blockbench_units"] < .1]
if failed:
    sys.exit("Skirt clearance check failed: " + ", ".join(failed))
