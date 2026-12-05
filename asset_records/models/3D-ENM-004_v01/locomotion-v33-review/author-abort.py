"""Build phase-specific cancellation clips from the exact v31 exported poses."""
import argparse
from copy import deepcopy
from hashlib import sha256
import json
from pathlib import Path
import runpy
from uuid import NAMESPACE_URL, uuid5

import numpy as np

CANCELS=(("Start_Abort_Early_DRAFT",.18,.32,"R"),
         ("Start_Abort_Mid_DRAFT",.40,.39,"R"),
         ("Start_Abort_Late_DRAFT",.64,.48,"L"))
ROTATIONS=("UpperArmL","UpperArmR","ForearmL","ForearmR","SkirtL","SkirtR","Chest","Head")
STEPS=64


def foot_shapes(m):
    attrs=m.doc["meshes"][0]["primitives"][0]["attributes"]
    points=m.acc(attrs["POSITION"])
    j=m.acc(attrs["JOINTS_0"])[:,0]
    inv=m.acc(m.doc["skins"][0]["inverseBindMatrices"]).reshape(-1,4,4).transpose(0,2,1)
    return {name:(np.c_[points[j==m.ids[name]],np.ones(np.count_nonzero(j==m.ids[name]))] @ inv[m.ids[name]].T)[:,:3]*16
            for name in ("FootL","FootR")}


def author(asset, out):
    base=asset/"appearance-v31-review"
    original=base/"character.glb"
    tools=runpy.run_path(str(asset/"appearance-v14-review/fit-coat-motion.py"))
    previous=runpy.run_path(str(asset/"appearance-v30-review/author-stops.py"))
    m=tools["Model"](original)
    source=json.loads((base/"model.bbmodel").read_bytes())
    idle=m.world(m.curves("Idle"),0)
    rest=m.world({},0)
    first=m.curves("Walk_Start_DRAFT")
    template,=(c for c in source["animations"] if c["name"]=="Walk")
    named={obj["name"]:uid for uid,obj in template["animators"].items()}
    feet=foot_shapes(m)
    smooth=previous["smooth"]
    local=previous["local_matrix"]
    euler=previous["euler"]
    def key(clip,name,mode,index,t,values):
        values=[float(v) for v in values]
        entry=previous["key"](clip,name,mode,index,t,values)
        entry["data_points"]=[{axis:f"{v:.10f}" for axis,v in zip("xyz",values)}]
        return entry
    recipe=[]
    for clip,phase,duration,early in CANCELS:
        start=m.world(first,phase)
        track=deepcopy(template)
        track.update(name=clip,length=duration,loop="once",uuid=str(uuid5(NAMESPACE_URL,f"yongchang/enm004/v33/{clip}")))
        for entry in track["animators"].values():
            entry.pop("keyframes",None)
        angles={n:tuple(euler(local(m,pose,n)[:3,:3]) for pose in (start,idle)) for n in ROTATIONS}
        skirt_shift={n:(local(m,start,n)[:3,3]-local(m,rest,n)[:3,3])*16 for n in ("SkirtL","SkirtR")}
        for i in range(STEPS+1):
            q=i/STEPS
            values=previous["fit_pose"](m,start,rest,feet,early,q)
            for n,(a,b) in angles.items():
                values[n]={"rotation":a+(b-a)*smooth(q)}
            for n,v in skirt_shift.items():
                values[n]["position"]=v*(1-smooth(q))
            for name,channels in values.items():
                frames=track["animators"][named[name]].setdefault("keyframes",[])
                frames.extend(key(clip,name,channel,i,q*duration,v) for channel,v in channels.items())
        source["animations"].append(track)
        recipe.append({"clip":clip,"start_phase":phase,"duration":duration,"first_replant_foot":early})
    (out/"CANCEL_RECIPE.json").write_text(json.dumps({"baseline_sha256":sha256(original.read_bytes()).hexdigest(),"clips":recipe},indent=2)+"\n",encoding="utf8")
    with (out/"cancel-decimal.bbmodel").open("x",encoding="utf-8") as sink:
        json.dump(source,sink,ensure_ascii=False,separators=(",",":"))


if __name__=="__main__":
    p=argparse.ArgumentParser()
    p.add_argument("asset",type=Path)
    p.add_argument("out",type=Path)
    args=p.parse_args()
    author(args.asset,args.out)
