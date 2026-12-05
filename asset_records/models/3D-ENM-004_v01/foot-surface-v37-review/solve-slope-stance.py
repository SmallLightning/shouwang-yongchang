"""Solve two terrain-anchored diagnostic standing poses and emit shoe ray inputs."""
import json
import math
from pathlib import Path
import re
import runpy
import sys

import numpy as np

UNIT_BB=1/33.585
CASES=("RAMP","SIDE_IDLE")


def align_up(normal):
    up=np.array([0.,1.,0.])
    vector=np.cross(up,normal)
    c=float(up@normal)
    x,y,z=vector
    cross=np.array([[0,-z,y],[z,0,-x],[-y,x,0]])
    return np.eye(3)+cross+cross@cross/(1+c)


def grounded_pose(m, helpers, rest, shoe, normal, elevation, stagger_gain=1.,center_shift=0.):
    hip=m.ids["Hips"]
    lengths={}
    targets={}
    rotation=align_up(normal)
    for side in "LR":
        node=m.ids["Foot"+side]
        thigh=m.ids["Thigh"+side]
        shin=m.ids["Shin"+side]
        tf=rest[node][:3,3]*16
        skin=shoe["Foot"+side][:,:3]*16
        offset=float((skin@rotation.T@normal).min())
        # Place the two ankles on the same contour where a small stagger suffices.
        if abs(normal[2])>.15:
            tf[2]=float(np.clip(-normal[0]*tf[0]/normal[2]*stagger_gain,-1.7,1.7)+center_shift)
        tf[1]=(normal[1]*elevation-normal[0]*tf[0]-normal[2]*tf[2]-offset)/normal[1]
        targets[side]=tf
        lengths[side]=[-m.nodes[j]["translation"][1]*16 for j in (thigh,shin,node)]
    hip_point=rest[hip][:3,3]*16
    current=hip_point[1]
    max_hip=min(p[1]+offset+math.sqrt((a+b)**2-p[2]**2)
                for side,p in targets.items() for offset,a,b in (lengths[side],))
    hip_point[1]=min(current,max_hip-.01)
    posed_local={}
    for side,(offset,a,b) in lengths.items():
        p=targets[side]
        y=p[1]-(hip_point[1]-offset);z=p[2]
        knee=-math.acos(float(np.clip((y*y+z*z-a*a-b*b)/(2*a*b),-1,1)))
        thigh=math.atan2(-z,-y)-math.atan2(b*math.sin(knee),a+b*math.cos(knee))
        rotate=helpers["axis_x"]
        posed_local[m.ids["Thigh"+side]]=rotate(thigh)
        posed_local[m.ids["Shin"+side]]=rotate(knee)
        posed_local[m.ids["Foot"+side]]=rotate(-(knee+thigh))@rotation
        assert abs((rotate(knee+thigh)@posed_local[m.ids["Foot"+side]])[1,1]-rotation[1,1])<1e-8
    resolved={}
    def get(node):
        if node in resolved: return resolved[node]
        parent=m.parents.get(node)
        before=rest[node]
        local=np.linalg.inv(rest[parent])@before if parent in rest else before.copy()
        if node==hip: local[:3,3]=hip_point/16
        if node in posed_local: local[:3,:3]=posed_local[node]
        resolved[node]=get(parent)@local if parent in rest else local
        return resolved[node]
    for node in rest: get(node)
    for s,p in targets.items():
        assert np.max(np.abs(resolved[m.ids["Foot"+s]][:3,3]*16-p))<1e-5
    return resolved,{"ankle_goal_bb":{s:v.tolist() for s,v in targets.items()},"hip_shift_bb_y":float(hip_point[1]-current),
                     "rotations_local_degrees":{m.nodes[j]["name"]:helpers["euler"](r).tolist() for j,r in posed_local.items()}}


def main(asset, folder):
    v36=asset/"physics-v36-review"
    sha_file=v36/"DORA_FINAL_60.txt"
    asset_path=asset/"locomotion-v34-review/character.glb"
    h=runpy.run_path(str(asset/"appearance-v14-review/fit-coat-motion.py"))
    m=h["Model"](asset_path)
    helper=runpy.run_path(str(asset/"appearance-v30-review/author-stops.py"))
    check=runpy.run_path(str(asset/"appearance-v18-review/verify-continuous-clearance.py"))
    signed=runpy.run_path(str(asset/"appearance-v27-review/probe-drape.py"))["signed_gaps"]
    load=runpy.run_path(str(asset/"locomotion-v32-review/build-profile.py"))
    read=runpy.run_path(str(asset/"physics-v35-review/review-physics.py"))
    shoes={k:np.unique(np.round(v,9),axis=0) for k,v in load["shoe_vertices"](m).items()}
    clearance_shape=check["enclose_exported_cubes"](m)
    raw=sha_file.read_text(encoding="utf8")
    numbers=r"(-?\d+\.\d+)"
    holds={c:(int(i),float(x)) for c,i,a,b,x in re.findall(r"\[PHYS\] HOLD (\w+) (\d+) "+numbers+" "+numbers+" "+numbers,raw)}
    rays={name:(float(y),float(ny),float(nz)) for name,tag,y,ny,nz in read["RAY"].findall(raw)}
    actual={row[0]:row for row in read["SAMPLE"].findall(raw)}
    rest=m.world(m.curves("Idle"),0)
    record={}
    id=0
    body_pairs={"skirts_legs":(("SkirtL","SkirtR"),("ThighL","ThighR","ShinL","ShinR","FootL","FootR")),
                "arms_legs":(("HandL","HandR","ForearmL","ForearmR"),("ThighL","ThighR","ShinL","ShinR","FootL","FootR"))}
    with (folder/"STANCE_POINTS.csv").open("w",encoding="ascii",newline="\n") as out:
        for name in CASES:
            row=actual[name]
            x,y,z,yaw=map(float,row[7:11])
            assert row[4]=="Idle" and yaw==0.
            sx=holds[name][1]
            ref_y,ny,nz=rays[name]
            normal=np.array([-sx,ny,-nz])
            normal/=np.linalg.norm(normal)
            def inspect(pose):
                parts=lambda group:h["concatenated"](h["transform"](clearance_shape[m.ids[n]],pose[m.ids[n]]) for n in group)
                return {tag:float(signed(parts(lhs),parts(rhs)).min()*16) for tag,(lhs,rhs) in body_pairs.items()}
            if name=="SIDE_IDLE":
                options=[]
                for gain in np.linspace(.72,1.26,13):
                    for shift in np.linspace(-.85,.85,17):
                        pose,data=grounded_pose(m,helper,rest,shoes,normal,(ref_y-y)/UNIT_BB,gain,shift)
                        clearance=inspect(pose)
                        if min(clearance.values())>=.1:
                            cost=(gain-1)**2+shift*shift
                            options.append((cost,float(gain),float(shift),pose,data,clearance))
                if options:
                    _,gain,shift,solved,settings,gaps=min(options,key=lambda x:x[0])
                    settings["stagger_gain"]=gain
                    settings["sole_forward_adjustment_bb"]=shift
                else:
                    solved,settings=grounded_pose(m,helper,rest,shoes,normal,(ref_y-y)/UNIT_BB)
                    gaps=inspect(solved)
            else:
                solved,settings=grounded_pose(m,helper,rest,shoes,normal,(ref_y-y)/UNIT_BB)
                gaps=inspect(solved)
            settings["world_normal"]=[sx,ny,nz]
            settings["carrier_xyz"]=[x,y,z]
            settings["carrier_altitude_minus_ray"]=float(y-ref_y)
            settings["checks"]={k:{"static_exported_cube_gap_projection_lower_bound_bb":v} for k,v in gaps.items()}
            settings["pose_class"]="static geometric candidate in analysis; pending native asset integration"
            record[name]=settings
            assert all(np.isfinite(np.array(v)).all() for v in (solved[m.ids['FootL']],solved[m.ids['FootR']]))
            for j,pose in enumerate((rest,solved),start=1):
                for f,points in shoes.items():
                    glob=(points@pose[m.ids[f]].T)[:,:3]*16*UNIT_BB
                    glob=glob*[-1,1,-1]+[x,y,z]
                    for index,(x1,y1,z1) in enumerate(glob):
                        id+=1
                        out.write(f"{id},{name},{j},{f},{index},{x1:.9f},{y1:.9f},{z1:.9f}\n")
    (folder/"STANCE_TRIAL.json").write_text(json.dumps({"probe_rows":id,"cases":record},indent=2)+"\n",encoding="utf-8")
    print(json.dumps(record,indent=2))

if __name__=="__main__":
    main(*map(Path,sys.argv[1:]))
