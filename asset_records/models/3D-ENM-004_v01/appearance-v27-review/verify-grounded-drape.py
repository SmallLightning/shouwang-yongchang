"""Verify the changed DeepBend against the unchanged rig, other clips and ground."""

import argparse
from hashlib import sha256
import json
from pathlib import Path
import runpy

import numpy as np


CLIP="DeepBend"
SCALE=16/33.585
STEPS=479
SKIRTS=("SkirtL","SkirtR")
LEGS=("ThighL","ShinL","FootL","ThighR","ShinR","FootR")


def actual_motion(path, h, p):
    model=h["Model"](path)
    model.boxes=p["enclose_exported_cubes"](model)
    controls=model.curves(CLIP)
    root=model.ids["Root"]
    feet=[model.ids[name] for name in ("FootL","FootR")]
    skirts=[model.ids[name] for name in SKIRTS]
    mesh=model.doc["meshes"][0]["primitives"][0]["attributes"]
    xyz=model.acc(mesh["POSITION"])
    primary=model.acc(mesh["JOINTS_0"])[:,0]
    skin=model.doc["skins"][0]
    bind=model.acc(skin["inverseBindMatrices"]).reshape(-1,4,4).transpose(0,2,1)
    foot_vertices={joint:np.column_stack((xyz[primary==joint],np.ones(np.count_nonzero(primary==joint))))@bind[joint].T
                   for joint in feet}
    rest=model.world({},0)
    rest_feet={i:foot_vertices[i]@rest[i].T for i in feet}
    tracks={}
    for t in sorted(set(np.linspace(0,1,STEPS+1))|{.5}):
        poses=p["hip_space_poses"](model,h,controls,t,root,feet+skirts)
        feet_at_pose={i:foot_vertices[i]@poses[i].T for i in feet}
        tracks[float(t)]={
            "sole_heights":[float(feet_at_pose[i][:,1].min()*SCALE) for i in feet],
            "max_foot_horizontal_displacement":[float(np.max(np.linalg.norm(
                (feet_at_pose[i]-rest_feet[i])[:,(0,2)],axis=1))*SCALE) for i in feet],
            "skirt_local_y_off_vertical_deg":[float(np.rad2deg(np.arccos(np.clip(poses[i][1,1],-1,1))))
                                              for i in skirts],
            "skirt_fore_aft_projection_per_unit":[float(abs(poses[i][2,1])) for i in skirts],
        }
    # A conservative continuous bound against the floor for each skirt cube.
    paths={i:p["ancestors"](model,i,root) for i in skirts}
    radii={i:p["maximum_radii"](model.boxes[i]) for i in skirts}
    points={a for path in paths.values() for a in path}
    knots=sorted({0.,1.}|{float(t) for a in points for times,_ in controls.get(a,{}).values() for t in times})
    minimum=np.inf
    for start,end in zip(knots,knots[1:]):
        mid=(start+end)/2
        poses=p["hip_space_poses"](model,h,controls,mid,root,skirts)
        for joint in skirts:
            center,axes,extent=h["transform"](model.boxes[joint],poses[joint])
            y=center[:,1]-np.sum(abs(axes[:,1])*extent,axis=1)
            speed=p["point_speed_bounds"](model,joint,paths,radii,controls,mid)
            lower=min(y-(end-start)*.5*speed)-p["EPSILON"]
            minimum=min(minimum,lower)
    zones={}
    for name,left,right in (
            ("sleeves_head",("UpperArmL","UpperArmR"),("Head","HairRoot")),
            ("hands_forearms_legs",("HandL","HandR","ForearmL","ForearmR"),LEGS),
            ("legs_left_vs_right",LEGS[:3],LEGS[3:]),
    ):
        h["SKIRTS"],h["LEGS"]=left,right
        result=p["analyze"](model,h,CLIP,.1/16)
        zones[name]={"bound_bb":result["certified_projection_gap_lower_bound_blockbench_units"],
                     "target_unproven":result["target_gap_unproven_intervals"],
                     "unresolved":result["unresolved_intervals"],
                     "intersections":result["intersecting_midpoint_intervals"]}
    feet=np.asarray([rec["sole_heights"] for rec in tracks.values()])
    horizontal=np.asarray([rec["max_foot_horizontal_displacement"] for rec in tracks.values()])
    return {"sha256":sha256(path.read_bytes()).hexdigest(),
            "sample_count":len(tracks),
            "left_right_min_sole":feet.min(axis=0).tolist(),
            "left_right_max_sole":feet.max(axis=0).tolist(),
            "max_foot_horizontal_displacement":horizontal.max(axis=0).tolist(),
            "peak_pose":tracks[.5],
            "certified_skirt_world_floor_minimum_dora":float(minimum*SCALE),
            "additional_continuous_scopes":zones}, tracks


def verify(args):
    helper=args.asset/"appearance-v14-review"
    z=runpy.run_path(str(helper/"ground-walk.py"))
    h=runpy.run_path(str(helper/"fit-coat-motion.py"))
    p=runpy.run_path(str(args.asset/"appearance-v18-review/verify-continuous-clearance.py"))
    d0,b0=z["glb"](args.previous)
    d1,b1=z["glb"](args.current)
    m0,m1=z["mesh_channels"](d0),z["mesh_channels"](d1)
    assert m0.keys()==m1.keys()
    assert d0["nodes"][:-1]==d1["nodes"][:-1]
    assert d0["skins"][0]["joints"]==d1["skins"][0]["joints"]
    for key in m0:
        assert np.array_equal(z["accessor"](d0,b0,m0[key]),z["accessor"](d1,b1,m1[key])),key
    assert list(z["image_blobs"](d0,b0))==list(z["image_blobs"](d1,b1))
    before,after=z["exported_curves"](d0,b0),z["exported_curves"](d1,b1)
    scopes=lambda keys:{(clip,d1["nodes"][node]["name"],attr) for clip,node,attr in keys}
    new=set(after)-set(before)
    assert not set(before)-set(after)
    assert scopes(new)=={(CLIP,"FootL","rotation"),(CLIP,"FootR","rotation"),(CLIP,"Hips","translation"),(CLIP,"UpperArmL","rotation"),(CLIP,"UpperArmR","rotation")},scopes(new)
    changed=[]
    for key,(mode,times,values) in before.items():
        other_mode,other_times,other_values=after[key]
        if mode==other_mode and np.array_equal(times,other_times) and np.array_equal(values,other_values):
            continue
        changed.append(key)
    assert scopes(changed)=={(CLIP,b,"rotation") for b in
                             ("ThighL","ShinL","ThighR","ShinR","SkirtL","SkirtR")}|{
                                 (CLIP,"SkirtL","translation"),(CLIP,"SkirtR","translation")},scopes(changed)
    sample0=z["sample"](args.previous,479,SCALE)
    sample1=z["sample"](args.current,479,SCALE)
    assert sample0["samples"]==sample1["samples"]
    old,old_times=actual_motion(args.previous,h,p)
    current,new_times=actual_motion(args.current,h,p)
    assert current["certified_skirt_world_floor_minimum_dora"]>0
    assert max(abs(np.asarray(current["left_right_min_sole"])))<.0002
    assert max(abs(np.asarray(current["left_right_max_sole"])))<.0002
    assert max(current["max_foot_horizontal_displacement"])<.0002
    report={"previous":old,"current":current,"new_channels":sorted(scopes(new)),
            "changed_channels":sorted(scopes(changed)),
            "identical_existing_channels":len(before)-len(changed),
            "identical_walk_samples":len(sample1["samples"]),
            "meshes_rig_bind_and_texture_equal":True,
            "all_sampled_pose_times":sorted(new_times)}
    args.output.write_text(json.dumps(report,indent=2)+"\n",encoding="utf-8")
    print(json.dumps({k:v for k,v in report.items() if k!="all_sampled_pose_times"},indent=2))


if __name__=="__main__":
    parser=argparse.ArgumentParser()
    for name in ("asset","previous","current","output"):
        parser.add_argument(name,type=Path)
    verify(parser.parse_args())
