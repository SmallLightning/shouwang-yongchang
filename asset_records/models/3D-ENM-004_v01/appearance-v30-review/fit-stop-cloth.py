"""Fit each stopping-cloth track around the two-stage foot replant."""

import argparse
from itertools import product
import json
from pathlib import Path
import runpy

import numpy as np

JOINTS=("SkirtL","SkirtR")
PADDING=.165
FITS=31


def candidate_gaps(model,h,gap_fn,poses,bone,values):
    node=model.ids[bone]
    parent=poses[model.parents[node]]
    start=(np.linalg.inv(parent)@poses[node])[:3,3]
    legs=h["concatenated"](h["transform"](model.boxes[model.ids[j]],poses[model.ids[j]]) for j in h["LEGS"])
    out=[]
    for start_i in range(0,len(values),36):
        selection=values[start_i:start_i+36]
        relative=np.broadcast_to(np.eye(4),(len(selection),4,4)).copy()
        relative[:,:3,:3]=h["rotations"](selection[:,:3],"ZYX",(1,1,1))
        relative[:,:3,3]=start+selection[:,3:]/16
        geom=h["transform"](model.boxes[node],parent@relative)
        out.extend(gap_fn(geom,legs).min(axis=(1,2))*16)
    return np.asarray(out)


def optimize(model,h,baselib,gap_fn,clip,bone,phase):
    curves=model.curves(clip)
    middle=1 if bone=="SkirtR" else -1
    grid=np.asarray(list(product((-12,-8,-4,0,4,8,12,16),(-9,0,9),(0,4,8,12,16),
                                     (-.12,0,.12,.28),(0,.16),(-.20,0,.20))),dtype=float)
    grid[:,2]*=middle
    grid[:,3]*=middle
    proposed=[]
    costs=[]
    for i,q in enumerate(phase):
        world=model.world(curves,q)
        pose=baselib["local_matrix"](model,world,bone)
        base=baselib["euler"](pose[:3,:3])
        origin=np.r_[base,0.,0.,0.]
        offsets=np.zeros((1,6)) if i in (0,len(phase)-1) else grid
        values=origin+offsets
        gaps=candidate_gaps(model,h,gap_fn,world,bone,values)
        threshold=.10 if i in (0,len(phase)-1) else PADDING
        feasible=np.flatnonzero(gaps>=threshold)
        if len(feasible)==0: raise RuntimeError((clip,bone,float(q),float(gaps.max())))
        # Preserve the authored swing direction and prefer small offsets toward
        # the waist. The extra clearance reserves room for between-key slerp.
        distance=np.sum((offsets[:,:3]*np.array([.11,.09,.08]))**2,axis=1)
        drift=np.sum((offsets[:,3:]*np.array([5,5,5]))**2,axis=1)
        penalty=distance+drift
        best=feasible[np.argsort(penalty[feasible])[:30]]
        proposed.append(values[best])
        costs.append(penalty[best])
    back=[]
    running=costs[0]
    for a,b,c in zip(proposed,proposed[1:],costs[1:]):
        diff=a[None,:,:]-b[:,None,:]
        trans=.065*np.sum(diff[:,:,:3]**2,axis=2)+8*np.sum(diff[:,:,3:]**2,axis=2)
        candidates=trans+running[None,:]
        responsible=candidates.argmin(axis=1)
        back.append(responsible)
        running=c+candidates[np.arange(len(b)),responsible]
    choice=[int(running.argmin())]
    for links in reversed(back):
        choice.append(int(links[choice[-1]]))
    return np.stack([c[i] for c,i in zip(proposed,reversed(choice))])


def main():
    p=argparse.ArgumentParser()
    for n in ("asset","author","glb","source","output"):
        p.add_argument(n,type=Path)
    a=p.parse_args()
    h=runpy.run_path(str(a.asset/"appearance-v14-review/fit-coat-motion.py"))
    c=runpy.run_path(str(a.asset/"appearance-v18-review/verify-continuous-clearance.py"))
    q=runpy.run_path(str(a.asset/"appearance-v27-review/probe-drape.py"))["signed_gaps"]
    baselib=runpy.run_path(str(a.author))
    m=h["Model"](a.glb)
    m.boxes=c["enclose_exported_cubes"](m)
    src=json.loads(a.source.read_bytes())
    for name in baselib["STOPS"]:
        track=m.curves(name)
        length=max(float(times[-1]) for channels in track.values() for times,_ in channels.values())
        time=np.linspace(0,length,FITS)
        clip,=(x for x in src["animations"] if x["name"]==name)
        for bone in JOINTS:
            values=optimize(m,h,baselib,q,name,bone,time)
            obj,=(r for r in clip["animators"].values() if r["name"]==bone)
            obj["keyframes"]=[]
            for i,row in enumerate(values):
                tick=float(i)*baselib["DURATION"]/(FITS-1)
                for field,coords in (("rotation",row[:3]),("position",row[3:])):
                    obj["keyframes"].append(baselib["key"](name,bone,field,i,tick,coords))
            print(name,bone,"max fitted shift BB",np.max(np.linalg.norm(values[:,3:],axis=1)),flush=True)
    with a.output.open("x",encoding="utf-8") as f:
        json.dump(src,f,ensure_ascii=False,separators=(",",":"))


if __name__=="__main__":
    main()
