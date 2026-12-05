"""Fit an open skirt profile to current thigh, waist, equipment, and animation geometry."""
from collections import Counter
import json
from pathlib import Path
import runpy
import sys
import numpy as np

repo, source, glb, engine_file, report=map(Path,sys.argv[1:])
fixture=runpy.run_path(str(engine_file))
shape=runpy.run_path(str(Path(__file__).with_name("build-skirt.py")))
scene=fixture["Scene"](repo,glb)
m=scene.model
doc=json.loads(source.read_bytes())
labels=tuple(f"{n} {side}" for n in shape["LABELS"] for side in "LR")
suspects=("pelvic cloth","linen waist wrap","waist wrap upper edge","front fabric knot","short sash tab",
          "tall sash tab","front sash pocket fold","rear sash pocket fold","front sash pocket facing",
          "rear sash pocket facing","quiver_body","linen_harness","v05 continuous crossbody hemp",
          "bow_grip","bow_stepped_body","bow_visual_string")+tuple(
              f"{n} {s}" for s in "LR" for n in ("upper trouser leg","outer trouser fold","cuffed trouser hem",
              "lower leg","bare forearm","dark wrist guard","guard lower rim"))
samples=81

def meshes(model):
    result={}
    for i,node in enumerate(model.nodes):
        if "mesh" not in node:
            continue
        name=node["name"]
        if name in ("palm","thumb"):
            root=i
            while model.nodes[root]["name"] not in ("HandL","HandR"):
                root=model.parents[root]
            name+=" "+model.nodes[root]["name"][-1]
        if name not in suspects+labels+("palm L","palm R","thumb L","thumb R"):
            continue
        tri=[]
        for p in model.doc["meshes"][node["mesh"]]["primitives"]:
            v=model.acc(p["attributes"]["POSITION"])
            ix=model.acc(p["indices"]).astype(int).reshape(-1,3)
            tri.append(v[ix])
        result[name]=(i,np.concatenate(tri))
    return result

old=meshes(m)
parts=tuple(old)
poses={}
for clip in (a["name"] for a in m.doc["animations"]):
    curve=m.curves(clip)
    relevant={name:i for name,(i,_) in old.items() if not name.startswith("bow_") or clip in ("Idle","Walk")}
    frames=[]
    for t in np.linspace(0,1,samples):
        w=m.world(curve,t)
        packed={name:w[i] for name,i in relevant.items()}
        stable={name:fixture["transform"](old[name][1],mt) for name,mt in packed.items() if name not in labels}
        frame={}
        for name,x in stable.items():
            frame[name]=(x,x.min(axis=(0,1)),x.max(axis=(0,1)))
        frames.append((packed,frame))
    poses[clip]=frames
self_check=runpy.run_path(str(source.parent.parent/"quiver-profile-v06/check-ribbon-seams.py"))["self_check"]
def to_array(element):
    return np.array([[element["vertices"][k] for k in f["vertices"]]
         for f in element["faces"].values()])/16

def skip(a,b):
    # Same-side cloth sections share an intentionally overlapping top seam.
    return (b in labels and a[-1]==b[-1]) or b in (
        "pelvic cloth","linen waist wrap","waist wrap upper edge","front fabric knot")

def sweep(candidate):
    source={n:old[n][1] for n in labels}
    if candidate is not None:
        current={e["name"]:e for e in candidate["elements"]}
        for label in labels:
            v=to_array(current[label])
            if self_check(v,scene.hit)["unintended_transverse_pairs"]:
                return None
            n=np.einsum("ij,ij->i",v[:,0],np.cross(v[:,1],v[:,2])).sum()/6
            if n<=0:
                raise ValueError((label,n))
            source[label]=v
    all_events={}
    for clip,frames in poses.items():
        c=Counter()
        for w,static in frames:
            moving={k:fixture["transform"](v,w[k]) for k,v in source.items()}
            targets={**static,**{k:(v,v.min(axis=(0,1)),v.max(axis=(0,1))) for k,v in moving.items()}}
            for name,v in moving.items():
                _,lo,hi=targets[name]
                for other,(t,ll,hh) in targets.items():
                    if name==other or (other in labels and other<name) or skip(name,other):
                        continue
                    if (lo>hh+1e-7).any() or (ll>hi+1e-7).any():
                        continue
                    if len(scene.hit(v,t)[0]):
                        c[f"{name}|{other}"]+=1
        all_events[clip]=dict(c)
    return all_events

options=[
 (.0,.0,0,.0,.28,.45),(.26,.06,.0,.00,.28,.5),(.44,.12,.03,.02,.27,.5),
 (.58,.10,.08,.03,.28,.6),(.50,.28,.04,.04,.28,.5),(.70,.23,.05,.05,.27,.5),
 (.66,.2,.14,.06,.27,.55),(.83,.31,.1,.10,.26,.50),(.6,.24,.12,.15,.24,.5),
 (.43,.18,.06,.23,.24,.55),(.52,.22,.10,.27,.25,.48),(.33,.2,.08,.33,.22,.5),
 (.40,.15,0,.43,.24,.52)
]
def score(data,opt):
    cost=0
    for name,events in data.items():
        for label,count in events.items():
            weight=2 if any(s in label for s in ("sash","waist","bow")) else 8
            cost+=count*weight
    f,b,x,t,h,w=opt
    return cost+3*f+2*b+1.2*x+14*t+.9*(.28-h)
baseline=sweep(None)
print("baseline",baseline,flush=True)
rows=[]
for opt in options:
    answer=sweep(shape["build"](doc,opt))
    if answer is None:
        print(opt,"self transverse",flush=True)
        continue
    value=score(answer,opt)
    rows.append({"parameter":opt,"score":round(value,3),"events":answer})
    print(opt,value,{k:sum(v.values()) for k,v in answer.items()},flush=True)
rows.sort(key=lambda x:x["score"])
report.write_text(json.dumps({"samples_per_clip":samples,"old":baseline,"selected":rows[0],"candidates":rows},
    indent=2)+"\n",encoding="utf-8")
print("selected",rows[0],flush=True)
