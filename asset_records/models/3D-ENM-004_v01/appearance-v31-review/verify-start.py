"""Verify the start splice, continuous clearance, and contact paths of the real GLB."""
import argparse
from hashlib import sha256
import json
from pathlib import Path
import runpy

import numpy as np

NAMES = ("FootL","FootR")
LEGS = ("ThighL","ThighR","ShinL","ShinR",*NAMES)
SCALE = 16/33.585


def verify(a):
    old=a.asset/"appearance-v30-review"
    source=json.loads(a.source.read_bytes())
    baseline=json.loads((old/"model.bbmodel").read_bytes())
    reference=json.loads(a.recipe.read_bytes())
    start_name=reference["clip"]
    assert [k for k in source.keys() | baseline.keys() if source.get(k)!=baseline.get(k)]==["animations"]
    assert source["animations"][:-1]==baseline["animations"] and source["animations"][-1]["name"]==start_name
    helper=a.asset/"appearance-v14-review"
    h=runpy.run_path(str(helper/"fit-coat-motion.py"))
    z=runpy.run_path(str(helper/"ground-walk.py"))
    check=runpy.run_path(str(a.asset/"appearance-v18-review/verify-continuous-clearance.py"))
    prior,updated=[z["glb"](p) for p in (old/"character.glb",a.glb)]
    before,after=z["exported_curves"](*prior),z["exported_curves"](*updated)
    added=after.keys()-before.keys()
    assert before.keys() <= after.keys() and {key[0] for key in added}=={start_name}
    for key,(mode,inputs,outputs) in before.items():
        new_mode,new_inputs,new_outputs=after[key]
        assert mode==new_mode and np.array_equal(inputs,new_inputs) and np.array_equal(outputs,new_outputs),key
    first,second=z["mesh_channels"](prior[0]),z["mesh_channels"](updated[0])
    for label in first:
        assert np.array_equal(z["accessor"](*prior,first[label]),z["accessor"](*updated,second[label])),label
    assert list(z["image_blobs"](*prior))==list(z["image_blobs"](*updated))
    model=h["Model"](a.glb)
    track=model.curves(start_name)
    duration=max(float(x[-1]) for paths in track.values() for x,_ in paths.values())
    assert abs(reference["duration"]-duration)<1e-6
    pose_diff=runpy.run_path(str(old/"verify-stops.py"))["pose_differences"]
    j1=pose_diff(model,model.world(model.curves("Idle"),0),model.world(track,0))
    j2=pose_diff(model,model.world(track,duration),model.world(model.curves("Walk"),0))
    g=model.doc["meshes"][0]["primitives"][0]["attributes"]
    v=model.acc(g["POSITION"])
    joints=model.acc(g["JOINTS_0"])[:,0]
    bind=model.acc(model.doc["skins"][0]["inverseBindMatrices"]).reshape(-1,4,4).transpose(0,2,1)
    feet={}
    for name in NAMES:
        k=model.ids[name]
        feet[k]=np.column_stack((v[joints==k],np.ones(np.count_nonzero(joints==k))))@bind[k].T
    samples=[]
    for phase in np.linspace(0,1,481):
        pose=model.world(track,float(phase*duration))
        floor=[float((p@pose[k].T)[:,1].min()*SCALE) for k,p in feet.items()]
        longitudinal=[]
        for name in NAMES:
            j=model.ids[name]
            pt=np.r_[np.array(reference["fixed_contact_points_bb_local"][name[-1]])/16,1]
            z=(pose[j]@pt)[2]*SCALE-reference["root_travel_dora"]*phase**reference["root_exponent"]
            longitudinal.append(float(z))
        samples.append([float(phase),*floor,*longitudinal])
    sample=np.array(samples)
    assert sample.shape==(481,5)
    planted_l=sample[:,0]<=reference["left_release_clip_fraction"]
    planted_r=sample[:,0]>=reference["right_landing_clip_fraction"]
    left_slide=float(np.ptp(sample[planted_l,3]))
    right_slide=float(np.ptp(sample[planted_r,4]))
    model.boxes=check["enclose_exported_cubes"](model)
    normalized={j:{f:(t/duration,p) for f,(t,p) in paths.items()} for j,paths in track.items()}
    model.curves=lambda _:normalized
    clear={}
    for label,lhs,rhs in (
        ("skirts_legs",("SkirtL","SkirtR"),LEGS),
        ("hands_legs",("HandL","HandR","ForearmL","ForearmR"),LEGS),
        ("sleeves_head",("UpperArmL","UpperArmR"),("Head","HairRoot")),
    ):
        h["SKIRTS"],h["LEGS"]=lhs,rhs
        tested=check["analyze"](model,h,start_name,.1/16)
        clear[label]={k:tested[k] for k in ("certified_intervals","certified_projection_gap_lower_bound_blockbench_units",
                     "target_gap_unproven_intervals","unresolved_intervals","intersecting_midpoint_intervals",
                     "smallest_evaluated_projection_gap_blockbench_units","smallest_evaluated_gap_pair")}
    measured={"clip":start_name,"glb_sha256":sha256(a.glb.read_bytes()).hexdigest(),"original_exported_channels":len(before),
              "new_exported_channels":len(added),"duration_seconds":duration,
              "idle_to_start":j1,"start_to_walk":j2,"contact_samples":len(samples),
              "sole_min_each_dora":sample[:,1:3].min(axis=0).tolist(),
              "sole_lower_max_dora":float(sample[:,1:3].min(axis=1).max()),
              "left_contact_world_forward_drift_dora":left_slide,"right_contact_world_forward_drift_dora":right_slide,
              "pose_basis":"Immutable rig and source -Z forward. World-offset contact is a GLB reconstruction using the proposed root curve.",
              "continuous_clearance":clear,"samples_phase_Lsole_Rsole_LcontactZ_RcontactZ":samples}
    a.result.write_text(json.dumps(measured,indent=2)+"\n",encoding="utf-8")
    del measured["samples_phase_Lsole_Rsole_LcontactZ_RcontactZ"]
    print(json.dumps(measured,indent=2))


if __name__ == "__main__":
    cli=argparse.ArgumentParser()
    for name in ("asset","glb","source","recipe","result"):
        cli.add_argument(name,type=Path)
    verify(cli.parse_args())
