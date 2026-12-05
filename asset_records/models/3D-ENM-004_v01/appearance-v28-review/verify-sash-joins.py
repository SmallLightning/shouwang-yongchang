"""Certify sash-piece joins across the actual GLB clips and locate any failed pairs."""

import argparse
from hashlib import sha256
import json
from pathlib import Path
import runpy

import numpy as np


def pair_list(source):
    tails=("inner short folded cloth end","outer long folded cloth end")
    if tails[0] not in source:
        tails=("inner long plain hanging strip","outer short overlapping strip")
    return (
        ("slanted front sash","sash side return L"),("slanted front sash","sash side return R"),
        ("slanted rear sash","sash side return L"),("slanted rear sash","sash side return R"),
        ("slanted front sash","fold tucked under left front sash"),
        ("fold tucked under left front sash","liner tucked into sash"),
        ("liner tucked into sash",tails[0]),("liner tucked into sash",tails[1]),
    )


def lookup_named(model, tools, solver, helpers, pieces, pairs):
    ids=model.ids
    rest=model.world({},0)
    points=model.acc(model.doc["meshes"][0]["primitives"][0]["attributes"]["POSITION"])
    joints=model.acc(model.doc["meshes"][0]["primitives"][0]["attributes"]["JOINTS_0"])[:,0]
    result={}
    tails={pairs[-1][1],pairs[-2][1]}
    for label in sorted({field for pair in pairs for field in pair}):
        node=ids["SkirtL"] if label in tails else ids["Hips"]
        pose=tools["transform"](model.boxes[node],rest[node])
        piece=pieces[label]
        lo,hi,pivot=(np.asarray(piece[field]) for field in ("from","to","origin"))
        angles=np.asarray(piece.get("rotation",(0,0,0)))
        positions=pose[0]*16
        for order in ("ZYX","XYZ"):
            center=pivot+tools["rotations"](angles,order,np.ones(3))@((lo+hi)/2-pivot)
            dist=np.linalg.norm(positions-center,axis=1)
            nearest=int(dist.argmin())
            if min(dist)<2e-5:
                break
        assert min(dist)<2e-5,(label,float(min(dist)))
        center,axes,extent=(axis[nearest] for axis in pose)
        corners=center+(solver["SIGNS"]*extent)@axes.T
        physical=points[joints==node].reshape(-1,24,3)[nearest]
        error=np.linalg.norm(corners[:,None,:]-physical[None,:,:],axis=-1).min(axis=1).max()
        assert error<helpers["GUARD"]/2,(label,error)
        result[label]=(node,nearest)
    return result


def scan(args):
    tools=runpy.run_path(str(args.asset/"appearance-v14-review/fit-coat-motion.py"))
    solver=runpy.run_path(str(args.asset/"appearance-v18-review/verify-continuous-clearance.py"))
    helpers=runpy.run_path(str(args.asset/"appearance-v26-review/seam-target.py"))
    model=tools["Model"](args.glb)
    model.boxes=solver["enclose_exported_cubes"](model)
    source={b["name"]:b for b in json.loads(args.source.read_bytes())["elements"]}
    pairs=pair_list(source)
    lookup=lookup_named(model,tools,solver,helpers,source,pairs)
    hips=model.ids["Hips"]
    base_curves=model.curves
    cert=helpers["certified_seams"]
    snapshots={}
    for clip in model.doc["animations"]:
        name=clip["name"]
        original=base_curves(name)
        duration=max(float(t[-1]) for values in original.values() for t,_ in values.values())
        normalized={i:{f:(ts/duration,vs) for f,(ts,vs) in fields.items()} for i,fields in original.items()}
        model.curves=lambda _:normalized
        details=[]
        for first,second in pairs:
            cert.__globals__["ENDS"]=((first,second),)
            a,u=lookup[first]
            b,v=lookup[second]
            entry={"pair":[first,second]}
            try:
                ranges=cert(model,tools,solver,name,lookup)
                entry.update(segments=len(ranges),minimum_radius_bb=min(s[2] for s in ranges))
            except RuntimeError as exc:
                sampled=[]
                for t in np.linspace(0,1,121):
                    world=solver["hip_space_poses"](model,tools,normalized,t,hips,{a,b})
                    geom=[helpers["one"](tools["transform"](model.boxes[node],world[node]),i)
                          for node,i in ((a,u),(b,v))]
                    sampled.append((helpers["inscribed_radius"](*geom)*16,float(t)))
                entry.update(unproved=str(exc),sampled_worst_bb_and_normalized_time=min(sampled))
            details.append(entry)
        snapshots[name]=details
        print(name,[(d["pair"],d.get("minimum_radius_bb",d.get("sampled_worst_bb_and_normalized_time"))) for d in details],flush=True)
    args.output.write_text(json.dumps({"sha256":sha256(args.glb.read_bytes()).hexdigest(),"clips":snapshots},
                                     indent=2)+"\n",encoding="utf-8")


if __name__ == "__main__":
    p=argparse.ArgumentParser()
    for name in ("asset","source","glb","output"):
        p.add_argument(name,type=Path)
    scan(p.parse_args())
