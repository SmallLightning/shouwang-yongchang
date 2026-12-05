"""Audit the full shoe and lowest outsole groups in the actual native ray replay."""
from collections import Counter
from math import atan2, degrees, hypot
import csv
from pathlib import Path
import json
import re
import runpy
import sys

import numpy as np


def horizontal_shift(trial):
    maximum = {}
    active = {}
    with (trial/"SUPPORT_POINTS.csv").open(encoding="ascii") as points:
        for _, case, frame, probe, vertex, x, _, z in csv.reader(points):
            if probe.startswith("Foot"):
                continue
            key = (case, int(frame), probe[-1], int(vertex))
            xy = float(x), float(z)
            if probe.startswith("Sole"):
                active[key] = xy
            else:
                newer = active.pop(key)
                distance = hypot(xy[0]-newer[0], xy[1]-newer[1])
                if case not in maximum or distance > maximum[case]["max_dora"]:
                    maximum[case] = {"max_dora":distance,"substep":int(frame),"foot":probe[-1],"vertex":int(vertex)}
    assert not active
    return maximum



asset, output = map(Path, sys.argv[1:])
profile = json.loads((output/"SUPPORT_PROFILE.json").read_bytes())
proof = runpy.run_path(str(asset/"foot-surface-v37-review/review-foot-replay.py"))
log = (output/"DORA_SOLE_ALIGNMENT_R2.txt").read_text(encoding="utf-8")
assert "[error]" not in log and f"[SHOE] DONE rays={profile['rays']} pairs=7740" in log
frames = json.loads((asset/"ramp-contact-v39-review/CONTACT_GEOMETRY.json").read_bytes())["cases"]
rows = {}
for case, frame, foot, n, low, high, surface, point, x, y, z, hit in proof["SOLE"].findall(log):
    assert int(n)==(184 if foot.startswith("Foot") else 8)
    assert surface == ("ramp" if case=="RAMP" else "longRamp")
    row=rows.setdefault(case,{}).setdefault(int(frame),{})
    assert foot not in row and abs(float(y)-float(hit)-float(low))<2e-9
    row[foot]={"minimum":float(low),"maximum":float(high)}
for case, frame, foot, count in re.findall(r"\[BAND\] (\w+) (\d+) (\w+) (\d+)",log):
    rows[case][int(frame)][foot]["within_band"]=int(count)
helpers = runpy.run_path(str(asset/"appearance-v14-review/fit-coat-motion.py"))
model = helpers["Model"](output/"character.glb")
previous = helpers["Model"](asset/"support-transfer-v40-review/character.glb")
summary = {}
foot_displacement = horizontal_shift(output)
for case,spec in profile["cases"].items():
    data=rows[case]
    assert sorted(data)==list(range(1,spec["substeps"]+1))
    assert all(set(row)=={"FootL","FootR","SoleL","SoleR","OldSoleL","OldSoleR"} for row in data.values())
    counts, all_old, all_new = Counter(),[],[]
    remainder = []
    for i, record in data.items():
        foot_l, foot_r = record["FootL"]["minimum"],record["FootR"]["minimum"]
        counts["samples"]+=1
        counts["any_below_band"]+=min(foot_l,foot_r)<-.01
        counts["both_above_band"]+=min(foot_l,foot_r)>.01
        baseline_side=min("LR",key=lambda side: record["OldSole"+side]["minimum"])
        candidate_side=min("LR",key=lambda side: record["Sole"+side]["minimum"])
        old_count=record["OldSole"+baseline_side]["within_band"]
        new_count=record["Sole"+baseline_side]["within_band"]
        selected_count=record["Sole"+candidate_side]["within_band"]
        counts["old_selected_sole_8_of_8"]+=old_count==8
        counts["new_same_sole_8_of_8"]+=new_count==8
        counts["new_closest_sole_8_of_8"]+=selected_count==8
        counts["closest_sole_changed"]+=baseline_side!=candidate_side
        all_old.append(old_count)
        all_new.append(new_count)
        if new_count != 8:
            row = frames[case][(i-1)//4]
            remainder.append({"substep":i,"source_frame":row["frame"],"source_clip":row["clip"],"points_within_band":new_count})
    out=dict(counts)
    out["max_relative_horizontal_outsole_vertex_shift"]=foot_displacement[case]
    out["remaining_partial_outsole"] = remainder
    out["mean_points_in_band_same_sole_before_after"]=[float(np.mean(all_old)),float(np.mean(all_new))]
    reference=151 if case=="RAMP" else 199
    beginning=129 if case=="RAMP" else 101
    recorded=data[1+(reference-beginning)*4]
    out["original_critical_frame"]=reference
    out["critical_frame"]=recorded
    clip=spec["clip"]
    actual=[float(t) for t in re.findall(r"\[STANCE\] FRAME "+clip+r" ([\d.]+)",log)]
    play=float(re.search(r"\[STANCE\] PLAY "+clip+r" ([\d.]+)",log)[1])
    assert len(actual)>=100 and all(a<b for a,b in zip(actual,actual[1:])) and abs(play-spec["duration"])<1e-7
    assert re.search(r"\[STANCE\] END "+clip+r" samples=(\d+)",log)[1]==str(len(actual))
    out["native_play_samples"]=len(actual)
    out["rotation_adjustments"]={}
    before,new=previous.curves(spec["original_clip"]),model.curves(clip)
    for side in "LR":
        i=model.ids["Foot"+side]
        times = new[i]["rotation"][0].astype(float)
        shift=[]
        prior_angles, candidate_angles=[],[]
        for t in times:
            old_w,new_w=previous.world(before,t)[i],model.world(new,t)[i]
            prior_angles.append(degrees(atan2(old_w[2,1],old_w[1,1])))
            candidate_angles.append(degrees(atan2(new_w[2,1],new_w[1,1])))
            shift.append(candidate_angles[-1]-prior_angles[-1])
        max_old, max_new = (float(max(abs(np.diff(a)))) for a in (prior_angles, candidate_angles))
        assert max_new <= max_old+1.e-4
        out["rotation_adjustments"][side]={"max_abs_degrees":float(np.max(abs(np.array(shift)))),
                                          "peak_pitch_step_v40_v41_degrees":[max_old,max_new],
                                         "largest_step_in_added_rotation_degrees": float(np.max(abs(np.diff(shift))))}
    summary[case]=out
    print(case, json.dumps({k:v for k,v in out.items() if k!="remaining_partial_outsole"}))
(output/"NATIVE_SOLE_METRICS.json").write_text(json.dumps(summary,indent=2)+"\n",encoding="utf-8")




