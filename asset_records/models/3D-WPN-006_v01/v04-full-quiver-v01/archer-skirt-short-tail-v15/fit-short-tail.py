"""Fit a short linen tail around the right skirt, keeping its existing knot attached."""
from collections import Counter
import hashlib
import json
import math
from pathlib import Path
import runpy
import sys

import numpy as np

repo, folder, report=map(Path,sys.argv[1:])
base=repo/"asset_records/models/3D-VMD-008_v01/runtime-attachment-v01"
h=runpy.run_path(str(repo/"asset_records/models/3D-ENM-004_v01/appearance-v14-review/fit-coat-motion.py"))
helper=runpy.run_path(str(base/"equipment-follow/build-equipment-follow.py"))
pack=helper["fixture"]
tests=runpy.run_path(str(base/"equipped-walk-v04/check-equipped-crossings.py"))
tests["positive_control"]()
cross=tests["overlaps"]
glb=folder/"3D-SOL-001_v14_FOLLOW_DORA.glb"
m=object.__new__(h["Model"])
m.doc,m.data=pack.read_glb(glb)
m.nodes=m.doc["nodes"]
m.parents={child:i for i,item in enumerate(m.nodes) for child in item.get("children",[])}
m.ids={item["name"]:i for i,item in enumerate(m.nodes)}
track=m.curves("DeepBend")
tail="short sash tab"
knot="front fabric knot"
root_name="short sash follow"
tail_i=m.ids[tail]
root_i=m.ids[root_name]
pelvis_i=m.parents[root_i]
root_translation=np.array(m.nodes[root_i]["translation"])
static=m.world({},0)
child=(np.linalg.inv(static[root_i])@static[tail_i])[:3,:3]

def triangles(i):
    pieces=[]
    for p in m.doc["meshes"][m.nodes[i]["mesh"]]["primitives"]:
        points=m.acc(p["attributes"]["POSITION"])*16
        faces=m.acc(p["indices"]).astype(int).reshape(-1,3)
        pieces.append(points[faces])
    return np.concatenate(pieces)

short=triangles(tail_i)@child.T
raw=triangles(tail_i)
tail_root=raw[raw[:,:,1]>.02].mean(axis=0)@child.T
labels={
    "front skirt panel R":34,"front skirt panel L":24,"outer skirt turn R":22,"outer skirt turn L":22,
    "upper trouser leg R":120,"upper trouser leg L":120,"outer trouser fold R":45,"outer trouser fold L":45,
    "tall sash tab":38,"front sash pocket fold":38,"front sash pocket facing":38,
    "waist jacket":35,"v05 continuous crossbody hemp":35,"linen waist wrap":0,
    "front fabric knot":0,"waist wrap upper edge":0,
}
source={m.ids[n]:triangles(m.ids[n]) for n in labels}
trials=np.linspace(0,.5,25)
samples=[]
v14=np.array([41.0272,.1182,-.2361])
for t in trials:
    frames=m.world(track,float(t))
    p=frames[pelvis_i]
    mats={i:np.linalg.solve(p,frames[i]) for i in source}
    row={}
    for name in labels:
        i=m.ids[name]
        mat=mats[i]
        table=source[i]@mat[:3,:3].T+(mat[:3,3]-root_translation)*16
        row[name]=(table,table.min(axis=(0,1)),table.max(axis=(0,1)))
    samples.append((2*t,row))

def rotate(x,y,z):
    quat=helper["rotation_yxz"](float(y),float(x),float(z))
    return h["quaternion_matrix"](np.asarray(quat))

def state(pose,i,endpoint_ramp):
    w,targets=samples[i]
    w0=1 if endpoint_ramp else min(w/.19,1)
    pivot=tail_root
    previous_rot=rotate(v14[0]*w,0,0)
    rotation=rotate(v14[0]*w+pose[0]*w,pose[1]*w,pose[2]*w)
    baseline_offset=np.array([0,v14[1]*w,v14[2]*w])
    current_top=pivot@previous_rot.T+baseline_offset+pose[3:]*w0
    return short@rotation.T+current_top-pivot@rotation.T

def value(pose,endpoint_ramp,details=False):
    counts=Counter()
    total=Counter()
    score=0.
    knot_miss=0
    for i,(w,targets) in enumerate(samples):
        mesh=state(pose,i,endpoint_ramp)
        lo,hi=mesh.min(axis=(0,1)),mesh.max(axis=(0,1))
        for label,(other,a,b) in targets.items():
            if (hi<a).any() or (lo>b).any():
                strict=0
            else:
                hits,_=cross(mesh,other)
                strict=len(hits)
            if strict:
                counts[label]+=1
                total[label]+=strict
                score+=labels[label]+min(strict,30)*.09*bool(labels[label])
            elif label==knot:
                knot_miss+=1
                score+=160
    score+=1.3*np.square(pose/np.array([12,12,12,.20,.16,.20])).sum()
    return (float(score),dict(counts),dict(total),knot_miss) if details else score

def optimize(endpoint_ramp):
    rng=np.random.default_rng(3715)
    lower=np.array([-24,-29,-29,-.58,-.30,-.54])
    upper=np.array([31,29,34,.63,.34,.54])
    moves=np.array([8,11,9,.16,.10,.16])
    best=np.zeros(6)
    bscore=value(best,endpoint_ramp)
    anchors=[best,np.array([10,0,3,-.15,.02,-.26]),np.array([-9,12,-10,-.19,.05,-.42]),
             np.array([5,-14,12,.22,-.01,-.26]),np.array([0,0,-6,.30,-.06,-.38])]
    pool=[(value(x,endpoint_ramp),x) for x in anchors]
    for count in range(390):
        parent=pool[rng.integers(min(len(pool),5))][1]
        proposal=parent.copy()
        indices=rng.choice(6,size=rng.choice((1,1,2,3,6)),replace=False)
        scale=max(.15,1-count/390)
        proposal[indices]+=rng.normal(size=len(indices))*moves[indices]*scale
        proposal=np.round(np.clip(proposal,lower,upper),5)
        loss=value(proposal,endpoint_ramp)
        if any(np.linalg.norm((proposal-p)/moves)<.095 for _,p in pool):
            if loss>=pool[0][0]:
                continue
        pool=sorted([*pool,(loss,proposal)],key=lambda x: x[0])[:8]
        if loss<bscore:
            best,bscore=proposal,loss
    detail=value(best,endpoint_ramp,True)
    print("endpoint",endpoint_ramp,"base",value(np.zeros(6),endpoint_ramp,True),"candidate",best.tolist(),detail,flush=True)
    return dict(parameters=best.tolist(),hit_phase_counts=detail[1],intersecting_triangle_pairs=detail[2],
                missing_knot_phases=detail[3],coarse_score=detail[0])

alternatives={"taper_into_clip":optimize(False),"apply_to_clip_endpoints":optimize(True)}
report.write_text(json.dumps({"baseline_runtime_sha256":hashlib.sha256(glb.read_bytes()).hexdigest(),
    "first_half_samples":len(samples),"tail_root_parent_BB":tail_root.tolist(),
    "v14_profile_deg_y_BB_z_BB":v14.tolist(),
    "pitch_yaw_roll_and_pivot_translation":alternatives},indent=2)+"\n",encoding="utf-8")

