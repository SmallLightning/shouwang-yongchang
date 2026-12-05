
"""Measure the runtime clearance of lateral sash placement trials."""
from collections import Counter
import hashlib
import json
from pathlib import Path
import runpy
import sys

import numpy as np

repo, runtime, record=map(Path,sys.argv[1:4])
base=repo/"asset_records/models/3D-VMD-008_v01/runtime-attachment-v01"
fixture=runpy.run_path(str(base/"equipment-follow/build-equipment-follow.py"))["fixture"]
rig=runpy.run_path(str(repo/"asset_records/models/3D-ENM-004_v01/appearance-v14-review/fit-coat-motion.py"))
test=runpy.run_path(str(base/"equipped-walk-v04/check-equipped-crossings.py"))
hit=test["overlaps"]
test["positive_control"]()
m=object.__new__(rig["Model"])
m.doc,m.data=fixture.read_glb(runtime)
m.nodes=m.doc["nodes"]
m.ids={n["name"]:i for i,n in enumerate(m.nodes)}
m.parents={j:i for i,n in enumerate(m.nodes) for j in n.get("children",[])}
members=("front fabric knot","short sash tab","tall sash tab")
controls=("short sash follow","tall sash follow")
parent=m.parents[m.ids[members[0]]]
assert all(m.parents[m.ids[g]]==parent for g in controls)
nearby={"linen waist wrap","waist wrap upper edge","waist jacket","front waist fold","pelvic cloth",
 "front sash pocket fold","front sash pocket facing","v05 continuous crossbody hemp","bow_grip","bow_stepped_body","bow_visual_string"}
for side in ("L","R"):
    nearby.update(f"{mesh} {side}" for mesh in ("front skirt panel","back skirt panel","outer skirt turn",
      "upper trouser leg","outer trouser fold","lower leg","dark wrist guard","bare forearm"))
all_names=(*members,*sorted(nearby))
def triangles(name):
    node=m.nodes[m.ids[name]]
    mesh,=m.doc["meshes"][node["mesh"]]["primitives"]
    idx=m.acc(mesh["indices"]).astype(int).reshape(-1,3)
    points=m.acc(mesh["attributes"]["POSITION"])[idx]
    if mesh.get("targets"):
        target,=mesh["targets"]
        return points,m.acc(target["POSITION"])[idx]
    return points,np.zeros_like(points)
meshes={name:triangles(name) for name in all_names}

source=json.loads(Path(sys.argv[4]).read_bytes())
reference = {}
for part in members:
    element=next(e for e in source["elements"] if e["name"]==part)
    keys=tuple(element["vertices"])
    points=np.array([element["vertices"][key] for key in keys])
    v,d=meshes[part]
    j=np.argmin(np.linalg.norm(v.reshape(-1,1,3)-points[None]/16,axis=2),axis=1)
    assert np.max(np.abs(v.reshape(-1,3)-points[j]/16))<1e-7,part
    reference[part]=(keys,points,j.reshape(v.shape[:2]))
shifts={n:np.array([-2.46,.275,-.148])/16 for n in members}
knot,short,long=members
clip_peers=("front skirt panel L","front skirt panel R","linen waist wrap","waist wrap upper edge",
            "upper trouser leg L","outer trouser fold L","v05 continuous crossbody hemp","front sash pocket facing")
sample=(0,53,107,162,181,199,211,224,231,237,240,243,249,256,269,281,299,318,353,404,449,480)
full=[]
for anim in m.doc["animations"]:
    clip=anim["name"]
    indices=sample if clip in {"DeepBend","Walk"} else (0,160,240,320,480)
    cv=m.curves(clip)
    for i in indices:
        time=i/480
        ws=m.world(cv,time)
        weight=np.float64(2*min(time,1-time) if clip=="DeepBend" else 0)
        raw={}
        for n in (*members,*clip_peers):
            p,d=meshes[n]
            T=ws[m.ids[n]]
            raw[n]=(p+weight*d)@T[:3,:3].T+T[:3,3]
        full.append((clip,i,raw,{n:ws[m.ids[n]][:3,:3] for n in members},ws[parent][:3,:3]))
join_peers={knot:("linen waist wrap",short,long),short:(),long:()}
def intersects(a,b):
    if (a.min((0,1))>b.max((0,1))).any() or (b.min((0,1))>a.max((0,1))).any():
        return False
    return bool(len(hit(a,b)[0]))
pool={}
def knots(p):
    keys,source,idx=reference[knot]
    rows=np.array([0 if key.startswith("ring-0") else 1 if key.startswith("ring-1") else
                   2 if key.startswith("ring-2") else 0 if key=="cap-back" else 2 for key in keys])
    weights=np.interp(source[:,1],[-.60,-.40,-.12],[1,.85,0])
    # Keep its recessed top hooked into the wrap while trimming the underside.
    dy=np.array([p[0],p[1],p[2]])[rows]*weights
    dz=np.array([0,p[3],p[4]])[rows]*(.6+.4*weights)
    dy[np.array([key=="cap-back" for key in keys])]=p[0]*.55
    return np.stack((np.zeros(len(keys)),dy,dz),axis=1)
def tails(n,p):
    keys,_,_=reference[n]
    row=np.array([int(key.split("-")[1]) for key in keys])
    y=p[0]*np.array([0,.1,.3,.6,1])[row]
    z=p[1]*np.array([0,.25,.7,1,1])[row]
    x=p[2]*np.array([0,0,.1,.6,1])[row]
    return np.stack((x,y,z),axis=1)

base_checks={}
initial={name:np.zeros_like(reference[name][1]) for name in members}
def make(part,edits,r):
    _,_,cube_map=reference[part]
    _,_,data,mats,basis=r
    return data[part]+basis@shifts[part]+edits[cube_map]@mats[part].T/16

def evaluate(part,edits,fixed,stats=False):
    misses=Counter()
    cross=Counter()

    score=0.
    for r in full:
        clip,i,data,*_=r
        a=make(part,edits,r)
        for n in clip_peers:
            has=intersects(a,data[n])
            if n=="linen waist wrap" and part==knot:
                if not has: misses[n]+=1;score+=900
                continue
            if has: cross[n]+=1
            if has and not base_checks.get((part,n,clip,i),False):
                cost=30 if n.startswith("front skirt panel") else 155
                score+=cost

        for n in members:
            if n==part:continue
            b=make(n,fixed[n],r)
            has=intersects(a,b)
            root_joins=knot in (part,n)
            if root_joins and not has:
                misses[n]+=1
                score+=950

            if not root_joins and has and not base_checks.get((part,n,clip,i),False):
                cross[n]+=1
                score+=140
    return {"score":float(score),"missing":dict(misses),"contacts":dict(cross)} if stats else score

# Crossing outside the old-side skirt was absent in the initial shifted trial.
for r in full:
    clip,i,data,*_=r
    for part in members:
        for n in (*clip_peers,*members):
            if part!=n:
                base_checks[part,n,clip,i]=intersects(data[part],data[n])

rng=np.random.default_rng(281)
def optimize(n,delta,seeds,minimum,maximum,ideal,penalty,fixed,iterations):
    def quality(p):
        return evaluate(n,delta(p),fixed)+float(np.sum(np.square(p-ideal)*penalty))
    candidates=sorted(((quality(p),p) for p in seeds),key=lambda item:item[0])[:5]
    scale=maximum-minimum
    for i in range(iterations):
        p=candidates[rng.integers(min(3,len(candidates)))][1].copy()
        axes=rng.choice(len(p),rng.integers(1,len(p)+1),replace=False)
        p[axes]+=rng.normal(size=len(axes))*scale[axes]*max(.04,.16*(1-i/iterations))
        p=np.round(np.clip(p,minimum,maximum),6)
        if any(np.linalg.norm((p-other)/scale)<.022 for _,other in candidates):continue
        s=quality(p)
        candidates=sorted([*candidates,(s,p)],key=lambda item:item[0])[:6]
    return candidates[0][1]

k=np.zeros(5)
lo=np.array([0,0,0,-.48,-.37])
hi=np.array([.60,.48,.31,0,0])
starting=[k,np.array([.28,.14,.03,-.14,-.07]),np.array([.32,.21,.05,-.25,-.19]),np.array([.42,.34,.04,-.28,-.15]),np.array([.58,.40,.02,-.28,-.12])]
checked=initial.copy()
p=optimize(knot,knots,starting,lo,hi,np.zeros(5),np.array([26,33,59,44,67]),checked,125)
checked[knot]=knots(p)
print(knot,p.tolist(),evaluate(knot,checked[knot],checked,True),flush=True)
for name in (long,short):
    start=[np.zeros(3),np.array([0,-.28,0]),np.array([.035,-.30,-.04]),np.array([.02,-.43,.03])]
    p=optimize(name,lambda p:tails(name,p),start,np.array([-.07,-.5,-.13]),np.array([.12,0,.13]),
               np.zeros(3),np.array([45,55,30]),checked,54)
    checked[name]=tails(name,p)
    print(name,p.tolist(),evaluate(name,checked[name],checked,True),flush=True)
metrics={n:evaluate(n,checked[n],checked,True) for n in members}
record.write_text(json.dumps({"reference_sha256":hashlib.sha256(runtime.read_bytes()).hexdigest(),
 "coarse_samples":len(full),"part_shift_BB":{n:(shifts[n]*16).tolist() for n in members},
 "vertex_delta_BB":{n:{k:d.tolist() for k,d in zip(reference[n][0],checked[n],strict=True)
                      if np.linalg.norm(d)>1e-9} for n in members},"coarse":metrics},indent=2)+"\n",encoding="utf-8")
