"""Exploratory fit of continuous panel surface rings, before choosing an editor rig."""
from collections import Counter
import json
from pathlib import Path
import runpy
import sys

import numpy as np

repo,folder,result=map(Path,sys.argv[1:])
base=repo/"asset_records/models/3D-VMD-008_v01/runtime-attachment-v01"
h=runpy.run_path(str(repo/"asset_records/models/3D-ENM-004_v01/appearance-v14-review/fit-coat-motion.py"))
pack=runpy.run_path(str(base/"equipment-follow/build-equipment-follow.py"))["fixture"]
tests=runpy.run_path(str(base/"equipped-walk-v04/check-equipped-crossings.py"))
tests["positive_control"]()
hit=tests["overlaps"]
m=object.__new__(h["Model"])
m.doc,m.data=pack.read_glb(folder/"3D-SOL-001_v15_TAIL_DORA.glb")
m.nodes=m.doc["nodes"]
m.parents={child:i for i,item in enumerate(m.nodes) for child in item.get("children",[])}
m.ids={node["name"]:i for i,node in enumerate(m.nodes)}
track=m.curves("DeepBend")
name="front skirt panel R"
other={
  "upper trouser leg R":110,
  "outer trouser fold R":45,
  "front sash pocket fold":36,
  "front sash pocket facing":36,
  "v05 continuous crossbody hemp":55,
  "short sash tab":44,
  "tall sash tab":20,
  "waist jacket":24,
  "front waist fold":19,
  "front skirt panel L":25,
  "outer skirt turn R":0,
  "back skirt panel R":0,
  "waist wrap upper edge":0,
}
def mesh(n):
    node=m.nodes[m.ids[n]]
    primitive,=m.doc["meshes"][node["mesh"]]["primitives"]
    return (m.acc(primitive["attributes"]["POSITION"])*16,
            m.acc(primitive["indices"]).astype(int).reshape(-1,3))

src=json.loads((folder/"3D-SOL-001_v15_TAIL_EDITABLE.bbmodel").read_bytes())
e=next(element for element in src["elements"] if element["name"]==name)
labels=list(e["vertices"])
src_points=np.array(list(e["vertices"].values()))
positions,triangles=mesh(name)
ids=np.argmin(np.linalg.norm(positions[:,None,:]-src_points,axis=2),axis=1)
assert np.allclose(src_points[ids],positions,atol=1e-5)
coords=np.array([[int(v) for v in labels[ix][1:].split("-")] for ix in ids])
row=coords[:,1]
col=coords[:,2]/6
points={k:mesh(k)[0][mesh(k)[1]] for k in other}
ts=np.r_[np.linspace(0,.20,5),np.linspace(.22,.5,19)]
tables=[]
for t in ts:
    w=m.world(track,float(t))
    own=w[m.ids[name]]
    row_map={}
    for n,raw in points.items():
        x=np.linalg.solve(own,w[m.ids[n]])
        world=raw @ x[:3,:3].T+x[:3,3]*16
        row_map[n]=(world,world.min(axis=(0,1)),world.max(axis=(0,1)))
    tables.append(row_map)
normal=np.cross(positions[triangles[:,1]]-positions[triangles[:,0]],
                 positions[triangles[:,2]]-positions[triangles[:,0]])

def matrix(p):
    ring=p.reshape(4,3)
    d=ring[row].copy()
    d[:,0]*=np.clip(2*col,.17,1)
    d[:,2]*=1-.62*col
    return d

def inspect(p,detail=False):
    ds=matrix(p)
    total=0.
    counts=Counter()
    triangle_counts=Counter()
    for t,table in zip(ts,tables,strict=True):
        coords=positions+ds*2*t
        tri=coords[triangles]
        n=np.cross(tri[:,1]-tri[:,0],tri[:,2]-tri[:,0])
        if np.any(np.einsum("ij,ij->i",n,normal)<0.14*np.einsum("ij,ij->i",normal,normal)):
            return 1e7
        mn,mx=tri.min(axis=(0,1)),tri.max(axis=(0,1))
        for key,(target,lo,hi) in table.items():
            if (mx<lo).any() or (mn>hi).any():
                continue
            crossings,_=hit(tri,target)
            if len(crossings):
                counts[key]+=1
                triangle_counts[key]+=len(crossings)
                total+=other[key]+min(len(crossings),24)*.05*bool(other[key])
    ring=p.reshape(4,3)
    total+=np.sum(ring**2)*13+np.sum(np.diff(ring,n=2,axis=0)**2)*8
    return (float(total),dict(counts),dict(triangle_counts)) if detail else total

def fit(lock):
    rng=np.random.default_rng(1824)
    limits=np.array([.25,.21,.31,.45,.37,.58,.62,.60,.81,.73,.78,.94])
    if lock:
        limits[:3]=0
    pool=[(inspect(np.zeros(12)),np.zeros(12))]
    for i in range(480):
        p=pool[rng.integers(min(4,len(pool)))][1].copy()
        indexes=rng.choice(np.flatnonzero(limits),rng.choice((1,1,2,3,5,8)),replace=False)
        p[indexes]+=rng.normal(size=len(indexes))*limits[indexes]*max(.11,.46*(1-i/480))
        p=np.round(np.clip(p,-limits,limits),5)
        score=inspect(p)
        if any(np.linalg.norm(p-prev)<.025 for _,prev in pool) and score>=pool[0][0]:
            continue
        pool=sorted([*pool,(score,p)],key=lambda row:row[0])[:7]
    best=pool[0][1]
    picked=inspect(best,True)
    print(lock, best.reshape(4,3).tolist(),picked,flush=True)
    return {"ring_displacements_at_peak_before_taper":best.reshape(4,3).tolist(),"coarse":picked}

baseline=inspect(np.zeros(12),True)
print("baseline",baseline,flush=True)
found={"locked_upper_ring":fit(True),"small_upper_ring_adjustment":fit(False)}
result.write_text(json.dumps({"purpose":"posed mesh prefit only","half_cycle_samples":len(ts),"baseline":baseline,
    "paths":found},indent=2)+"\n",encoding="utf-8")

