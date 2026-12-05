"""Fit small, pose-keyed corrections to skirt and sash panels in the v12 rig."""
from collections import Counter
from pathlib import Path
import json
import runpy
import sys

import numpy as np

repo,v12,scene_script,out=map(Path,sys.argv[1:])
engine=runpy.run_path(str(scene_script))
fixture=engine["Scene"](repo,v12)
model=fixture.model
moves=("front skirt panel L","front skirt panel R","back skirt panel R",
       "short sash tab","tall sash tab")
motions=("BendKnee","DeepBend","Walk")
base_targets=("v05 continuous crossbody hemp","front sash pocket fold","rear sash pocket fold",
    "front sash pocket facing","rear sash pocket facing","front waist fold","waist jacket",
    "front fabric knot","linen waist wrap","waist wrap upper edge","pelvic cloth",
    "quiver_body","linen_harness")
base_targets+=tuple(f"{part} {s}" for s in "LR" for part in (
    "upper trouser leg","outer trouser fold","cuffed trouser hem","lower leg","dark wrist guard","bare forearm",
    "front skirt panel","back skirt panel","outer skirt turn"))+("short sash tab","tall sash tab")
anchors=("front fabric knot","linen waist wrap","waist wrap upper edge","pelvic cloth")
rng=np.random.default_rng(231)

def collect(i):
    node=model.nodes[i]
    groups=[]
    for p in model.doc["meshes"][node["mesh"]]["primitives"]:
        v=model.acc(p["attributes"]["POSITION"])
        f=model.acc(p["indices"]).astype(int).reshape(-1,3)
        groups.append(v[f])
    return np.concatenate(groups)

local={n:collect(model.ids[n]) for n in base_targets}
static_q={n:fixture.matrix(np.asarray(model.nodes[model.ids[n]].get("rotation",(0,0,0,1)))) for n in moves}
rows={}
samples=37
for clip in motions:
    track=model.curves(clip)
    raw=[]
    for t in np.linspace(0,1,samples):
        world=model.world(track,float(t))
        raw.append({n:world[model.ids[n]] for n in base_targets})
    rows[clip]=raw

def actual(label,frame,offset):
    bone=frame[label]
    own=static_q[label]
    angle,y,z=offset
    r=fixture.matrix(engine["quat"]([angle,0,0]))
    pivot=np.array([0,.44,-.53])@own.T/16 if "front skirt" in label else np.zeros(3)
    translation=np.asarray([0,y,z])/16+pivot-pivot@r.T
    return (local[label]@own.T@r.T+translation)@own@bone[:3,:3].T+bone[:3,3]

def weight(t,kind):
    if kind=="bend":
        return 1-abs(2*t-1)
    if kind=="front_register":
        return (1+np.cos(t*np.pi*2))*.5
    if kind=="rear_register":
        return (1-np.cos(t*np.pi*2))*.5
    return 1

active=(("BendKnee","front skirt panel R","bend"),("BendKnee","short sash tab","bend"),
        ("BendKnee","tall sash tab","bend"),
        ("DeepBend","front skirt panel L","bend"),("DeepBend","front skirt panel R","bend"),
        ("DeepBend","short sash tab","bend"),("DeepBend","tall sash tab","bend"),
        ("Walk","front skirt panel R","front_register"),("Walk","back skirt panel R","rear_register"),
        ("Walk","tall sash tab","front_register"))
by_clip={clip:{} for clip in motions}

def approach(label,target):
    if label==target:
        return 0
    if label.endswith("tab"):
        if target in ("front fabric knot","linen waist wrap","waist wrap upper edge","pelvic cloth"):
            return 0
        if "skirt" in target or target.endswith("tab"):
            return 4
    elif target in anchors or label[-1]==target[-1] and "skirt" in target:
        return 0
    elif target.endswith("tab"):
        return 2
    return 23 if "trouser" in target else 21

def candidate_for(clip,label,shape):
    tables=[]
    for i,frame in enumerate(rows[clip]):
        t=i/(samples-1)
        f=weight(t,shape)
        target={}
        for n in local:
            w=approach(label,n)
            if not w:
                continue
            anim=by_clip[clip].get(n)
            if anim is not None:
                raw=actual(n,frame,np.array(anim["peak"])*weight(t,anim["weight"]))
            else:
                raw=engine["transform"](local[n],frame[n])
            target[n]=(raw,raw.min(axis=(0,1)),raw.max(axis=(0,1)),w)
        tables.append((frame,f,target))
    def score(offset,details=False):
        errors=Counter()
        triangle_count=0
        weighted=0
        for frame,t,table in tables:
            change=np.asarray(offset)*t
            v=actual(label,frame,change)
            lo,hi=v.min(axis=(0,1)),v.max(axis=(0,1))
            for name,(b,ll,hh,w) in table.items():
                if (lo>hh+1e-7).any() or (ll>hi+1e-7).any():
                    continue
                results,_=fixture.hit(v,b)
                if len(results):
                    errors[name]+=1
                    triangle_count+=len(results)
                    weighted+=w
        a,y,z=offset
        loss=weighted+triangle_count*.014+np.square([a/14,y/.31,z/.3]).sum()*4.8
        return (float(loss),dict(errors)) if details else loss
    trials=[(0,0,0),(7.2435,-.083,.302)]
    trials.extend(tuple(np.array([-24.7983,-.4054,-1.35])*f) for f in (.32,.40,.48,.55,.61))
    for a in (-22,-15,-8,0,8,16,24):
        for z in (-.67,-.49,-.31,-.12):
            for y in (-.40,-.25,-.09,.05):
                trials.append((a,y,z))
    results=[]
    for opt in trials:
        loss,hits=score(opt,True)
        r={"peak":list(opt),"weight":shape,"pivot":[0,.44,-.53],"candidate":[loss,hits]}
        if hits.get("upper trouser leg R",0)<=19 and hits.get("outer trouser fold R",0)<=3:
            results.append(r)
    results.sort(key=lambda r:r["candidate"][0])
    print("leading",results[:5],flush=True)
    return results[0]

for clip,label,shape in active:
    if clip!="DeepBend" or label!="front skirt panel R":
        continue
    row=candidate_for(clip,label,shape)
    by_clip[clip][label]=row
    print(clip,label,row,flush=True)
out.write_text(json.dumps({"precheck_samples_per_clip":samples,"local_peak_rx_deg_y_bb_z_bb":by_clip},indent=2)+"\n",encoding="utf-8")
