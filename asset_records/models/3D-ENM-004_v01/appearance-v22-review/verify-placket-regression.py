from itertools import combinations
from hashlib import sha256
import json
from pathlib import Path
import runpy
import sys

import numpy as np


FOLDS={
    "Chest":("raised ash nape collar","left collar return","left rear collar corner","right collar return",
             "right rear collar corner","underlap gray at neck","underlap gray across chest",
             "overlap gray at neck","overlap gray across chest","right upper underfold",
             "left leading upper fold","leading chest placket"),
    "Spine":("placket returned into waist sash",),
}
ENDS=(("left leading upper fold","leading chest placket"),
      ("leading chest placket","placket returned into waist sash"),
      ("placket returned into waist sash","slanted front sash"))
OTHER=("Head","HairRoot","UpperArmL","UpperArmR","ForearmL","ForearmR","HandL","HandR")
ACTIVE=np.asarray(list(combinations(range(12),4)))
GUARD=1e-5


def inscribed_radius(a,b):
    axes=np.concatenate((a[1].T,-a[1].T,b[1].T,-b[1].T))
    bounds=np.r_[np.tile(a[2],2),np.tile(b[2],2)]
    origin=(a[0]+b[0])/2
    bounds[:6]+=axes[:6]@(a[0]-origin)
    bounds[6:]+=axes[6:]@(b[0]-origin)
    planes=np.column_stack((axes,np.ones(12)))
    selected=planes[ACTIVE]
    ok=np.abs(np.linalg.det(selected))>1e-10
    solutions=np.linalg.solve(selected[ok],bounds[ACTIVE[ok]][...,None])[...,0]
    # Avoid declaring a radius from a near-singular basis without reevaluating all faces.
    all_plane_gaps=bounds[:,None]-axes@solutions[:,:3].T
    return float(np.max(np.min(all_plane_gaps,axis=0)))


def one(boxes,index):
    return tuple(attr[index] for attr in boxes)


def certified_seams(model, tools, proof, clip, lookup):
    hips=model.ids["Hips"]
    track=model.curves(clip)
    refs={label:lookup[label] for names in ENDS for label in names}
    active={node for node,_ in refs.values()}
    paths={node:proof["ancestors"](model,node,hips) for node in active}
    radii={node:proof["maximum_radii"](model.boxes[node]) for node in active}
    knots=sorted({0.,1.}|{float(t) for path in paths.values() for k in path
                               for ts,_ in track.get(k,{}).values() for t in ts})
    assert knots[0]==0 and knots[-1]==1
    segments=[]
    for a,b in zip(knots,knots[1:]):
        speed={node:proof["point_speed_bounds"](model,node,paths,radii,track,(a+b)/2) for node in active}
        stack=[(a,b,0)]
        while stack:
            low,high,depth=stack.pop()
            poses=proof["hip_space_poses"](model,tools,track,(low+high)/2,hips,active)
            boxes={k:tools["transform"](model.boxes[k],poses[k]) for k in active}
            distances=[]
            for p,q in ENDS:
                i,j=refs[p]; k,m=refs[q]
                ball=inscribed_radius(one(boxes[i],j),one(boxes[k],m))
                err=max(speed[i][j],speed[k][m])*(high-low)/2+GUARD
                distances.append(ball-err)
            lower=min(distances)
            if lower>0:
                segments.append([low,high,*(float(d)*16 for d in distances)])
            elif depth<11:
                midpoint=(low+high)/2
                stack.extend([(midpoint,high,depth+1),(low,midpoint,depth+1)])
            else:
                raise RuntimeError((clip,low,high,distances))
    segments.sort()
    assert segments[0][0]==0 and segments[-1][1]==1
    assert all(left[1]==right[0] for left,right in zip(segments,segments[1:]))
    return segments


def main():
    earlier, current, source, helper, proof_path = map(Path,sys.argv[1:])
    tools=runpy.run_path(str(helper/"fit-coat-motion.py"))
    probe=runpy.run_path(str(helper/"ground-walk.py"))
    proof=runpy.run_path(str(proof_path))
    before,after=[probe["exported_curves"](*probe["glb"](path)) for path in (earlier,current)]
    assert before.keys()==after.keys()
    assert all(k[0]=="CrossArms" or (a[0]==after[k][0] and np.array_equal(a[1],after[k][1]) and np.array_equal(a[2],after[k][2])) for k,a in before.items())
    walk=[probe["sample"](p,479,16/34.65) for p in (earlier,current)]
    assert walk[0]["samples"]==walk[1]["samples"]
    model=tools["Model"](current)
    model.boxes=proof["enclose_exported_cubes"](model)
    scan=json.loads(source.read_bytes())
    parts={p["name"]:p for p in scan["elements"]}
    rest=model.world({},0.)
    lookup={}
    for joint,names in tuple(FOLDS.items())+(("Hips",("slanted front sash",)),):
        index=model.ids[joint]
        centers=tools["transform"](model.boxes[index],rest[index])[0]*16
        for label in names:
            p=parts[label]
            lo,hi,pivot=(np.asarray(p[k]) for k in ("from","to","origin"))
            angles=np.asarray(p.get("rotation",(0,0,0)))
            rotation=tools["rotations"](angles,"XYZ",np.ones(3))
            center=pivot+rotation@((lo+hi)/2-pivot)
            # Export preserves each cuboid center; the nearest match must be unique.
            distances=np.linalg.norm(centers-center,axis=1)
            nearest=int(distances.argmin())
            if distances[nearest] >= 2e-5:
                # The authored center and origin are equal for the new placket and collar.
                # For older sash geometry the exporter uses intrinsic XYZ (= Rz Ry Rx).
                rotation=tools["rotations"](angles,"ZYX",np.ones(3))
                center=pivot+rotation@((lo+hi)/2-pivot)
                distances=np.linalg.norm(centers-center,axis=1)
                nearest=int(distances.argmin())
            assert distances[nearest]<2e-5 and (index,nearest) not in lookup.values(), (label,float(distances[nearest]))
            lookup[label]=(index,nearest)

    attributes=model.doc["meshes"][0]["primitives"][0]["attributes"]
    points=model.acc(attributes["POSITION"])
    joints=model.acc(attributes["JOINTS_0"])[:,0]
    signs=np.asarray(list(proof["SIGNS"]))
    for label in {name for seam in ENDS for name in seam}:
        joint,index=lookup[label]
        center,axes,half=one(tools["transform"](model.boxes[joint],rest[joint]),index)
        corners=center+(half*signs)@axes.T
        physical=points[joints==joint].reshape(-1,24,3)[index]
        deviations=np.linalg.norm(corners[:,None,:]-physical[None,:,:],axis=-1).min(axis=1)
        assert max(deviations) < GUARD/2, (label,max(deviations))

    raw_curves=model.curves
    all_boxes=model.boxes.copy()
    result={}
    for clip in model.doc["animations"]:
        name=clip["name"]
        curves=raw_curves(name)
        duration=max(float(t[-1]) for traj in curves.values() for t,_ in traj.values())
        normalized={i:{f:(t/duration,x) for f,(t,x) in group.items()} for i,group in curves.items()}
        model.curves=lambda _:normalized
        model.boxes=all_boxes.copy()
        seams=certified_seams(model,tools,proof,name,lookup)
        positions={model.ids[j]:[lookup[label][1] for label in labels] for j,labels in FOLDS.items()}
        for node,subset in positions.items():
            model.boxes[node]=tuple(x[subset] for x in model.boxes[node])
        tools["SKIRTS"]=tuple(FOLDS)
        tools["LEGS"]=OTHER
        clear=proof["analyze"](model,tools,name,.1/16)
        achieved=not (clear["target_gap_unproven_intervals"] or clear["unresolved_intervals"]
                      or clear["intersecting_midpoint_intervals"])
        result[name]={"seconds":duration,"seams":seams,"external_clearance_0p1_proved":achieved,
                      "certified_join_radius_bb":np.asarray(seams)[:,2:].min(axis=0).tolist(),
                      "outer_clearance":clear}
    print(json.dumps({"glb_sha256":sha256(current.read_bytes()).hexdigest(),
        "identical_channels":len(before),"identical_walk_samples":len(walk[0]["samples"]),
        "overlap_part_pairs":ENDS,"unrelated_bone_groups":OTHER,"normalized_time":True,
        "clips":result},indent=2))


if __name__=="__main__":
    main()
