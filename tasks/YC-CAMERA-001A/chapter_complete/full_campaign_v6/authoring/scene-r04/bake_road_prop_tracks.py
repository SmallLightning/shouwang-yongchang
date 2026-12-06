"""Sample the production rigs for the yoke and bedding mounts used in Dora."""
import argparse
import json
import math
from pathlib import Path

import numpy as np

from bake_worksite_grips import GAME, PROJECT, GLB, SCALE, rotation_y, tracks, world_pose


RESIDENT_CLIPS=("Idle","Walk","Talk","WalkStart","WalkStop")
MOUNTS={
    "farmer-yoke":("farmer","ShoulderR",(.104,.118,.005),90,("Idle","Walk","Talk")),
    "resident-yoke":("resident","ShoulderR",(.117,.077,.02),90,RESIDENT_CLIPS),
    "resident-pack":("resident","Chest",(0,-.118,.36),0,RESIDENT_CLIPS),
}


def yxz(matrix):
    x=math.asin(float(np.clip(-matrix[1,2],-1,1)))
    y=math.atan2(matrix[0,2],matrix[2,2])
    z=math.atan2(matrix[1,0],matrix[1,1])
    return x,y,z


def build(output):
    bindings=dict(line.split(",",1) for line in (GAME/"APackActors.csv").read_text(encoding="utf-8").splitlines())
    records=["-- Sampled from APack rig transforms by bake_road_prop_tracks.py.", "return {"]
    summary={}
    for key,(actor,bone,offset,yaw,clips) in MOUNTS.items():
        glb=GLB(PROJECT/bindings[actor])
        bone_id=next(i for i,n in enumerate(glb.d["nodes"]) if n["name"]==bone)
        animations={item["name"]:item for item in glb.d["animations"]}
        records.append(f" [{json.dumps(key)}]={{")
        summary[key]={}
        for name in clips:
            channels=tracks(glb.d,glb.buf,animations[name])
            seconds=float(max(t[-1] for t,v in channels.values()))
            times=np.linspace(0,seconds,math.ceil(seconds*30)+1)
            wrapper=rotation_y(180)
            location=[]
            angles=[]
            for t in times:
                tform=np.asarray(world_pose(glb.d,channels,float(t)))[bone_id]
                location.append(wrapper@(tform[:3,:3]@offset+tform[:3,3])*SCALE)
                angles.append(yxz(wrapper@tform[:3,:3]@rotation_y(yaw)))
            local=np.column_stack((location,np.rad2deg(np.unwrap(angles,axis=0))))
            assert np.max(np.linalg.norm(np.diff(local[:,:3],axis=0),axis=1))<.037
            csv=",".join(f"{value:.6f}" for value in local.ravel())
            records.append(f"  {name}={{seconds={seconds:.8f},steps={len(times)-1},{csv}}},")
            summary[key][name]={"seconds":seconds,"keys":len(times),"min_H":local[:,:3].min(0).tolist(),
                                  "max_H":local[:,:3].max(0).tolist()}
        records.append(" },")
    target=output/"candidate-assets/RoadPropTracks.lua"
    target.parent.mkdir(parents=True,exist_ok=True)
    target.write_text("\n".join([*records,"}",""]),encoding="utf-8")
    (output/"prop-mounts.json").write_text(json.dumps(summary,indent=2)+"\n",encoding="utf-8")


if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("output",type=Path)
    build(parser.parse_args().output)
