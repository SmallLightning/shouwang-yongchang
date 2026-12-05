"""Search anchored cloth profiles against the decoded v16 DeepBend assembly."""
from collections import Counter
import hashlib
import json
from pathlib import Path
import runpy
import sys

import numpy as np

repo,version,source,output=map(Path,sys.argv[1:5])
side=sys.argv[5]
assert side in "LR"
geometry=repo/"asset_records/models/3D-VMD-008_v01/runtime-attachment-v01"
helper=runpy.run_path(str(geometry/"equipment-follow/build-equipment-follow.py"))
pack=helper["fixture"]
h=runpy.run_path(str(repo/"asset_records/models/3D-ENM-004_v01/appearance-v14-review/fit-coat-motion.py"))
check=runpy.run_path(str(geometry/"equipped-walk-v04/check-equipped-crossings.py"))
check["positive_control"]()
cross=check["overlaps"]
m=object.__new__(h["Model"])
m.doc,m.data=pack.read_glb(version)
m.nodes=m.doc["nodes"]
m.parents={j:i for i,n in enumerate(m.nodes) for j in n.get("children",[])}
m.ids={n["name"]:i for i,n in enumerate(m.nodes)}
track=m.curves("DeepBend")
doc=json.loads(source.read_bytes())
opposite="R" if side=="L" else "L"
label=f"front skirt panel {side}"
skirt=next(p for p in doc["elements"] if p["name"]==label)
nodes=list(skirt["vertices"])
mesh_points=np.array(list(skirt["vertices"].values()))
cost={
    f"upper trouser leg {side}":114, f"outer trouser fold {side}":78,
    f"upper trouser leg {opposite}":105, f"outer trouser fold {opposite}":71,
    "front sash pocket fold":32, "front sash pocket facing":31, "front waist fold":5,
    "waist jacket":4, "v05 continuous crossbody hemp":57,
    "short sash tab":43, "tall sash tab":35,
    f"front skirt panel {opposite}":58, f"back skirt panel {side}":44, f"outer skirt turn {side}":0,
    "linen waist wrap":0,
}
def mesh(n):
    prim,=m.doc["meshes"][m.nodes[m.ids[n]]["mesh"]]["primitives"]
    verts=m.acc(prim["attributes"]["POSITION"])*16
    faces=m.acc(prim["indices"]).astype(int).reshape(-1,3)
    moved=m.acc(prim["targets"][0]["POSITION"])*16 if prim.get("targets") else np.zeros_like(verts)
    return verts,faces,moved

xyz,faces,morph=mesh(label)
match=np.argmin(np.linalg.norm(xyz[:,None,:]-mesh_points,axis=2),axis=1)
assert np.allclose(xyz,mesh_points[match],atol=1e-5)
index=np.array([[int(x) for x in name[1:].split("-")] for name in nodes])
ring=index[:,1]
fraction=index[:,2]/6
hems=np.array([i for i,name in enumerate(nodes) if name.startswith("p0-3-")])
hem_match=np.array([np.flatnonzero(match==i)[0] for i in hems])
assert np.max(np.abs(morph[match*0+np.arange(len(match))][ring[match]==0]))==0
peers={k:mesh(k) for k in cost}
right_sign=1 if side=="R" else -1
upper=np.array([.46,.56,.63])
low=np.array([.80,.84,.90])
caps=np.array([[upper,upper],[upper*1.25,low*.92],[low,low]])
ideal=np.vstack((right_sign*np.linspace(.05,-.41,7),
                 -np.linspace(.23,.44,7),np.linspace(.02,-.11,7))).T
wsteps=np.r_[np.linspace(0,.20,5),np.linspace(.22,.5,19)]
peer_data=[]
for t in wsteps:
    w=m.world(track,float(t))
    mat=w[m.ids[label]]
    frame={}
    for n,(vv,f,d) in peers.items():
        rel=np.linalg.solve(mat,w[m.ids[n]])
        tv=(vv+d*2*t)@rel[:3,:3].T+rel[:3,3]*16
        tri=tv[f]
        frame[n]=(tri,tri.min(axis=(0,1)),tri.max(axis=(0,1)))
    peer_data.append(frame)

pose=m.world(track,.5)
actor=pose[m.ids["Hips"]]
to_actor=np.linalg.solve(actor,pose[m.ids[label]])[:3,:3]
base_peak=(xyz+morph)[faces]
normal=np.cross(base_peak[:,1]-base_peak[:,0],base_peak[:,2]-base_peak[:,0])
base_area=np.einsum("ij,ij->i",normal,normal)
base_phases={}

def delta(p):
    tables=np.vstack((np.zeros((1,2,3)),p.reshape(3,2,3)))
    blend=fraction[:,None]
    return tables[ring,0]*(1-blend)+tables[ring,1]*blend

def report(p,details=False,initial=False):
    move=delta(p)
    v=(morph+move[match])
    counts=Counter()
    new=Counter()
    hit_sets={n:set() for n in cost}
    sums=Counter()
    score=0.
    for i,(t,frame) in enumerate(zip(wsteps,peer_data,strict=True)):
        clothed=(xyz+v*2*t)[faces]
        n=np.cross(clothed[:,1]-clothed[:,0],clothed[:,2]-clothed[:,0])
        if np.any(np.einsum("ij,ij->i",n,normal)<.18*base_area):
            return 1e7
        lo,hi=clothed.min(axis=(0,1)),clothed.max(axis=(0,1))
        for label,(peer,a,b) in frame.items():
            if not details and not cost[label]:
                continue
            if (hi<a).any() or (lo>b).any():
                continue
            collisions,_=cross(clothed,peer)
            if not len(collisions):
                continue
            counts[label]+=1
            hit_sets[label].add(i)
            sums[label]+=len(collisions)
            if cost[label]:
                if not initial and i not in base_phases.get(label,set()):
                    score+=cost[label]+22
                    new[label]+=1
                score+=cost[label]+min(len(collisions),28)*.06
    hip_change=move[hems]@to_actor.T
    loss=np.mean(np.sum((hip_change-ideal)**2,axis=1))
    d=p.reshape(3,2,3)
    smooth=float(np.sum(np.diff(np.concatenate((np.zeros((1,2,3)),d)),axis=0,n=2)**2))
    score+=loss*112+np.square(p).sum()*2.5+smooth*4.1
    if details:
        return {"score":float(score),"crossings":dict(counts),"new_crossing_phases":dict(new),
                "triangle_pairs":dict(sums),"frame_indices":{k:sorted(v) for k,v in hit_sets.items()},
                "hem_change_in_pelvis_BB":hip_change.tolist()}
    return float(score)

base=report(np.zeros(18),details=True,initial=True)
assert isinstance(base,dict)
base_phases={k:set(v) for k,v in base["frame_indices"].items()}
rng=np.random.default_rng(1701+int(side=="R"))
limit=caps.ravel()
# Start with both geometric and drape cues so the previous fixture does not dominate the search.
local_ideal=ideal[[0,-1]]@to_actor
guide=np.array([local_ideal*.25,local_ideal*.65,local_ideal]).ravel()
mirror=np.array([[[.27,.17,.38],[.17,.12,.16]],[[.23,.10,.47],[.12,.08,.19]],[[.18,.06,.12],[.05,.07,.05]]]).ravel()
optima=[np.zeros(18),guide,guide*.5,guide*1.35,mirror if side=="L" else -mirror*.5]
best=sorted(((report(x),x) for x in optima),key=lambda j:j[0])
for attempt in range(680):
    parent=best[rng.integers(min(5,len(best)))][1]
    trial=parent.copy()
    if attempt%10==0:
        direction=guide if attempt%20==0 else -guide
        trial+=direction*rng.uniform(.08,.6)
    idx=rng.choice(18,rng.choice((1,2,2,3,3,5,9,18)),replace=False)
    trial[idx]+=rng.normal(size=len(idx))*limit[idx]*max(.067,.40*(1-attempt/680))
    trial=np.round(np.clip(trial,-limit,limit),5)
    score=report(trial)
    if any(np.linalg.norm(trial-x)<.030 for _,x in best) and score>=best[0][0]:
        continue
    best=sorted([*best,(score,trial)],key=lambda x:x[0])[:8]
    if attempt in (169,339,509,679):
        print(side,attempt,best[0][0],flush=True)
trial=best[0][1]
changes=delta(trial)
chosen=report(trial,True)
for i,n in enumerate(nodes):
    choices=morph[match==i]
    assert np.allclose(choices,choices[0],atol=1e-6)
    changes[i]+=choices[0]
out={"baseline_sha256":hashlib.sha256(version.read_bytes()).hexdigest(),"panel":label,
     "sample_t":wsteps.tolist(),"baseline":base,"candidate":chosen,
     "principal_hem_guide_in_pelvis_BB":ideal.tolist(),"local_target_delta_BB":dict(zip(nodes,changes.tolist(),strict=True))}
output.write_text(json.dumps(out,indent=2)+"\n",encoding="utf-8")
print("baseline",side,base["crossings"],"fit",chosen["crossings"],"hem",np.round(chosen["hem_change_in_pelvis_BB"],3).tolist(),flush=True)

