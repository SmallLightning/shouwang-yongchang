"""Splice phase-matched recoveries from the existing in-engine animation data."""
from copy import deepcopy
from hashlib import sha256
import json
from math import floor
from pathlib import Path
import runpy
import sys
from uuid import NAMESPACE_URL,uuid5

import numpy as np

LEAD=.16
REVERSE=.13
RAMP=.09
LEGS=("FootL","FootR")
UNITS=16/33.585
RATE=240
ROUTES=(
    ("Abort_Early", "Start_Abort_Early_DRAFT","Walk_Start_DRAFT",.18,.64),
    ("Abort_Mid", "Start_Abort_Mid_DRAFT","Walk_Start_DRAFT",.40,.64),
    ("Abort_Late", "Start_Abort_Late_DRAFT","Walk_Start_DRAFT",.64,.64),
    ("Stop_A", "Walk_Stop_A_DRAFT","Walk",17/60,1),
    ("Stop_B", "Walk_Stop_B_DRAFT","Walk",47/60,1),
)


def progress(u):
    return u*u*(3-2*u)


def source_time(t, origin, end):
    walked=t-REVERSE
    ramp=min(RAMP,2*(end-origin))
    if ramp<=1e-10:
        return end
    if walked<ramp:
        return origin+walked*walked/(2*ramp)
    return min(end,origin+walked-ramp/2)


def walk_table(root_distances,t):
    count=len(root_distances)-1
    x=min(1,t)*count
    k=floor(x)
    return float(root_distances[k]+(root_distances[min(k+1,count)]-root_distances[k])*(x-k))


def transformed(model, curves, t, shoe):
    return {n:vertices @ model.world(curves,t)[model.ids[n]].T*UNITS for n,vertices in shoe.items()}


def root_offsets(model, reverse, continuation, phase, end, total, shoes, motion):
    points=np.linspace(0,total,round(total*RATE)+1)
    offsets=[0.]
    for a,b in zip(points,points[1:]):
        distance=0.
        begin,end_reverse=min(a,REVERSE),min(b,REVERSE)
        if end_reverse>begin:
            p,q=(transformed(model,reverse,LEAD*(1-progress(t/REVERSE)),shoes) for t in (begin,end_reverse))
            middle={n:(p[n]+q[n])*.5 for n in shoes}
            pivot=min(middle,key=lambda name:middle[name][:,1].min())
            vertex=middle[pivot][:,1].argmin()
            distance+=max(0.,float(q[pivot][vertex,2]-p[pivot][vertex,2]))
        if b>REVERSE:
            first,last=(source_time(t,phase,end) for t in (max(a,REVERSE),b))
            distance+=motion(continuation,last)-motion(continuation,first)
        offsets.append(offsets[-1]+distance)
    return offsets


def main(asset, output):
    base=asset/"locomotion-v33-review"
    prepared=asset/"locomotion-v32-review"
    prior=base/"character.glb"
    h=runpy.run_path(str(asset/"appearance-v14-review/fit-coat-motion.py"))
    converter=runpy.run_path(str(asset/"appearance-v30-review/author-stops.py"))
    shoes_api=runpy.run_path(str(prepared/"build-profile.py"))
    source=json.loads((base/"model.bbmodel").read_bytes())
    walk=next(a for a in source["animations"] if a["name"]=="Walk")
    ids={v["name"]:i for i,v in walk["animators"].items()}
    m=h["Model"](prior)
    shoes=shoes_api["shoe_vertices"](m)
    tuning=json.loads((prepared/"ROOT_PROFILE.json").read_bytes())
    def distance(clip,t):
        if clip=="Walk":
            return walk_table(tuning["walk_forward_table"],t)
        return tuning["start_distance"]*(t/tuning["start_duration"])**tuning["start_exponent"]
    all_routes=[]
    for suffix,old,after,phase,end in ROUTES:
        name=f"Resume_{suffix}_DRAFT"
        reverse=m.curves(old)
        advance=m.curves(after)
        joins=m.world(reverse,0.),m.world(advance,phase)
        joints=[model_i for model_i in m.doc["skins"][0]["joints"]]
        assert max(np.max(abs(joins[0][i]-joins[1][i])) for i in joints)<1e-6, name
        duration=REVERSE+(end-phase)+min(RAMP,2*(end-phase))*.5
        terminal=m.world(m.curves("Walk"),0)
        after_end=m.world(advance,end)
        assert max(np.max(abs(terminal[i]-after_end[i])) for i in joints)<1e-6, name
        new=deepcopy(walk)
        new.update(name=name,length=duration,loop="once",uuid=str(uuid5(NAMESPACE_URL,"yongchang/enm004/v34/"+name)))
        for obj in new["animators"].values():
            obj.pop("keyframes",None)
        relevant={i:reverse.get(i,{}).keys() | advance.get(i,{}).keys() for i in reverse.keys() | advance.keys()}
        rest=m.world({},0)
        baseline={i:converter["local_matrix"](m,rest,m.nodes[i]["name"])[:3,3] for i in relevant}
        count=round(duration*240)
        for index,t in enumerate(np.linspace(0,duration,count+1)):
            if t<=REVERSE:
                pose=m.world(reverse,LEAD*(1-progress(float(t)/REVERSE)))
            else:
                pose=m.world(advance,source_time(float(t),phase,end))
            for i,fields in relevant.items():
                bone=m.nodes[i]["name"]
                local=converter["local_matrix"](m,pose,bone)
                authored=new["animators"][ids[bone]].setdefault("keyframes",[])
                for field in sorted(fields):
                    mode="position" if field=="translation" else "rotation"
                    vector=(local[:3,3]-baseline[i])*16 if mode=="position" else converter["euler"](local[:3,:3])
                    key=converter["key"](name,bone,mode,index,float(t),vector)
                    key["data_points"]=[{c:f"{float(v):.10f}" for c,v in zip("xyz",vector)}]
                    authored.append(key)
        source["animations"].append(new)
        all_routes.append({"clip":name,"source":old,"source_phase":LEAD,"resume_original":after,
                           "resume_original_phase":phase,"duration":duration,"backtrack_seconds":REVERSE,
                           "forward":root_offsets(m,reverse,after,phase,end,duration,shoes,distance)})
    palette={"baseline_sha256":sha256(prior.read_bytes()).hexdigest(),"routes":all_routes}
    (output/"RESUME_RECIPE.json").write_text(json.dumps(palette,indent=2)+"\n",encoding="utf8")
    with (output/"resume-candidate.bbmodel").open("x",encoding="utf8") as f:
        json.dump(source,f,ensure_ascii=False,separators=(",",":"))
    for row in all_routes:
        print(row["clip"],round(row["duration"],4),round(row["forward"][-1],5))


if __name__=="__main__":
    main(*map(Path,sys.argv[1:]))
