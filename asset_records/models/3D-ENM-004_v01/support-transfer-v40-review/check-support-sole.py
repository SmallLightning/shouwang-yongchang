"""Measure the lowest local outsole surface at the matched capture frames."""
import json
from math import pi, tan
from pathlib import Path
import runpy
import sys

import numpy as np

asset, output = map(Path, sys.argv[1:])
old = asset / "ramp-contact-v39-review"
fit = runpy.run_path(str(asset / "appearance-v14-review/fit-coat-motion.py"))
read = runpy.run_path(str(asset / "foot-surface-v37-review/review-foot-replay.py"))
load = runpy.run_path(str(asset / "locomotion-v32-review/build-profile.py"))
model = fit["Model"](output / "character.glb")
shoes = {k: np.unique(np.round(v, 9), axis=0) for k, v in load["shoe_vertices"](model).items()}
frames = json.loads((old / "CONTACT_GEOMETRY.json").read_bytes())["cases"]
profile = json.loads((output / "SUPPORT_PROFILE.json").read_bytes())["cases"]
native = json.loads((output / "NATIVE_SUPPORT_METRICS.json").read_bytes())
rows = read["SOLE"].findall((old / "DORA_RAMP_CONTACT.txt").read_text(encoding="utf-8"))
slope, scale = tan(14*pi/180), 16/33.585
result = {}
for case, spec in profile.items():
    frame = native[case]["v39_worst_frame_comparison"]["frame"]
    row, = [q for q in frames[case] if q["frame"] == frame]
    t = row["t"] - frames[case][0]["t"]
    pose = model.world(model.curves(spec["clip"]), t)
    samples = [float(r[11])-slope*float(r[10]) for r in rows if r[0] == case]
    plane = float(np.median(samples))
    assert max(abs(y-plane) for y in samples) < 2e-6
    feet = {}
    for foot, vertices in shoes.items():
        base = vertices[np.isclose(vertices[:, 1], vertices[:, 1].min(), atol=1e-8)]
        points = (base @ pose[model.ids[foot]].T)[:, :3]*scale*[-1,1,-1] + row["carrier"]
        gaps = points[:,1] - (plane + slope*points[:,2])
        feet[foot] = {"lowest_local_outsole_vertex_count": int(len(base)),
                      "points_within_0_01_dora": int(np.count_nonzero(abs(gaps) <= .01)),
                      "minimum_gap_dora": float(gaps.min()), "maximum_gap_dora": float(gaps.max())}
    result[case] = {"frame": frame, "feet": feet}
print(json.dumps(result, indent=2))
(output / "CAPTURE_OUTSOLE_METRICS.json").write_text(json.dumps(result, indent=2)+"\n",encoding="utf-8")

