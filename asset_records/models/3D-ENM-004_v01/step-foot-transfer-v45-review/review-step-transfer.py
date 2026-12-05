"""Summarize complete shoe mesh contacts on the native low-step collider."""
from pathlib import Path
import json
import re
import runpy
import sys

asset,out=map(Path,sys.argv[1:])
profile=json.loads((out/"SUPPORT_PROFILE.json").read_bytes())
meta=profile["cases"]["LOW_STEP"]
read=runpy.run_path(str(asset/"foot-surface-v37-review/review-foot-replay.py"))
raw=(out/"DORA_STEP_TRANSFER_R2.txt").read_text(encoding="utf-8")
assert "[error]" not in raw and f"[SHOE] DONE rays={profile['rays']} pairs={4*meta['substeps']}" in raw
elapsed=[float(v) for v in re.findall(r"\[STANCE\] FRAME "+meta["clip"]+r" ([\d.]+)",raw)]
assert len(elapsed)>=20 and all(a<b for a,b in zip(elapsed,elapsed[1:]))
duration=float(re.search(r"\[STANCE\] PLAY "+meta["clip"]+r" ([\d.]+)",raw)[1])
assert abs(duration-meta["duration"])<1e-6
runs={}
for case,frame,foot,n,low,high,surface,vertex,x,y,z,hit in read["SOLE"].findall(raw):
    assert case=="LOW_STEP" and int(n)==184 and surface in {"floor","step"}
    assert abs(float(y)-float(hit)-float(low))<2e-9
    record=runs.setdefault(int(frame),{})
    assert foot not in record
    record[foot]={"min":float(low),"terrain":surface}
assert sorted(runs)==list(range(1,meta["substeps"]+1))
assert all(set(row)=={"FootL","FootR","OldFootL","OldFootR"} for row in runs.values())
stats={}
for name,frames in (("original_frame_times",sorted(runs)[::4]),("all_sample_times",sorted(runs))):
    for key in ("Old",""):
        pts=[min(runs[f][key+side]["min"] for side in ("FootR","FootL")) for f in frames]
        stats[name+"_"+("v44" if key else "v45")]={"samples":len(pts),"below_band":sum(x<-.01 for x in pts),
                                                 "both_above_band":sum(x>.01 for x in pts),
                                                 "minimum":min(pts),"maximum":max(pts)}
stats["key_measured_frames"]={str(f):runs[(f-meta["first_frame"])*4+1] for f in (67,68,72,73,75,78)}
stats["failed_candidate_substeps"]=[f for f in runs if not -.01<=min(runs[f][n]["min"] for n in ("FootL","FootR"))<=.01]
stats["native_playback_samples"]=len(elapsed)
(out/"NATIVE_STEP_TRANSFER.json").write_text(json.dumps(stats,indent=2)+"\n",encoding="utf-8")
print(json.dumps(stats,indent=2))


