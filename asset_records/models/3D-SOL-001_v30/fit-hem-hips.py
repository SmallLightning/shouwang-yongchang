
"""Fit a straighter lower hem and visible side notch in the runtime's coordinate units."""
from collections import Counter
import hashlib
import json
from pathlib import Path
import runpy
import sys

import numpy as np

repo,runtime,source,peak_source,report=map(Path,sys.argv[1:6])
lib=repo/"asset_records/models/3D-VMD-008_v01/runtime-attachment-v01"
fixture=runpy.run_path(str(lib/"equipment-follow/build-equipment-follow.py"))["fixture"]
rig=runpy.run_path(str(repo/"asset_records/models/3D-ENM-004_v01/appearance-v14-review/fit-coat-motion.py"))
check=runpy.run_path(str(lib/"equipped-walk-v04/check-equipped-crossings.py"))
hit=check["overlaps"]
check["positive_control"]()
m=object.__new__(rig["Model"])
m.doc,m.data=fixture.read_glb(runtime)
m.nodes=m.doc["nodes"]
m.ids={n["name"]:i for i,n in enumerate(m.nodes)}
m.parents={child:i for i,n in enumerate(m.nodes) for child in n.get("children",[])}
panels=tuple(f"{group} skirt panel {side}" for group in ("front","back") for side in ("L","R"))
peers={"front fabric knot","short sash tab","tall sash tab","linen waist wrap",
 "waist wrap upper edge","front waist fold","waist jacket","back waist rise","pelvic cloth",
 "front sash pocket fold","front sash pocket facing","rear sash pocket fold","rear sash pocket facing",
 "bow_grip","bow_stepped_body","bow_visual_string","v05 continuous crossbody hemp"}
peers.update(panels)
for side in ("L","R"):
    for mesh in ("outer skirt turn","upper trouser leg","outer trouser fold","lower leg","dark wrist guard","bare forearm"):
        peers.add(f"{mesh} {side}")
doc=dict((p["name"],p) for p in json.loads(source.read_bytes())["elements"] if p["name"] in panels)
peak_doc=dict((p["name"],p) for p in json.loads(peak_source.read_bytes())["elements"] if p["name"] in panels)
meshes={}
rest={}
for name in sorted(peers):
    prim,=m.doc["meshes"][m.nodes[m.ids[name]]["mesh"]]["primitives"]
    f=m.acc(prim["indices"]).astype(int).reshape(-1,3)
    v=m.acc(prim["attributes"]["POSITION"])[f]
    d=m.acc(prim["targets"][0]["POSITION"])[f] if prim.get("targets") else np.zeros_like(v)
    meshes[name]=(v,d)
    if name in panels:
        keys=tuple(doc[name]["vertices"])
        pos=np.array([doc[name]["vertices"][k] for k in keys])
        target=np.array([peak_doc[name]["vertices"][k] for k in keys])
        match=np.argmin(np.linalg.norm(v.reshape(-1,1,3)-pos[None]/16,axis=2),axis=1)
        assert np.allclose(v.reshape(-1,3),pos[match]/16,atol=1e-7,rtol=0)
        assert np.allclose((v+d).reshape(-1,3),target[match]/16,atol=1e-7,rtol=0)
        grid=np.array([[int(q) for q in k[1:].split("-")] for k in keys])
        rest[name]=keys,pos,grid,match.reshape(f.shape)
curves={clip["name"]:m.curves(clip["name"]) for clip in m.doc["animations"]}
low=(0,48,99,150,198,239,274,324,380,433,480)
high=(0,22,48,74,100,126,150,174,195,207,220,232,240,248,260,274,299,324,349,377,403,430,456,480)
def box(w):
    return w,w.min((0,1)),w.max((0,1))
def cross(a,b):
    return not ((a[2]<b[1]).any() or (b[2]<a[1]).any()) and bool(len(hit(a[0],b[0])[0]))

cache=[]
baseline={}
for clip,curve in curves.items():
    for i in (high if clip in {"Walk","BendKnee","DeepBend"} else low):
        t=i/480
        w=np.float64(2*min(t,1-t) if clip=="DeepBend" else 0)
        W=m.world(curve,t)
        parts={}
        for name,(v,d) in meshes.items():
            T=W[m.ids[name]]
            parts[name]=box((v+w*d)@T[:3,:3].T+T[:3,3])
        cache.append((clip,i,w,W,parts))
        for name in panels:
            for other in peers-{name}:
                baseline[clip,i,name,other]=cross(parts[name],parts[other])
panel_peers={name:sorted(peers-{name}) for name in panels}
idle=m.world(curves["Idle"],.25)
hem_y_axes={name:np.linalg.solve(idle[m.ids["Hips"]],idle[m.ids[name]])[1,:3] for name in panels}

def changes(name,params):
    width,lift,flat=map(float,params)
    keys,points,grid,_=rest[name]
    layer,row,col=grid.T
    inward=1 if name.endswith(" L") else -1
    flat_dy=np.zeros(7)
    axis=hem_y_axes[name]
    core=np.array([points[keys.index(f"p0-3-{c}")]@axis for c in range(4)])
    median=np.median(core)
    flat_dy[:4]=(median-core)/axis[1]
    x=inward*width*np.array([0,.12,.48,1.])[row]*np.array([0,0,0,.12,.55,1.,.82])[col]
    notch=np.array([0,0,0,.14,1.,.30,0])[col]
    y=lift*notch*np.array([0,0,.19,1.])[row]+flat*flat_dy[col]*(row==3)
    return np.stack((x,y,np.zeros(len(keys))),axis=1)

def place(name,edits,row):
    clip,i,w,W,parts=row
    M=W[m.ids[name]]
    scale=(1-w if name.startswith("front ") else 1.)
    spatial=edits[rest[name][3]]@M[:3,:3].T*scale/16
    return box(parts[name][0]+spatial)

goal={name:np.array([.24,.60 if name.startswith("front ") else .44,.9]) for name in panels}
zero={name:np.zeros((len(rest[name][0]),3)) for name in panels}
def score(name,params,context,detail=False):
    edits=changes(name,params)
    bad=Counter()
    seam=Counter()
    for row in cache:
        clip,i,w,W,parts=row
        a=place(name,edits,row)
        for other in panel_peers[name]:
            b=place(other,context[other],row) if other in context else parts[other]
            value=cross(a,b)
            if value and not baseline[clip,i,name,other]:
                if not detail:return 1.e4
                bad[clip,other]+=1
            if not value and baseline[clip,i,name,other] and (other=="linen waist wrap" or other.startswith("outer skirt turn") and other[-1]==name[-1]):
                seam[clip,other]+=1
    if detail:
        return {"added":[[a,b,v] for (a,b),v in sorted(bad.items())],
                "removed_waist_or_side_contacts":[[a,b,v] for (a,b),v in sorted(seam.items())]}
    return np.sum(np.square(params-goal[name])*np.array([210,190,17]))+.48*sum(seam.values())

rng=np.random.default_rng(307)
picked={}
fixed=zero.copy()
for name in panels:
    want=goal[name]
    tries=[np.asarray(x)*want for x in ((1,1,1),(.75,1,1),(.5,1,1),(0,1,1),
       (1,.75,1),(.5,.75,1),(.38,.47,1),(.25,.30,.65),(0,0,1),(0,0,0))]
    top=sorted(((score(name,p,fixed),p) for p in tries),key=lambda x:x[0])[:5]
    span=np.array([.32,.68,1.])
    for i in range(65):
        center=top[rng.integers(min(4,len(top)))][1]
        next=np.round(np.clip(center+rng.normal(size=3)*span*max(.04,.23*(1-i/65)),[0,0,0],span),6)
        if any(np.linalg.norm((next-p)/span)<.025 for _,p in top):continue
        top=sorted([*top,(score(name,next,fixed),next)],key=lambda x:x[0])[:6]
    loss,p=top[0]
    assert loss<1.e4
    fixed[name]=changes(name,p)
    picked[name]={"width_lift_flat_profile":p.tolist(),"fit_penalty":float(loss)}
    print(name,p.tolist(),score(name,p,fixed,True),flush=True)
for name in panels:
    picked[name]["validation"]=score(name,picked[name]["width_lift_flat_profile"],fixed,True)
    assert not picked[name]["validation"]["added"]
record={"reference_sha256":hashlib.sha256(runtime.read_bytes()).hexdigest(),"tested_poses":len(cache),
   "fit":picked,
   "neutral_delta_BB":{n:{k:d.tolist() for k,d in zip(rest[n][0],fixed[n],strict=True) if any(d)} for n in panels},
   "peak_delta_BB":{n:{k:d.tolist() for k,d in zip(rest[n][0],fixed[n],strict=True) if any(d)}
                    for n in panels if n.startswith("back ")}}
report.write_text(json.dumps(record,indent=2)+"\n",encoding="utf-8")
