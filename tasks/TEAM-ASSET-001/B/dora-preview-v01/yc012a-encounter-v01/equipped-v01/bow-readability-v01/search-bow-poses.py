"""Filter candidate bow orientations by the existing grip and static mesh tests."""
import hashlib
from itertools import combinations, product
import json
from pathlib import Path
import runpy
import sys

import numpy as np

ROOT="asset_records/models/3D-VMD-008_v01/runtime-attachment-v01"
BASE="tasks/TEAM-ASSET-001/B/dora-preview-v01/yc012a-encounter-v01/equipped-v01"


def seek(origin, scene, out):
    inputs=json.loads((origin/BASE/"GEAR.json").read_bytes())["bow"]
    infrastructure=runpy.run_path(str(origin/"asset_records/models/3D-ENM-004_v01/appearance-v14-review/fit-coat-motion.py"))
    check=runpy.run_path(str(origin/ROOT/"equipped-walk-v04/check-equipped-crossings.py"))
    check["positive_control"]()
    equipment=runpy.run_path(str(origin/ROOT/"equipment-follow/build-equipment-follow.py"))
    actor_path=scene/"models/3D-SOL-001.glb"
    prop_path=scene/"models/bow.glb"
    for path,key in ((actor_path,"actor_sha256"),(prop_path,"isolated_sha256")):
        assert hashlib.sha256(path.read_bytes()).hexdigest()==inputs[key]
    model=infrastructure["Model"](actor_path)
    pos, labels=check["prop_geometry"](equipment["fixture"],infrastructure["accessor"],prop_path)
    skin=check["skinned_triangles"](model)
    body=check["pose_triangles"](skin,model.world({},0))
    body_points=body.reshape(-1,3)
    height=np.ptp(body_points[:,1])
    scale=.7/height
    foot=-body_points[:,1].min()*scale
    offsets=np.asarray([[(i-2)*.33,foot,(i%2)*.18] for i in range(1,4)])
    mirror=np.array([-1,1,-1])
    bodies=body[None]*mirror*scale+offsets[:,None,None,:]
    mount=equipment["sample_chain"](model.nodes,equipment["chain_for"](model.doc,"HandL"),{},0)
    wrist=(0,0,0,1)
    for _,rot in mount:
        wrist=equipment["product"](rot,wrist)
    pivot=np.asarray(equipment["point_world"](mount,inputs["offset"]))
    assert np.max(np.abs(pivot-np.array(inputs["mesh_pose"]["position"])))<1e-9
    string=pos[labels=="bow_visual_string"].reshape(-1,3)
    ends=np.array([[np.mean([string[:,0].min(),string[:,0].max()]), y, 0]
                   for y in (string[:,1].min(),string[:,1].max())])
    landmarks=np.vstack([ends,np.array([[-.018,-.51,0],[-.018,.51,0]])])
    forward=-np.ones(3)/np.sqrt(3)
    right=np.cross(forward,np.array([0,1,0]))
    right/=np.linalg.norm(right)
    up=np.cross(right,forward)
    view=np.column_stack([right,up,forward])
    zoom=18
    distance=zoom/(2*np.tan(np.radians(8)))
    eye=-distance*forward-np.array([0,.018,0])
    focal=720/(2*np.tan(np.radians(8)))
    base_angles=np.asarray(inputs["angle"])
    local_scale=inputs["scale"]
    old_q=equipment["product"](wrist,equipment["rotation_yxz"](*(base_angles+np.array([-15,0,0]))))
    all_rows=[]
    good={}
    options=list(product(range(-75,31,15),range(-45,46,15),range(-60,61,15)))
    assert (-15,0,0) in options

    def width(points):
        im=(points-eye)@view
        im=im[:,:2]*focal/im[:,2,None]
        chord=im[1]-im[0]
        vectors=im[2:]-im[0]
        points=np.abs(chord[0]*vectors[:,1]-chord[1]*vectors[:,0])/np.linalg.norm(chord)
        return points.tolist()

    for delta in options:
        angle=base_angles+np.asarray(delta)
        q=equipment["product"](wrist,equipment["rotation_yxz"](*angle))
        mat=infrastructure["quaternion_matrix"](q)
        geometry=pos@mat.T*local_scale+pivot
        parts=geometry[None]*mirror*scale+offsets[:,None,None,:]
        pairs,_=check["overlaps"](body,geometry)
        named=sorted({(str(skin[-1][i]),str(labels[j])) for i,j in pairs})
        grip=int(sum((str(skin[-1][i]),str(labels[j]))==("HandL","bow_grip") for i,j in pairs))
        own=[pair for pair in named if pair!=("HandL","bow_grip")]
        neighbor_crosses={}
        gear_crosses={}
        if grip and not own:
            for i,j in product(range(3),repeat=2):
                if i==j:
                    continue
                count=len(check["overlaps"](parts[i],bodies[j])[0])
                if count:
                    neighbor_crosses[f"{i+1}->{j+1}"]=count
            for i,j in combinations(range(3),2):
                count=len(check["overlaps"](parts[i],parts[j])[0])
                if count:
                    gear_crosses[f"{i+1}-{j+1}"]=count
        safe=bool(grip and not own and not neighbor_crosses and not gear_crosses)
        aperture=[width((landmarks@mat.T*local_scale+pivot)*mirror*scale+offset) for offset in offsets]
        spin=float(np.degrees(2*np.arccos(np.clip(abs(np.dot(q,old_q)),0,1))))
        score=float(np.min(aperture))
        row={"delta_yxz":delta,"angle_yxz":angle.tolist(),"grip_triangle_pairs":grip,
             "non_grip_self":own,"neighbor":neighbor_crosses,"bows":gear_crosses,
             "passing":safe,"angular_difference_from_previous_degrees":spin,"min_projected_chord_opening_px":score,"projected_opening_samples_px":aperture}
        all_rows.append(row)
        if safe:
            good[delta]=(row,mat,q)

    ranked=sorted(good,key=lambda k:(-good[k][0]["min_projected_chord_opening_px"],sum(a*a for a in k)))
    old=(-15,0,0)
    assert old in good
    # Retain representatives with meaningfully distinct angles.
    candidates=[old]
    for options in (ranked, sorted(ranked,key=lambda k:(sum(a*a for a in k),-good[k][0]["min_projected_chord_opening_px"]))):
        base=good[old][0]["min_projected_chord_opening_px"]
        for delta in options:
            row=good[delta][0]
            if row["min_projected_chord_opening_px"]<max(2.3,base+.75):
                continue
            if min(np.linalg.norm(np.asarray(k)-np.asarray(delta)) for k in candidates)<20:
                continue
            candidates.append(delta)
            if len(candidates)>=4:
                break
        if len(candidates)>=4:
            break
    modest=next(k for k in ranked if 0<good[k][0]["angular_difference_from_previous_degrees"]<=45.00001)
    if modest not in candidates:
        candidates.append(modest)
    def table(y):
        return "{"+",".join(f"{p:.14g}" for p in y)+"}"
    lua=["return {"]
    variants={}
    for index,key in enumerate(candidates):
        tag=f"C{index}"
        row,mat,q=good[key]
        expected=[np.asarray(p)@mat.T*local_scale+pivot for p in inputs["check_points"]]
        lua.append('{{id="{}",location={},rotation={},scale={:.14g},points={{{}}},expected={{{}}}}},'.format(
            tag,table(pivot),table(q),local_scale,",".join(table(p) for p in inputs["check_points"]),
            ",".join(table(p) for p in expected)))
        variants[tag]=row
    lua.append("}")
    (scene/"BOW_CONFIG.lua").write_text("\n".join(lua)+"\n",encoding="UTF-8")
    result={"candidates":variants,"passing":len(good),"tested":len(all_rows),"rows":all_rows,
            "projection":{"zoom":zoom,"height":720,"opening_reference":"perpendicular distance from bowstring centerline to two bow-limb landmarks per archer; no occlusion model",
                          "landmarks":landmarks.tolist()}}
    (out/"SWEEP.json").write_text(json.dumps(result,ensure_ascii=False,indent=2)+"\n",encoding="UTF-8")
    print("count",len(all_rows),len(good))
    for tag,row in variants.items():
        print(tag,row["delta_yxz"],row["grip_triangle_pairs"],row["min_projected_chord_opening_px"])


if __name__ == "__main__":
    seek(*map(Path,sys.argv[1:]))
