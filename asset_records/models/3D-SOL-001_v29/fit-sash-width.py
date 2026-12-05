
"""Fit wider waist tabs against the same glTF units used for acceptance."""
from collections import Counter
import hashlib
import json
from pathlib import Path
import runpy
import sys

import numpy as np

repo, runtime, source, report=map(Path,sys.argv[1:5])
root=repo/"asset_records/models/3D-VMD-008_v01/runtime-attachment-v01"
api=runpy.run_path(str(root/"equipment-follow/build-equipment-follow.py"))["fixture"]
rig=runpy.run_path(str(repo/"asset_records/models/3D-ENM-004_v01/appearance-v14-review/fit-coat-motion.py"))
test=runpy.run_path(str(root/"equipped-walk-v04/check-equipped-crossings.py"))
hit=test["overlaps"]
test["positive_control"]()
m=object.__new__(rig["Model"])
m.doc,m.data=api.read_glb(runtime)
m.nodes=m.doc["nodes"]
m.ids={n["name"]:i for i,n in enumerate(m.nodes)}
m.parents={j:i for i,n in enumerate(m.nodes) for j in n.get("children",[])}
knot, short, long = "front fabric knot","short sash tab","tall sash tab"
chosen=(long,short)
nearby={knot,"linen waist wrap","waist wrap upper edge","waist jacket","front waist fold","pelvic cloth",
        "front sash pocket fold","front sash pocket facing","v05 continuous crossbody hemp",
        "bow_grip","bow_stepped_body","bow_visual_string"}
for side in "LR":
    nearby.update(f"{name} {side}" for name in ("upper trouser leg","outer trouser fold","lower leg",
        "front skirt panel","back skirt panel","outer skirt turn","bare forearm","dark wrist guard"))
peers={part:sorted(nearby|set(chosen)-{part}) for part in chosen}
candidates=nearby|set(chosen)
doc=json.loads(source.read_bytes())
meshes={}
keys={}
indices={}
for name in sorted(candidates):
    node=m.nodes[m.ids[name]]
    p,=m.doc["meshes"][node["mesh"]]["primitives"]
    tri=m.acc(p["indices"]).astype(int).reshape(-1,3)
    xyz=m.acc(p["attributes"]["POSITION"])[tri]
    delta=m.acc(p["targets"][0]["POSITION"])[tri] if p.get("targets") else np.zeros_like(xyz)
    meshes[name]=(xyz,delta)
    if name in chosen:
        src=next(e for e in doc["elements"] if e["name"]==name)
        keys[name]=tuple(src["vertices"])
        v=np.array(list(src["vertices"].values()))/16
        index=np.argmin(np.linalg.norm(xyz.reshape(-1,1,3)-v[None],axis=2),axis=-1)
        assert np.allclose(xyz.reshape(-1,3),v[index],rtol=0,atol=1e-7)
        indices[name]=index.reshape(tri.shape)

def collide(a, b):
    return not ((a[2]<b[1]).any() or (b[2]<a[1]).any()) and bool(len(hit(a[0],b[0])[0]))

def inspect(clip, i):
    t=i/480
    w=np.float64(2*min(t,1-t) if clip=="DeepBend" else 0)
    W=m.world(curves[clip],t)
    surfaces={}
    matrices={}
    for name,(p,d) in meshes.items():
        T=W[m.ids[name]]
        q=(p+d*w)@T[:3,:3].T+T[:3,3]
        surfaces[name]=(q,q.min((0,1)),q.max((0,1)))
        if name in chosen:
            matrices[name]=T[:3,:3]
    return clip,i,surfaces,matrices

curves={a["name"]:m.curves(a["name"]) for a in m.doc["animations"]}
low=(0,100,190,220,240,260,290,380,480)
high=(0,29,55,81,107,134,162,184,204,220,232,236,240,244,248,255,267,282,304,332,361,392,422,455,480)
cache=[inspect(clip,i) for clip in curves for i in (high if clip in {"BendKnee","DeepBend","Walk"} else low)]
baseline={(clip,i,n,peer):collide(surfaces[n],surfaces[peer])
          for clip,i,surfaces,_ in cache for n in chosen for peer in peers[n]}
target={long:.27,short:.24}
initial={part:np.zeros((len(keys[part]),3)) for part in chosen}
def field(part, pattern):
    length,z_mid,z_tip,x_tip=pattern
    rows=np.array([int(key.split("-")[1]) for key in keys[part]])
    y=np.zeros(len(rows))
    edge=np.array([2*int(key.split("-")[2])-1 for key in keys[part]])
    z=(z_mid*np.array([0,0,.37,1.0,0])[rows])+(z_tip*np.array([0,0,0,0,1.0])[rows])
    x=x_tip*np.array([0,0,.12,.50,1.0])[rows]+length*edge*np.array([0,0,.40,.77,1.0])[rows]
    return np.stack((x,y,z),axis=1)

def moved(part,w,row):
    _,_,body,mat=row
    shift=w[indices[part]]@mat[part].T/16
    q=body[part][0]+shift
    return q,q.min((0,1)),q.max((0,1))

def score(part, params, compare, detailed=False):
    distances=field(part,params)
    tally=Counter()
    count=0
    for row in cache:
        clip,i,surfaces,_=row
        new=moved(part,distances,row)
        for peer in peers[part]:
            body=moved(peer,compare[peer],row) if peer in chosen else surfaces[peer]
            cross=collide(new,body)
            if cross!=baseline[clip,i,part,peer]:
                if cross or peer==knot:
                    count+=1
                    if not detailed:return 5000
                    tally[clip,peer,"new" if cross else "joint lost"]+=1
    if detailed:
        return {"violation_counts":[[a,b,c,n] for (a,b,c),n in sorted(tally.items())],"total":count}
    props=np.asarray(params)
    return float(np.sum(np.square(props-np.array([target[part],0,0,0]))*np.array([920,42,34,64])))

rng=np.random.default_rng(2901)
rows=[]
fixed=dict(initial)
for part in chosen:
    h=target[part]
    seeds=[np.array([h*k,a,b,x]) for k,a,b,x in
           ((1.,0,0,0),(1.,-.18,-.35,0),(1.,-.35,-.64,0),(1.,-.44,-.85,0),(1.,-.60,-1.00,.12),
            (1.,-.22,-.68,-.12),(.9,-.33,-.65,.13),(.74,-.20,-.45,0),(.58,-.15,-.24,0),(0,0,0,0))]
    seeds=[np.clip(p,[0,-.38,-.53,-.15],[h+.035,.07,.06,.15]) for p in seeds]
    pool=sorted(((score(part,p,fixed),p) for p in seeds),key=lambda pair:pair[0])[:6]
    lo=np.array([0,-.38,-.53,-.15])
    hi=np.array([h+.035,.07,.06,.15])
    for i in range(91):
        pick=pool[rng.integers(min(4,len(pool)))][1]
        z=pick+rng.normal(size=len(pick))*(hi-lo)*max(.034,.2*(1-i/91))
        z=np.round(np.clip(z,lo,hi),6)
        if any(np.linalg.norm((z-p)/(hi-lo))<.035 for _,p in pool):continue
        pool=sorted([*pool,(score(part,z,fixed),z)],key=lambda pair:pair[0])[:6]
    loss,p=pool[0]
    assert loss<5000
    fixed[part]=field(part,p)
    rows.append({"part":part,"requested_trial_half_width_increase_BB":h,"chosen_parameters_BB":p.tolist(),
                 "provisional_penalty":loss,"unfitted_direct_trial":score(part,[h,0,0,0],fixed,True)})
    print(rows[-1],flush=True)
for part,row in zip(chosen,rows,strict=True):
    row["final_sampled_clearance_against_both_tabs"]=score(part,row["chosen_parameters_BB"],fixed,True)
    assert row["final_sampled_clearance_against_both_tabs"]["total"]==0
record={"reference_sha256":hashlib.sha256(runtime.read_bytes()).hexdigest(),
 "sampled_poses":len(cache),"fit":rows,"part_shift_BB":{name:[0,0,0] for name in (*chosen,knot)},
 "vertex_delta_BB":{part:{key:delta.tolist() for key,delta in zip(keys[part],fixed[part],strict=True) if any(delta)} for part in chosen}}
report.write_text(json.dumps(record,indent=2)+"\n",encoding="utf-8")
