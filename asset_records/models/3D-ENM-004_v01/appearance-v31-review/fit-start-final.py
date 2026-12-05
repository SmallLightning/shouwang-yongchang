"""Fit the cloth to the actual first step while preserving both splice poses."""
import argparse
import json
from pathlib import Path
import runpy
from itertools import product

import numpy as np

NAME="Walk_Start_DRAFT"
TIMES=129


def grid(spread, center, direction, translations=False):
    if translations:
        pitch=spread
        yaw=(-12,-6,0,6,12)
        roll=(0,3,6,10,14)
        shift=((0,0,0),(.10,0,0),(.22,0,0),(0,.12,0),(0,0,-.14),(0,0,.14))
    else:
        pitch=spread
        yaw=(-5,0,5)
        roll=(-2,0,3,6)
        shift=((0,0,0),)
    rows=np.array([(x,y,z*direction,dx*direction,dy,dz)
                   for x,y,z,(dx,dy,dz) in product(pitch,yaw,roll,shift)])
    return rows+np.r_[center,0,0,0]


def fit(model, h, fields, support, helper, bone, duration):
    track=model.curves(NAME)
    t_values=np.linspace(0,duration,TIMES)
    direction=1 if bone.endswith("R") else -1
    thigh="Thigh"+bone[-1]
    proposed=[]
    costs=[]
    for i,t in enumerate(t_values):
        world=model.world(track,t)
        pose=fields["local_matrix"](model,world,bone)
        base=fields["euler"](pose[:3,:3])
        th=fields["euler"](fields["local_matrix"](model,world,thigh)[:3,:3])
        anchor=np.r_[base,0,0,0]
        boundary=i in (0,len(t_values)-1)
        center=(base[0]+.82*(th[0]-base[0]),base[1],base[2])
        subset=np.stack([anchor]) if boundary else np.r_[np.stack([anchor]),grid((-8,-4,0,4,8),center,direction)]
        test=lambda values: helper["candidate_gaps"](model,h,support,world,bone,values)
        gaps=test(subset)
        cutoff=.101 if boundary else .225
        if max(gaps)<cutoff and not boundary:
            fallback=grid((-18,-13,-8,-4,0,4,8,13,18),center,direction,translations=True)
            subset=np.r_[subset,fallback]
            gaps=np.r_[gaps,test(fallback)]
        feasible=np.flatnonzero(gaps>=cutoff)
        if not len(feasible):
            raise RuntimeError((bone,float(t),float(max(gaps)),center))
        deviation=subset-anchor
        regular=np.sum((deviation*np.array([.09,.07,.11,5.,5.,5.]))**2,axis=1)
        pick=feasible[np.argsort(regular[feasible])[:28]]
        proposed.append(subset[pick])
        costs.append(regular[pick])
    back=[]
    running=costs[0]
    for left,right,weights in zip(proposed,proposed[1:],costs[1:]):
        change=left[None,:,:]-right[:,None,:]
        drift=(change * np.array([.45,.45,.50,3,3,3]))**2
        ranking=drift.sum(axis=2)+running[None,:]
        prev=ranking.argmin(axis=1)
        back.append(prev)
        running=weights+ranking[np.arange(len(right)),prev]
    path=[int(running.argmin())]
    for lookup in reversed(back):
        path.append(int(lookup[path[-1]]))
    return np.stack([p[i] for p,i in zip(proposed,reversed(path))])


def main(a):
    old=a.asset/"appearance-v30-review"
    h=runpy.run_path(str(a.asset/"appearance-v14-review/fit-coat-motion.py"))
    fields=runpy.run_path(str(old/"author-stops.py"))
    helper=runpy.run_path(str(old/"fit-stop-cloth.py"))
    shapes=runpy.run_path(str(a.asset/"appearance-v18-review/verify-continuous-clearance.py"))
    contact=runpy.run_path(str(a.asset/"appearance-v27-review/probe-drape.py"))["signed_gaps"]
    model=h["Model"](a.glb)
    model.boxes=shapes["enclose_exported_cubes"](model)
    raw=json.loads(a.source.read_bytes())
    clip,=(c for c in raw["animations"] if c["name"]==NAME)
    for bone in ("SkirtL","SkirtR"):
        values=fit(model,h,fields,contact,helper,bone,clip["length"])
        node,=(n for n in clip["animators"].values() if n["name"]==bone)
        node["keyframes"]=[
            fields["key"](NAME,bone,mode,i,clip["length"]*i/(TIMES-1),vector)
            for i,(x,y,z,dx,dy,dz) in enumerate(values)
            for mode,vector in (("rotation",(x,y,z)),("position",(dx,dy,dz)))
        ]
        print(bone,"maximum translation BB",np.linalg.norm(values[:,3:],axis=1).max(),flush=True)
    with a.output.open("x",encoding="utf-8") as f:
        json.dump(raw,f,ensure_ascii=False,separators=(",",":"))


if __name__=="__main__":
    cli=argparse.ArgumentParser()
    for name in ("asset","glb","source","output"):
        cli.add_argument(name,type=Path)
    main(cli.parse_args())
