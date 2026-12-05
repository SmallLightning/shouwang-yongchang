"""Fit both ribbons in front of the coat, retaining the belt-knot join."""
from collections import Counter
import hashlib,json,runpy,sys
from itertools import product
from pathlib import Path
import numpy as np

repo,runtime,source,report=map(Path,sys.argv[1:])
r=repo/"asset_records/models/3D-VMD-008_v01/runtime-attachment-v01"
pack=runpy.run_path(str(r/"equipment-follow/build-equipment-follow.py"))["fixture"]
h=runpy.run_path(str(repo/"asset_records/models/3D-ENM-004_v01/appearance-v14-review/fit-coat-motion.py"))
tests=runpy.run_path(str(r/"equipped-walk-v04/check-equipped-crossings.py"))
hit=tests["overlaps"]
tests["positive_control"]()
m=object.__new__(h["Model"])
m.doc,m.data=pack.read_glb(runtime)
m.nodes=m.doc["nodes"]
m.parents={c:i for i,n in enumerate(m.nodes) for c in n.get("children",[])}
m.ids={n["name"]:i for i,n in enumerate(m.nodes)}
source_doc=json.loads(source.read_bytes())
ribbons=("short sash tab","tall sash tab")
knot="front fabric knot"
coat=("front skirt panel R","front skirt panel L","outer skirt turn R")
body=("upper trouser leg R","upper trouser leg L","outer trouser fold R","outer trouser fold L",
      "dark wrist guard R","dark wrist guard L","bare forearm R","bare forearm L")
other=("front sash pocket facing","front sash pocket fold","v05 continuous crossbody hemp",
       "bow_grip","bow_stepped_body","bow_visual_string")
lookup={}

def mesh(name):
    prim,=m.doc["meshes"][m.nodes[m.ids[name]]["mesh"]]["primitives"]
    p=m.acc(prim["attributes"]["POSITION"])*16
    f=m.acc(prim["indices"]).astype(int).reshape(-1,3)
    d=m.acc(prim["targets"][0]["POSITION"])*16 if prim.get("targets") else np.zeros_like(p)
    return p,d,f

pools={name:mesh(name) for name in (*ribbons,knot,*coat,*body,*other)}
for name in ribbons:
    points,_,faces=pools[name]
    part=next(e for e in source_doc["elements"] if e["name"]==name)
    keys=list(part["vertices"])
    file_xyz=np.array([part["vertices"][k] for k in keys])
    match=np.argmin(np.linalg.norm(points[:,None]-file_xyz,axis=2),axis=1)
    assert np.allclose(points,file_xyz[match],atol=1e-6)
    rows=np.array([int(k.split("-")[1]) for k in keys])
    lookup[name]=(keys,rows,match,points,faces)
cols={
    "Idle":set(range(0,481,24)),
    "RaiseHand":set(range(0,481,32)),
    "BendKnee":set(range(0,481,16))|{4,7,8,9,14,15,18,23,27,451,456,465,474,480},
    "TurnHead":set(range(0,481,32)),
    "Walk":set(range(0,481,16))|{9,14,21,46,95,107,137,194,227,346,390,454,480},
    "CrossArms":set(range(0,481,24)),
    "DeepBend":set(range(0,481,16))|{0,1,2,3,4,5,6,7,8,9,10,11,14,469,471,472,473,474,475,476,477,478,479,480},
}
history=[]
for clip,phases in cols.items():
    track=m.curves(clip)
    for i in sorted(phases|{480}):
        t=i/480
        history.append((clip,i,m.world(track,t),2*min(t,1-t) if clip=="DeepBend" else 0.))
chosen={}

def shaped(name,param):
    keys,rows,match,verts,faces=lookup[name]
    vals=np.interp(rows,[0,2,4],param[:3])
    dx=param[3]*rows/4
    d=np.column_stack((dx,np.zeros(len(keys)),-vals))
    return d

def fit(name):
    pick=next(n for n in ribbons if n!=name)
    ranks={**{k:8 if k=="front skirt panel R" else 12 for k in coat},
           **{k:116 for k in body},**{k:54 for k in other},pick:80,knot:0}
    grids=[]
    for clip,i,w,weight in history:
        own=w[m.ids[name]]
        frame={}
        for t,price in ranks.items():
            if clip not in ("Idle","Walk") and t.startswith("bow_"):
                continue
            p,d,f=pools[t]
            tr=np.linalg.solve(own,w[m.ids[t]])
            if t in chosen:
                p=p+shaped(t,chosen[t])[lookup[t][2]]
            triangles=((p+d*weight)@tr[:3,:3].T+tr[:3,3]*16)[f]
            frame[t]=(triangles,triangles.min(axis=(0,1)),triangles.max(axis=(0,1)),price)
        grids.append((clip,i,frame))
    keys,rows,match,verts,faces=lookup[name]
    baseline={}
    def score(param,detail=False,prime=False):
        tri=(verts+shaped(name,param)[match])[faces]
        a,b=tri.min(axis=(0,1)),tri.max(axis=(0,1))
        hit_counts=Counter()
        new_counts=Counter()
        by_phase=Counter()
        joined=Counter()
        loss=0.
        for j,(clip,i,frame) in enumerate(grids):
            for n,(p,pa,pb,r) in frame.items():
                crossed=False
                if (b>=pa).all() and (a<=pb).all():
                    pairs,_=hit(tri,p)
                    crossed=bool(len(pairs))
                if prime:
                    baseline[j,n]=crossed
                if n==knot:
                    if crossed:
                        joined[clip]+=1
                    elif not prime and baseline[j,n]:
                        loss+=410
                    continue
                if not crossed:
                    continue
                hit_counts[n]+=1
                if n in coat:
                    by_phase[clip]+=1
                loss+=r+min(len(pairs),24)*.07
                if not prime and not baseline[j,n]:
                    loss+=r+18
                    new_counts[n]+=1
        loss+=6*np.square(param).sum()+5*(param[0]-2*param[1]+param[2])**2
        if detail:
            return {"loss":float(loss),"intersections":dict(hit_counts),"added":dict(new_counts),
                    "coat_clips":dict(by_phase),"joined":dict(joined)}
        return float(loss)
    bound=np.array([.29,.70,.76,.29])
    base_score=score(np.zeros(4),True,True)
    candidates=[np.zeros(4)]
    for a,b,c in product((.045,.135,.21),(.22,.38,.54),(.26,.51,.65)):
        candidates.append(np.array([a,b,c,0.]))
    seed=222+int(name=="tall sash tab")
    rng=np.random.default_rng(seed)
    pool=sorted(((score(p),p) for p in candidates),key=lambda x:x[0])[:5]
    for i in range(270):
        proto=pool[rng.integers(min(len(pool),4))][1]
        p=proto.copy()
        k=rng.choice(4,rng.choice((1,1,1,2,3)),replace=False)
        p[k]+=rng.normal(size=len(k))*bound[k]*max(.05,.34*(1-i/270))
        p=np.round(np.clip(p,[0.,0.,0.,-.25],bound),5)
        value=score(p)
        if any(np.linalg.norm(p-o)<.03 for _,o in pool) and value>=pool[0][0]:
            continue
        pool=sorted([*pool,(value,p)],key=lambda x:x[0])[:7]
    param=pool[0][1]
    chosen[name]=param
    selected=score(param,True)
    print(name,"base",base_score,"selected",param.tolist(),selected,flush=True)
    return {"parameters":param.tolist(),"baseline":base_score,"fit":selected,
            "local_delta_BB":dict(zip(keys,shaped(name,param).tolist(),strict=True))}
result={name:fit(name) for name in ribbons}
report.write_text(json.dumps({"source_runtime_sha256":hashlib.sha256(runtime.read_bytes()).hexdigest(),"coarse_count":len(history),
    "parameters":result},indent=2)+"\n",encoding="utf-8")

