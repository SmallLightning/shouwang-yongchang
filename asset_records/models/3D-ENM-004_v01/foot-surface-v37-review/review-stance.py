"""Verify static pose evidence against the final native samples."""
from hashlib import sha256
import csv
import json
from pathlib import Path
import runpy
import sys

folder,host=map(Path,sys.argv[1:])
analysis=runpy.run_path(str(folder/"review-foot-replay.py"))
declared=json.loads((folder/"DORA_STANCE_INPUTS.json").read_bytes())
sha=lambda p:sha256(p.read_bytes()).hexdigest()
for r in declared:
    n=r["file"]
    assert sha((folder if n=="stance-ray-replay.lua" else host)/n)==r["sha256"]
assert sha(folder/"STANCE_POINTS.csv")==sha(host/"stance-points-001.csv")
raw=(folder/"DORA_STANCE.txt").read_text()
description=json.loads((folder/"STANCE_TRIAL.json").read_bytes())
assert f'[SHOE] DONE rays={description["probe_rows"]} pairs=8' in raw
tables={}
sinks={}
for case,pose,foot,count,a,b,geom,id,x,y,z,ref in analysis["SOLE"].findall(raw):
    assert int(count)==184
    row=tables.setdefault(case,{})
    assert foot not in row.setdefault(pose,{})
    row[pose][foot]={"min_vertical_gap_dora":float(a),"surface":geom}
    sinks[int(id)]=(case,pose,foot,float(x),float(y),float(z),float(ref),float(a))
assert len(sinks)==8
seen=0
with (folder/"STANCE_POINTS.csv").open() as f:
    for line in csv.reader(f):
        k=int(line[0])
        if k not in sinks:
            continue
        c,q,u,x,y,z,gap_from_dora,difference=sinks[k]
        assert tuple(line[1:4])==(c,q,u) and max(abs(float(a)-b) for a,b in zip(line[5:],(x,y,z)))<2e-9
        assert abs(y-gap_from_dora-difference)<2e-9
        seen+=1
assert seen==8
for case,sets in tables.items():
    assert [sorted(v) for v in sets.values()]==[["FootL","FootR"]]*2
    assert min(v["min_vertical_gap_dora"] for v in sets["1"].values())<-.01
    assert max(abs(v["min_vertical_gap_dora"]) for v in sets["2"].values())<1e-6
    assert min(v["static_exported_cube_gap_projection_lower_bound_bb"] for v in description["cases"][case]["checks"].values())>=.1
mapped={case:{"reference":pair["1"],"trial":pair["2"]} for case,pair in tables.items()}
out={"raw_sha256":sha(folder/"DORA_STANCE.txt"),"pose_sha256":sha(folder/"STANCE_TRIAL.json"),"rays":description["probe_rows"],
     "standing_pose_results":mapped,"checks":"Static geometric trial only. No exported animation, native asset or contact constraint."}
(folder/"STANCE_REPLAY_METRICS.json").write_text(json.dumps(out,indent=2)+"\n",encoding="utf-8")
print(json.dumps(mapped,indent=2))
