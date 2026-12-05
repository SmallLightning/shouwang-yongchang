"""Reconstruct the complete shoe meshes at v43's native pose times, with and without lift."""
from hashlib import sha256
import json
from pathlib import Path
import re
import runpy
import sys

import numpy as np

CASES=("FLAT","TURN_90","LOW_STEP","RAMP","RAMP_RESTART","SIDE_IDLE","SLOPE_JUMP")
VISUAL=re.compile(r"\[VISUAL\] (\w+) (\d+) (\w+) (\d+)")
SUPPORT=re.compile(r"\[SUPPORT\] (\w+) (\d+) ([01]) ([01]) ([-.\d]+) ([-.\d]+) ([-.\d]+) ([-.\d]+)")


def main(asset, output):
    base=asset/"locomotion-v34-review/character.glb"
    physical=asset/"physics-v36-review"
    v37=asset/"foot-surface-v37-review"
    original=runpy.run_path(str(asset/"physics-v35-review/review-physics.py"))
    fit=runpy.run_path(str(asset/"appearance-v14-review/fit-coat-motion.py"))
    foo=runpy.run_path(str(asset/"locomotion-v32-review/build-profile.py"))
    model=fit["Model"](base)
    scale=16/33.585
    by_foot={k:np.unique(np.round(v,9),axis=0) for k,v in foo["shoe_vertices"](model).items()}
    raw=(output/"DORA_LIVE_SUPPORT.txt").read_text(encoding="utf-8")
    old=(physical/"DORA_FINAL_60.txt").read_text(encoding="utf-8")
    assert "[error]" not in raw and "[PHYS] DONE 10" in raw
    replay={(r[0],int(r[1])):r for r in original["SAMPLE"].findall(raw)}
    prior={(r[0],int(r[1])):r for r in original["SAMPLE"].findall(old)}
    support={(case,int(frame)):(near=="1",predicted=="1",float(lift),float(target),float(gap),float(cost))
             for case,frame,near,predicted,lift,target,gap,cost in SUPPORT.findall(raw)}
    visual={(case,int(frame)):(mode,int(count)) for case,frame,mode,count in VISUAL.findall(raw)}
    assert set(replay)==set(support)==set(visual)
    times=json.loads((v37/"CONTACT_INPUTS.json").read_bytes())["samples_by_foot"]
    output_rows={}
    score={}
    for case in sorted({c for c,_ in replay}):
        current={i:replay[case,i] for c,i in replay if c==case}
        previous={i:prior[case,i] for c,i in prior if c==case}
        comparison=sorted(set(current)&set(previous))
        assert len(comparison)>=130
        fields=(4,5,11)
        state_equal=all(tuple(current[i][k] for k in fields)==tuple(previous[i][k] for k in fields) for i in comparison)
        delta=max(abs(float(current[i][k])-float(previous[i][k])) for i in comparison for k in (7,8,9))
        old_ramp=next((i for i,v in current.items() if v[11]=="1" and .70<float(v[12])<.995),None)
        first_near=next((i for i in current if support[case,i][0]),None)
        first_pred=next((i for i in current if support[case,i][1]),None)
        lift=[support[case,i][2] for i in current]
        costs=np.asarray([support[case,i][5] for i in current if current[i][11]=="1"])
        score[case]={"frames":len(current),"v36_frames":len(previous),"matching_frame_count":len(comparison),
                     "same_state_clip_grounded_on_common_frames":state_equal,"max_capsule_delta_common_frames":delta,
                     "first_capsule_slope_frame":old_ramp,"first_current_foot_slope_frame":first_near,
                     "first_predicted_foot_slope_frame":first_pred,"maximum_visual_lift":max(lift),
                     "mean_native_tick_seconds":float(np.mean(costs)),"p95_native_tick_seconds":float(np.quantile(costs,.95)),
                     "samples_lift_while_airborne":sum(abs(support[case,i][2])>1e-8 and v[11]=="0" for i,v in current.items())}
        route=[(visual[case,i], current[i][11]) for i in current]
        assert all(n==0 and mode=="AIR" for (mode,n),g in route if g=="0")
        score[case]["first_step_frame"]=next((i for i in current if visual[case,i][0]=="STEP"),None)
        score[case]["max_probe_rays_per_frame"]=max(n for (_,n),_ in route)
        score[case]["air_gates"]=[{"frame":i,"last_lift":lift[j-1],"lift":lift[j]}
            for j,i in enumerate(current) if j>0 and list(current.values())[j-1][11]=="1" and current[i][11]=="0"]
    sequence=0
    cache={}
    with (output/"LIVE_FOOT_POINTS.csv").open("w",encoding="ascii",newline="\n") as stream:
        for case in CASES:
            raw_frames=sorted(int(k.split(":")[1]) for k in times if k.startswith(case+":") and k.endswith(":FootR")
                              and (case,int(k.split(":")[1])) in replay)
            if case=="SLOPE_JUMP":
                raw_frames=sorted(i for c,i in replay if c==case)
            for i in raw_frames:
                row=replay[case,i]
                clip=row[5]
                if clip not in cache:
                    curves=model.curves(clip)
                    duration=max(float(t[-1]) for ts in curves.values() for t,v in ts.values())
                    cache[clip]=curves,duration
                curves,duration=cache[clip]
                phase=float(row[6])
                phase=phase%duration if row[4] in ("Walk","Idle") else min(phase,duration)
                coords=np.asarray(list(map(float,row[7:10])))
                heading=np.deg2rad(180+float(row[10]))
                s,c=np.sin(heading),np.cos(heading)
                rotate=np.asarray(((c,0,s),(0,1,0),(-s,0,c)))
                lift=support[case,i][2]
                pose=model.world(curves,phase)
                for foot,local in by_foot.items():
                    fixed=(scale*(local@pose[model.ids[foot]].T)[:,:3])@rotate.T+coords
                    for label,offset in (("Old"+foot,0.),(foot,lift)):
                        for j,(x,y,z) in enumerate(fixed):
                            sequence+=1
                            stream.write(f"{sequence},{case},{i},{label},{j},{x:.9f},{y+offset:.9f},{z:.9f}\n")
                output_rows[f"{case}:{i}"]={"t":float(row[2]),"clip":clip,"phase":phase,
                                          "ground":row[11]=="1","lift":lift,
                                          "near":support[case,i][0],"predicted":support[case,i][1],
                                          "runtime_probed_min":support[case,i][4], "mode":visual[case,i][0], "rays":visual[case,i][1]}
    result={"full_mesh_rays":sequence,"live_capsule":score,"samples":output_rows,
            "model_sha256":sha256(base.read_bytes()).hexdigest(),
            "runtime_log_sha256":sha256((output/"DORA_LIVE_SUPPORT.txt").read_bytes()).hexdigest()}
    (output/"LIVE_SUPPORT_SAMPLES.json").write_text(json.dumps(result,indent=2)+"\n",encoding="utf-8")
    print("rays",sequence)
    for case,value in score.items():
        print(case,value)


if __name__=="__main__":
    main(*map(Path,sys.argv[1:]))



