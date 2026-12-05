"""Build a replay of the posed shoe vertices over the measured capsule path."""
from hashlib import sha256
import json
from pathlib import Path
import re
import runpy
import sys

import numpy as np

CASES=("FLAT","LOW_STEP","RAMP","RAMP_RESTART","TURN_90","SIDE_IDLE")
BOX=re.compile(r'addBox\("([a-zA-Z]+)",V\(([-.\d,]+)\),V\(([-.\d,]+)\)(?:,V\(([-.\d,]+)\))?\)')


def prepare(asset,out):
    actual=asset/"physics-v36-review"
    older=asset/"physics-v35-review"
    model_path=asset/"locomotion-v34-review/character.glb"
    source=actual/"slope-fixture-final-60hz.lua"
    samples=actual/"DORA_FINAL_60.txt"
    record=json.loads((actual/"DORA_FINAL_60_INPUTS.json").read_bytes())
    supplied={a["file"]:a["sha256"] for a in record}
    sha=lambda p:sha256(p.read_bytes()).hexdigest()
    assert sha(model_path)==supplied["character.glb"] and sha(source)==supplied[source.name]
    metric=json.loads((actual/"FRAME_RATE_METRICS.json").read_bytes())
    assert metric["60"]["log_sha256"]==sha(samples)
    tools=runpy.run_path(str(asset/"appearance-v14-review/fit-coat-motion.py"))
    mdl=tools["Model"](model_path)
    feet=runpy.run_path(str(asset/"locomotion-v32-review/build-profile.py"))["shoe_vertices"](mdl)
    feet={n:np.unique(np.round(s,9),axis=0) for n,s in feet.items()}
    read=runpy.run_path(str(older/"review-physics.py"))
    cases={}
    for row in read["SAMPLE"].findall(samples.read_text(encoding="utf-8")):
        name,num,t,dt,state,clip,phase,x,y,z,yaw,ground,normal,along,speed=row
        if name not in CASES:
            continue
        t, phase, x,y,z,yaw=map(float,(t,phase,x,y,z,yaw))
        if name=="SIDE_IDLE" and t<.55: continue
        if name!="SIDE_IDLE" and t<.19: continue
        cases.setdefault(name,[]).append((int(num),t,state,clip,phase,x,y,z,yaw,ground=="1"))
    assert set(cases)==set(CASES)
    clips={p[3] for v in cases.values() for p in v}
    curve={clip:mdl.curves(clip) for clip in clips}
    length={clip:max(float(t[-1]) for v in tr.values() for t,_ in v.values()) for clip,tr in curve.items()}
    size=16/33.585
    source_text=source.read_text(encoding="utf-8")
    scene={name:(p,half,rotation or "0,0,0") for name,p,half,rotation in BOX.findall(source_text)}
    diag=re.search(r'name="SIDE_IDLE",idleSlope=\{([-.\d]+),([-.\d]+)\}',source_text)
    match=re.search(r'addBox\("standingRamp",V\(([-.\d,]+)\),V\(([-.\d,]+)\)',source_text)
    assert diag and match
    scene["standingRamp"]=(match[1],match[2],f"{diag[1]},0,{diag[2]}")
    group={"FLAT":(),"TURN_90":(),"LOW_STEP":("step",),"RAMP":("ramp",),
           "RAMP_RESTART":("longRamp",),"SIDE_IDLE":("standingRamp",)}
    parts=[]
    for case in CASES:
        parts.append(f'{case}={{')
        for name in ("floor",*group[case]):
            p,h,a=scene[name]
            parts.append(f'{{name="{name}",position={{{p}}},half={{{h}}},angles={{{a}}}}},')
        parts.append("},")
    (out/"terrain-geometry.lua").write_text("return {\n"+"\n".join(parts)+"\n}\n",encoding="utf-8")

    ids={}
    next_id=0
    with (out/"FOOT_POINTS.csv").open("w",encoding="ascii",newline="\n") as csv:
        for name in CASES:
            for num,t,state,clip,phase,x,y,z,yaw,ground in cases[name]:
                duration=length[clip]
                sample_time=(phase%duration) if state in ("Idle","Walk") else min(phase,duration)
                poses=mdl.world(curve[clip],sample_time)
                a=np.deg2rad(180.+yaw)
                orient=np.array(((np.cos(a),0,np.sin(a)),(0,1,0),(-np.sin(a),0,np.cos(a))))
                seq={f:(size*(vert@poses[mdl.ids[f]].T)[:,:3])@orient.T+[x,y,z] for f,vert in feet.items()}
                for f,coords in seq.items():
                    for j,(xx,yy,zz) in enumerate(coords):
                        next_id+=1
                        csv.write(f"{next_id},{name},{num},{f},{j},{xx:.9f},{yy:.9f},{zz:.9f}\n")
                    ids[f"{name}:{num}:{f}"]={"t":t,"state":state,"clip":clip,"phase":phase,
                                           "carrier":[x,y,z],"grounded":ground,"yaw":yaw}
    recipe={"glb_sha256":sha(model_path),"source_fixture_sha256":sha(source),"sample_log_sha256":sha(samples),
            "vertex_count_by_foot":{f:len(x) for f,x in feet.items()},"points":next_id,
            "frames":sum(len(v) for v in cases.values()),"samples_by_foot":ids,
            "basis":"Dora pose time sampled from actual model; mesh exported with rigid shoe skin weights."}
    (out/"CONTACT_INPUTS.json").write_text(json.dumps(recipe,indent=2)+"\n",encoding="utf-8")
    print({k:recipe[k] for k in ("vertex_count_by_foot","points","frames")})

if __name__=="__main__":
    prepare(*map(Path,sys.argv[1:]))
