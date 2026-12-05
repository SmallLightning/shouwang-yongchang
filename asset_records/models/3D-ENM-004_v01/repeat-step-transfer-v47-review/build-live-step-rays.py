"""Use actual visible clip, phase and capsule samples for a second full-shoe measurement."""
from hashlib import sha256
import json
from pathlib import Path
import re
import runpy
import sys

import numpy as np

CASES = {
    "TWO_STEPS": (0., 0., .12, 1.71423),
    "TWO_STEPS_PHASE_MISS": (0., 0., .12, 1.79423),
    "REARM_AFTER_CANCEL": (0., 0., .12, 1.71423),
}
VISIBLE=re.compile(r"\[VISIBLE\] (\w+) (\d+) (\w+) ([-.\d]+) ([-.\d]+) ([01])")
SUPPORT=re.compile(r"\[SUPPORT\] (\w+) (\d+) ([01]) ([01]) ([-.\d]+) ([-.\d]+) ([-.\d]+) ([-.\d]+)")
EVENT=re.compile(r"\[TRANSFER\] (\w+) (\d+) (\w+) ([-.\d]+) ([-.\d]+) ([-.\d]+) ([-.\d]+)")


def main(asset,output):
    fit=runpy.run_path(str(asset/"appearance-v14-review/fit-coat-motion.py"))
    physics=runpy.run_path(str(asset/"physics-v35-review/review-physics.py"))
    get_feet=runpy.run_path(str(asset/"locomotion-v32-review/build-profile.py"))["shoe_vertices"]
    glb=asset/"step-foot-transfer-v45-review/character.glb"
    model=fit["Model"](glb)
    shoes={f:np.unique(np.round(v,9),axis=0) for f,v in get_feet(model).items()}
    log=(output/"DORA_LIVE_SUPPORT.txt").read_text(encoding="utf-8")
    assert "[error]" not in log and "[PHYS] DONE 17" in log
    samples={(r[0],int(r[1])):r for r in physics["SAMPLE"].findall(log)}
    visible={(r[0],int(r[1])):r for r in VISIBLE.findall(log)}
    vertical={(r[0],int(r[1])):float(r[4]) for r in SUPPORT.findall(log)}
    assert set(samples)==set(visible)==set(vertical)
    events={}
    for case,n,kind,t,p,d,h in EVENT.findall(log):
        events.setdefault(case,[]).append({"frame":int(n),"event":kind,"visible_elapsed":float(t),
                                             "source_elapsed":float(p),"distance":float(d),"height":float(h)})
    stats={}
    memo={}
    scale=16/33.585
    count=0
    def pose(clip,phase):
        if clip not in memo:
            curves=model.curves(clip)
            time=max(float(t[-1]) for x in curves.values() for t,_ in x.values())
            memo[clip]=curves,time
        curves,duration=memo[clip]
        p=phase%duration if clip in ("Idle","Walk") else min(duration,phase)
        return model.world(curves,p)
    with (output/"LIVE_STEP_POINTS.csv").open("w",encoding="ascii",newline="\n") as points:
        for case, layout in CASES.items():
            stats[case]={"events":events.get(case,[]),"rows":{}}
            for key,r in samples.items():
                c,f=key
                if c!=case or float(r[2])<.18:
                    continue
                view=visible[key]
                actual=pose(view[2],float(view[3]))
                original=pose(r[5],float(r[6]))
                baseline_lift,actual_lift=vertical[key],float(view[4])
                x,y,z,yaw=map(float,r[7:11])
                angle=np.deg2rad(180+yaw)
                co,si=np.cos(angle),np.sin(angle)
                rotation=np.asarray(((co,0,si),(0,1,0),(-si,0,co)))
                root=np.asarray([x,y,z])
                if view[5]=="0":
                    assert view[2]==r[5] and abs(actual_lift-baseline_lift)<1e-8
                for prefix,model_pose,lift in (("Old",original,baseline_lift),("",actual,actual_lift)):
                    origin=root+[0,lift,0]
                    for foot,local in shoes.items():
                        world=(scale*(local@model_pose[model.ids[foot]].T)[:,:3])@rotation.T+origin
                        for j,(wx,wy,wz) in enumerate(world):
                            count+=1
                            points.write(f"{count},{case},{f},{prefix}{foot},{j},{wx:.9f},{wy:.9f},{wz:.9f}\n")
                stats[case]["rows"][f]={"ground":r[11]=="1","step_visible":view[5]=="1","clip":view[2],
                                         "phase":float(view[3]),"source_phase":float(r[6]),"t":float(r[2])}
                for event in stats[case]["events"]:
                    if event["frame"]!=f or event["event"] not in ("BEGIN","COMPLETE","INTERRUPT","DEVIATION","MISSED_SYNC"):
                        continue
                    step_pose=pose("Low_Step_Transfer_Trace_DRAFT",event["visible_elapsed"])
                    pelvis_scale=scale*np.array([0,baseline_lift/scale,0])
                    delta=max(np.linalg.norm(scale*(step_pose[i][:3,3]-original[i][:3,3])-pelvis_scale)
                              for i in model.doc["skins"][0]["joints"])
                    event["max_joint_position_difference_dora"]=float(delta)
    terrain=[]
    for case,(x,z,h,upper_edge) in CASES.items():
        terrain.append(case+"={")
        terrain.append('{name="floor",position={0,-.10,0},half={7,.10,7},angles={0,0,0}},')
        terrain.append(f'{{name="step",position={{{x},{h/2},{z+1.9}}},half={{3,{h/2},1.15}},angles={{0,0,0}}}},')
        terrain.append(f'{{name="step2",position={{{x},.18,{z+upper_edge+1.15}}},half={{3,.06,1.15}},angles={{0,0,0}}}},')
        terrain.append("},")
    (output/"terrain-geometry.lua").write_text("return {\n"+"\n".join(terrain)+"\n}\n",encoding="utf-8")
    aggregate={"rays":count,"candidate_sha256":sha256(glb.read_bytes()).hexdigest(),
               "sample_count":sum(len(v["rows"]) for v in stats.values()),"cases":stats}
    (output/"LIVE_STEP_MEASUREMENTS.json").write_text(json.dumps(aggregate,indent=2)+"\n",encoding="utf-8")
    print("rays",count,"blocks",(count+11999)//12000)
    for name,info in stats.items():
        print(name,info["events"])


if __name__=="__main__":
    main(*map(Path,sys.argv[1:]))

