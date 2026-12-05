"""Summarize measured step discontinuity and the inherited airborne offset."""
from pathlib import Path
import json
import re
import sys

folder=Path(sys.argv[1])
m=json.loads((folder/"NATIVE_LIVE_FOOT_METRICS.json").read_bytes())
doc=json.loads((folder/"LIVE_SUPPORT_SAMPLES.json").read_bytes())
log=(folder/"DORA_LIVE_SUPPORT.txt").read_text(encoding="utf-8")
step={r["frame"]:r for r in m["LOW_STEP"]["visible_rows"]}
before,after=step[72],step[73]
dt=after["t"]-before["t"]
minShift=max(0,abs(after["old"]-before["old"])-.02)
jump=m["SLOPE_JUMP"]["visible_rows"]
byFrame={r["frame"]:r for r in jump}
takeoff,=doc["live_capsule"]["SLOPE_JUMP"]["air_gates"]
first=takeoff["frame"]
air=[]
for f in range(first,len(jump)+1):
    q=byFrame[f]
    if q["ground"]:
        break
    mode=re.search(r"\[VISUAL\] SLOPE_JUMP "+str(f)+r" (\w+) (\d+)",log)
    assert mode and mode[1]=="AIR" and int(mode[2])==0
    air.append(q)
assert abs(takeoff["last_lift"]-takeoff["lift"])<1e-8 and len(air)>=20
end=next(q for q in air if abs(q["lift"])<1e-8)
summary={
    "step_boundary":{
        "before_frame":72,"after_frame":73,"dt":dt,
        "baseline_lowest_y_before_after":[before["old"],after["old"]],
        "final_lowest_y_before_after":[before["new"],after["new"]],
        "minimum_step_within_0_01_band_dora":minShift,
        "minimum_speed_within_0_01_band_dora_per_s":minShift/dt,
    },
    "jump":{
        "first_airborne_frame":first,
        "visual_offset_before_and_at_takeoff":[takeoff["last_lift"],takeoff["lift"]],
        "zero_offset_frame":end["frame"],"offset_decay_seconds":end["t"]-air[0]["t"],
        "airborne_rays":0,
        "peak_airborne_lift_frame_delta":max(abs(a["lift"]-b["lift"]) for a,b in zip(air,air[1:])),
    },
}
(folder/"TRANSITION_DETAILS.json").write_text(json.dumps(summary,indent=2)+"\n",encoding="utf-8")
print(json.dumps(summary,indent=2))

