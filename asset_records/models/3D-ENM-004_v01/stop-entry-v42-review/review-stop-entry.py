"""Compare the retained stop window separately from the added real walking samples."""
from collections import Counter
from hashlib import sha256
from pathlib import Path
import json
import re
import runpy
import sys

asset, output=map(Path,sys.argv[1:])
profile=json.loads((output/"SUPPORT_PROFILE.json").read_bytes())
assert sha256((output/"character.glb").read_bytes()).hexdigest()==profile["asset_sha256"]
proof=runpy.run_path(str(asset/"foot-surface-v37-review/review-foot-replay.py"))
log=(output/"DORA_STOP_ENTRY_R2.txt").read_text(encoding="utf-8")
assert "[error]" not in log and f"[SHOE] DONE rays={profile['rays']} pairs=8508" in log
data={}
for case,i,kind,n,minimum,maximum,body,vertex,x,y,z,hit in proof["SOLE"].findall(log):
    assert int(n)==(184 if kind.startswith("Foot") else 8)
    assert body==("ramp" if case=="RAMP" else "longRamp")
    assert abs(float(y)-float(hit)-float(minimum))<2e-9
    row=data.setdefault(case,{}).setdefault(int(i),{})
    assert kind not in row
    row[kind]={"min":float(minimum),"max":float(maximum)}
for case,i,kind,n in re.findall(r"\[BAND\] (\w+) (\d+) (\w+) (\d+)",log):
    data[case][int(i)][kind]["within"]=int(n)
metrics={}
for case, spec in profile["cases"].items():
    phases = {"before_stop":Counter(),"overlap":Counter()}
    expected = {"FootL","FootR","SoleL","SoleR","OldSoleL","OldSoleR"}
    assert sorted(data[case])==list(range(1,spec["substeps"]+1))
    series=[]
    for i,row in data[case].items():
        assert set(row)==expected
        group="overlap" if i>=spec["overlap_start_substep"] else "before_stop"
        by=phases[group]
        by["samples"]+=1
        same=min("LR",key=lambda side:row["OldSole"+side]["min"])
        previous=row["OldSole"+same]["within"]
        candidate=row["Sole"+same]["within"]
        closest=min("LR",key=lambda side:row["Sole"+side]["min"])
        lowest=min(row["FootL"]["min"],row["FootR"]["min"])
        by["baseline_eight_points"]+=previous==8
        by["candidate_same_foot_eight_points"]+=candidate==8
        by["candidate_closest_foot_eight_points"]+=row["Sole"+closest]["within"]==8
        by["candidate_penetration_below_band"]+=lowest<-.01
        by["candidate_both_above_band"]+=lowest>.01
        series.append({"substep":i,"received_source_frame":spec["first_frame"]+(i-1)//4,
                       "phase":group,"chosen_side":same,"old_points":previous,"new_points":candidate,
                       "candidate_lowest_gap":lowest,
                       "chosen_shoe_edge_gap":row["Sole"+same]["max"]})
    clip=spec["clip"]
    play=float(re.search(r"\[STANCE\] PLAY "+clip+r" ([\d.]+)",log)[1])
    elapsed=[float(t) for t in re.findall(r"\[STANCE\] FRAME "+clip+r" ([\d.]+)",log)]
    assert len(elapsed)>=120 and all(a<b for a,b in zip(elapsed,elapsed[1:]))
    assert abs(play-spec["duration"])<1e-7
    for name,counters in phases.items():
        sample=[r for r in series if r["phase"]==name]
        counters["min_candidate_gap"]=min(r["candidate_lowest_gap"] for r in sample)
        counters["max_candidate_lower_shoe_gap"]=max(r["candidate_lowest_gap"] for r in sample)
    entry=series[spec["overlap_start_substep"]-1]
    metrics[case]={"phases":phases,"at_stop_entry":entry,"native_play_samples":len(elapsed),"series":series}
    print(case,json.dumps(phases),"entry",entry)
(output/"STOP_ENTRY_METRICS.json").write_text(json.dumps(metrics,indent=2)+"\n",encoding="utf-8")



