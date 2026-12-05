"""Check exact exported cancellation joins, skin parity, and continuous clearance."""
import argparse
from hashlib import sha256
import json
from pathlib import Path
import runpy

import numpy as np


def verify(asset, source, glb, recipe, result):
    old=asset/"locomotion-v33-review"
    src=json.loads(source.read_bytes())
    ref=json.loads((old/"model.bbmodel").read_bytes())
    assert all(src.get(f)==ref.get(f) for f in (src.keys()|ref.keys())-{"animations"})
    assert src["animations"][:len(ref["animations"])]==ref["animations"]
    recipe=json.loads(recipe.read_bytes())
    names={row["clip"] for row in recipe["routes"]}
    path=asset/"appearance-v14-review"
    h=runpy.run_path(str(path/"fit-coat-motion.py"))
    z=runpy.run_path(str(path/"ground-walk.py"))
    olddoc,newdoc=[z["glb"](f) for f in (old/"character.glb",glb)]
    before,after=map(lambda d:z["exported_curves"](*d),(olddoc,newdoc))
    assert before.keys()<=after.keys() and {x[0] for x in after.keys()-before.keys()}==names
    for k,(mode,t,v) in before.items():
        nxt=after[k]
        assert mode==nxt[0] and np.array_equal(t,nxt[1]) and np.array_equal(v,nxt[2]),k
    channels=[z["mesh_channels"](o[0]) for o in (olddoc,newdoc)]
    for f in channels[0]:
        assert np.array_equal(z["accessor"](*olddoc,channels[0][f]),z["accessor"](*newdoc,channels[1][f])),f
    assert list(z["image_blobs"](*olddoc))==list(z["image_blobs"](*newdoc))
    cert=runpy.run_path(str(asset/"appearance-v18-review/verify-continuous-clearance.py"))
    fx=runpy.run_path(str(asset/"appearance-v30-review/verify-stops.py"))
    load=runpy.run_path(str(asset/"locomotion-v32-review/build-profile.py"))
    m=h["Model"](glb); m.boxes=cert["enclose_exported_cubes"](m)
    sole=load["shoe_vertices"](m)
    world=m.curves
    retire={}
    for entry in recipe["routes"]:
        clip=entry["clip"]
        curves=world(clip)
        duration=max(float(t[-1]) for f in curves.values() for t,_ in f.values())
        starts=fx["pose_differences"](m,m.world(world(entry["source"]),entry["source_phase"]),m.world(curves,0))
        end=fx["pose_differences"](m,m.world(world("Walk"),0),m.world(curves,duration))
        ground=[]
        for t in np.linspace(0,duration,361):
            frame=m.world(curves,t)
            ground.append([float((verts@frame[m.ids[n]].T)[:,1].min()*16/33.585) for n,verts in sole.items()])
        ground=np.array(ground)
        gaps={}
        norms={i:{f:(t/duration,v) for f,(t,v) in q.items()} for i,q in curves.items()}
        m.curves=lambda _:norms
        for k,limbs in (("skirt",(("SkirtL","SkirtR"),("ThighL","ThighR","ShinL","ShinR","FootL","FootR"))),
                        ("hands",(("HandL","HandR","ForearmL","ForearmR"),("ThighL","ThighR","ShinL","ShinR","FootL","FootR"))),
                        ("sleeves",(("UpperArmL","UpperArmR"),("Head","HairRoot")))):
            h["SKIRTS"],h["LEGS"]=limbs
            check=cert["analyze"](m,h,clip,.1/16)
            gaps[k]={n:check[n] for n in (
               "certified_intervals","unresolved_intervals","target_gap_unproven_intervals",
               "target_gap_unproven_intervals_glb_units","intersecting_midpoint_intervals",
               "certified_projection_gap_lower_bound_blockbench_units","smallest_evaluated_projection_gap_blockbench_units")}
        m.curves=world
        retire[clip]={"incoming_pose":starts,"outgoing_pose":end,
                      "lowest_sole_dora":float(ground.min()),"max_lower_sole_dora":float(ground.min(axis=1).max()),"clearance":gaps}
    packet={"previous_glb_sha256":sha256((old/"character.glb").read_bytes()).hexdigest(),
            "glb_sha256":sha256(glb.read_bytes()).hexdigest(),"existing_channels":len(before),
            "new_channels":len(after)-len(before),"clips":retire}
    result.write_text(json.dumps(packet,indent=2)+"\n",encoding="utf-8")
    for name,item in retire.items():
        print(name,item["incoming_pose"],item["lowest_sole_dora"],item["max_lower_sole_dora"],
              {label:(v["target_gap_unproven_intervals"],v["intersecting_midpoint_intervals"],v["smallest_evaluated_projection_gap_blockbench_units"])
               for label,v in item["clearance"].items()})


if __name__=="__main__":
    p=argparse.ArgumentParser()
    for f in ("asset","source","glb","recipe","result"):
        p.add_argument(f,type=Path)
    verify(**vars(p.parse_args()))
