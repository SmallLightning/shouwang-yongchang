"""Verify the real exported stop clips, endpoints and named contact scopes."""

import argparse
from hashlib import sha256
import json
from pathlib import Path
import runpy

import numpy as np


FEET=("FootL","FootR")
LEGS=("ThighL","ThighR","ShinL","ShinR",*FEET)
CASES={"Walk_Stop_A_DRAFT":17/60,"Walk_Stop_B_DRAFT":47/60}
SCALE=16/33.585


def pose_differences(model,left,right):
    named=[(name,index) for name,index in model.ids.items() if index in model.doc["skins"][0]["joints"]]
    return {"largest_joint_position_delta_dora":max(float(np.linalg.norm(left[i][:3,3]-right[i][:3,3])*SCALE)
                                                  for _,i in named),
            "largest_world_rotation_element_delta":max(float(abs(left[i][:3,:3]-right[i][:3,:3]).max()) for _,i in named)}


def stop_metrics(model,clip,phase,h,c):
    prior=model.world(model.curves("Walk"),phase)
    rest=model.world(model.curves("Idle"),0)
    track=model.curves(clip)
    duration=max(float(t[-1]) for branch in track.values() for t,_ in branch.values())
    end0,end1=(model.world(track,t) for t in (0,duration))
    start,finish=pose_differences(model,prior,end0),pose_differences(model,rest,end1)
    g=model.doc["meshes"][0]["primitives"][0]["attributes"]
    verts=model.acc(g["POSITION"])
    joints=model.acc(g["JOINTS_0"])[:,0]
    bind=model.acc(model.doc["skins"][0]["inverseBindMatrices"]).reshape(-1,4,4).transpose(0,2,1)
    feet={}
    for name in FEET:
        i=model.ids[name]
        feet[i]=np.column_stack((verts[joints==i],np.ones(np.count_nonzero(joints==i))))@bind[i].T
    profiles=[]
    for t in np.linspace(0,duration,481):
        world=model.world(track,t)
        profiles.append([float(t),*[float((v@world[i].T)[:,1].min()*SCALE) for i,v in feet.items()]])
    floor=np.asarray(profiles)
    normalized={i:{f:(t/duration,p) for f,(t,p) in fields.items()} for i,fields in track.items()}
    get=model.curves
    model.curves=lambda _:normalized
    outcomes={}
    for label,left,right in (
        ("skirts_legs",("SkirtL","SkirtR"),LEGS),
        ("hands_legs",("HandL","HandR","ForearmL","ForearmR"),LEGS),
        ("sleeves_head",("UpperArmL","UpperArmR"),("Head","HairRoot")),
    ):
        h["SKIRTS"],h["LEGS"]=left,right
        checked=c["analyze"](model,h,clip,.1/16)
        outcomes[label]={
            "interval_count":checked["certified_intervals"],
            "certified_bound_bb":checked["certified_projection_gap_lower_bound_blockbench_units"],
            "missing_over_threshold":checked["target_gap_unproven_intervals"],
            "unresolved":checked["unresolved_intervals"],
            "intersections":checked["intersecting_midpoint_intervals"],
            "worst_sample_bb":checked["smallest_evaluated_projection_gap_blockbench_units"],
        }
    model.curves=get
    return {"duration":duration,"walk_phase":phase,"endpoint_match_walk":start,"endpoint_match_idle":finish,
            "foot_samples_count":len(floor),"sole_each_min_dora":floor[:,1:].min(axis=0).tolist(),
            "sole_each_max_dora":floor[:,1:].max(axis=0).tolist(),
            "highest_lower_sole_dora":float(np.min(floor[:,1:],axis=1).max()),
            "lower_sole_samples":profiles,"continuous_pair_checks":outcomes}


def verify(a):
    helper=a.asset/"appearance-v14-review"
    h=runpy.run_path(str(helper/"fit-coat-motion.py"))
    z=runpy.run_path(str(helper/"ground-walk.py"))
    c=runpy.run_path(str(a.asset/"appearance-v18-review/verify-continuous-clearance.py"))
    model=h["Model"](a.current)
    model.boxes=c["enclose_exported_cubes"](model)
    before,after=[z["glb"](f) for f in (a.previous,a.current)]
    ds=[z["exported_curves"](*item) for item in (before,after)]
    assert ds[0].keys() <= ds[1].keys()
    assert {clip for clip,_,_ in ds[1].keys()-ds[0].keys()}==CASES.keys()
    for k,(mode,timeline,values) in ds[0].items():
        ntime=ds[1][k]
        assert mode==ntime[0] and np.array_equal(timeline,ntime[1]) and np.array_equal(values,ntime[2]),k
    channels=[z["mesh_channels"](doc) for doc,_ in (before,after)]
    for name in channels[0]:
        assert np.array_equal(z["accessor"](*before,channels[0][name]),z["accessor"](*after,channels[1][name])),name
    assert list(z["image_blobs"](*before))==list(z["image_blobs"](*after))
    clips={label:stop_metrics(model,label,phase,h,c) for label,phase in CASES.items()}
    packet={"previous_glb_sha256":sha256(a.previous.read_bytes()).hexdigest(),
            "candidate_glb_sha256":sha256(a.current.read_bytes()).hexdigest(),
            "original_channels_identical":len(ds[0]),"new_channels":len(ds[1])-len(ds[0]),
            "mesh_and_bind_identical":True,"new_clips":clips}
    a.output.write_text(json.dumps(packet,indent=2)+"\n",encoding="utf-8")
    print(json.dumps({name:{key:value for key,value in entry.items() if key!="lower_sole_samples"}
                      for name,entry in clips.items()},indent=2))


if __name__=="__main__":
    p=argparse.ArgumentParser()
    for term in ("asset","previous","current","output"):
        p.add_argument(term,type=Path)
    verify(p.parse_args())
