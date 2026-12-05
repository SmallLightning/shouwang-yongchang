"""Explore DeepBend drapery poses with the existing leg pose and solid-box margins."""

import argparse
from itertools import product
import json
from pathlib import Path
import runpy

import numpy as np


CLIP = "DeepBend"
CLOTH = ("SkirtL", "SkirtR")
POSES = (0.25, 0.375, 0.5)


def signed_gaps(box_set, leg_set):
    centers, axes, extent = box_set
    leg_centers, leg_axes, leg_extent = leg_set
    aa = axes[..., :, None, :, :]
    ba = leg_axes[None, None, :, :, :]
    diff = leg_centers[None, None, :, :] - centers[..., :, None, :]
    ah = extent[None, :, None, :]
    bh = leg_extent[None, None, :, :]
    raw = np.swapaxes(aa, -1, -2) @ ba
    absolute = abs(raw)
    delta = (np.swapaxes(aa, -1, -2) @ diff[..., None])[..., 0]
    gap = np.maximum(
        (abs(delta) - ah - (absolute @ bh[..., None])[..., 0]).max(axis=-1),
        (abs((np.swapaxes(raw,-1,-2) @ delta[...,None])[...,0]) - bh
          - (np.swapaxes(absolute,-1,-2) @ ah[...,None])[...,0]).max(axis=-1),
    )
    for i,j in product(range(3),repeat=2):
        u,v = (i+1)%3,(i+2)%3
        m,n = (j+1)%3,(j+2)%3
        first, second = raw[...,u,j], raw[...,v,j]
        projection = abs(delta[...,v]*first - delta[...,u]*second)
        radius = (ah[...,u]*abs(second) + ah[...,v]*abs(first)
                  + bh[...,m]*absolute[...,i,n] + bh[...,n]*absolute[...,i,m])
        norm = np.hypot(first,second)
        gap = np.maximum(gap,np.where(norm > 1e-7,(projection-radius)/np.maximum(norm,1e-7),-np.inf))
    return gap


class Drapery:
    def __init__(self, asset):
        helper = asset/"appearance-v14-review/fit-coat-motion.py"
        proof = asset/"appearance-v18-review/verify-continuous-clearance.py"
        self.h = runpy.run_path(str(helper))
        self.c = runpy.run_path(str(proof))
        self.model = self.h["Model"](asset/"appearance-v26-review/character.glb")
        self.model.boxes = self.c["enclose_exported_cubes"](self.model)
        self.curves = self.model.curves(CLIP)
        self.source = json.loads((asset/"appearance-v26-review/model.bbmodel").read_bytes())
        clip, = (a for a in self.source["animations"] if a["name"] == CLIP)
        self.keys = {}
        mapping = {}
        for name in CLOTH:
            track, = (animator for animator in clip["animators"].values() if animator["name"] == name)
            rotations = [(k["time"], [float(k["data_points"][0][axis]) for axis in "xyz"])
                         for k in track["keyframes"] if k["channel"] == "rotation"]
            self.keys[name] = np.asarray(rotations,dtype=object)
            mapping[name] = rotations
        self.order,self.sign = self.h["baseline_and_mapping"](self.model,(CLIP,),{CLIP:mapping})

    def at(self,name,time):
        baseline=np.asarray(self.keys[name][:,0],dtype=float).copy()
        val=np.stack(self.keys[name][:,1]).astype(float)
        return np.asarray([np.interp(time,baseline,col) for col in val.T])

    def metrics(self,name,time,angles,shifts):
        model=self.model
        node=model.ids[name]
        worlds=model.world(self.curves,time)
        parent=worlds[model.parents[node]]
        model_translation=(np.linalg.inv(parent) @ worlds[node])[:3,3]
        leg_parts=self.h["concatenated"](
            self.h["transform"](model.boxes[model.ids[leg]],worlds[model.ids[leg]]) for leg in self.h["LEGS"]
        )
        result=[]
        for index in range(0,len(angles),36):
            span=slice(index,index+36)
            local=np.broadcast_to(np.eye(4),(len(angles[span]),4,4)).copy()
            local[:,:3,:3]=self.h["rotations"](angles[span],self.order,self.sign)
            local[:,:3,3]=model_translation+shifts[span]/16
            world=parent@local
            gap=signed_gaps(self.h["transform"](model.boxes[node],world),leg_parts).min(axis=(1,2))*16
            tilted=np.rad2deg(np.arccos(np.clip(world[:,1,1],-1,1)))
            fore=np.abs(world[:,2,1])
            result.extend(zip(gap,tilted,fore))
        return np.asarray(result)

    def explore(self,name,time):
        center=self.at(name,time)
        mirror=-1 if name=="SkirtL" else 1
        changes=np.asarray(list(product((-24,-18,-12,-8,-4,0,4),
                                        (-18,-9,0,9,18),(-16,-8,0,8,16),
                                        (-.16,0,.2,.36),(0,.15),(-.32,-.16,0,.16,.32))),
                              dtype=float)
        changes[:,3]*=mirror
        metrics=self.metrics(name,time,center+changes[:,:3],changes[:,3:])
        old=self.metrics(name,time,center[None],np.zeros((1,3)))[0]
        accepted=np.flatnonzero(metrics[:,0] >= .125)
        cost=metrics[:,1]+8*metrics[:,2]+.011*np.sum(changes[:,:3]**2,axis=1)+12*np.linalg.norm(changes[:,3:],axis=1)
        order=accepted[np.argsort(cost[accepted])][:8]
        return {
            "baseline_angles":center.tolist(),"baseline_gap_tilt_and_fore":old.tolist(),"feasible":len(accepted),
            "candidates":[{"delta":changes[i].tolist(),"gap_tilt_and_fore":metrics[i].tolist()} for i in order],
        }


def main():
    parser=argparse.ArgumentParser()
    parser.add_argument("asset",type=Path)
    parser.add_argument("output",type=Path)
    args=parser.parse_args()
    tune=Drapery(args.asset)
    result={}
    for name in CLOTH:
        result[name]={}
        for time in POSES:
            row=tune.explore(name,time)
            result[name][time]=row
            print(name,time,row["baseline_gap_tilt_and_fore"],row["feasible"],row["candidates"][:1],flush=True)
    args.output.write_text(json.dumps(result,indent=2)+"\n",encoding="utf-8")


if __name__=="__main__":
    main()
