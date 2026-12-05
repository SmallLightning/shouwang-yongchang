"""Convert the approved comparison trajectory into Blockbench's observed ZYX channels."""
import hashlib
import json
import math
from pathlib import Path
import runpy
import sys

import numpy as np

repo,runtime,neutral,peak,neutral_out,peak_out,record=map(Path,sys.argv[1:])
r=repo/"asset_records/models/3D-VMD-008_v01/runtime-attachment-v01"
pack=runpy.run_path(str(r/"equipment-follow/build-equipment-follow.py"))["fixture"]
h=runpy.run_path(str(repo/"asset_records/models/3D-ENM-004_v01/appearance-v14-review/fit-coat-motion.py"))
goals,binary=pack.read_glb(runtime)
read=h["accessor"]
group="short sash follow"
pose="DeepBend"
index=next(i for i,n in enumerate(goals["nodes"]) if n["name"]==group)
clip=next(a for a in goals["animations"] if a["name"]==pose)
channel,=[c for c in clip["channels"] if c["target"]["node"]==index and c["target"]["path"]=="rotation"]
sampler=clip["samplers"][channel["sampler"]]
times=read(goals,binary,sampler["input"]).ravel()
rots=read(goals,binary,sampler["output"])

def from_zyx(q):
    mat=h["quaternion_matrix"](q.astype(np.float64)/np.linalg.norm(q.astype(np.float64)))
    sy=np.clip(-mat[2,0],-1,1)
    assert abs(sy)<.9999999
    return np.rad2deg([math.atan2(mat[2,1],mat[2,2]),math.asin(sy),math.atan2(mat[1,0],mat[0,0])])

eulers=np.array([from_zyx(q) for q in rots])
tracked={}
for old,new in ((neutral,neutral_out),(peak,peak_out)):
    source=json.loads(old.read_bytes())
    uid=next(x["uuid"] for x in source["groups"] if x["name"]==group)
    group_data=next(x["animators"][uid] for x in source["animations"] if x["name"]==pose)
    rotations=sorted((x for x in group_data["keyframes"] if x["channel"]=="rotation"),key=lambda x:x["time"])
    assert len(rotations)==len(times)==99
    assert np.allclose([x["time"] for x in rotations],times,atol=5e-8,rtol=0)
    middle=len(rotations)//2
    before=[float(rotations[middle]["data_points"][0][a]) for a in "xyz"]
    for k,v in zip(rotations,eulers,strict=True):
        assert len(k["data_points"])==1 and k["interpolation"]=="linear"
        k["data_points"][0]={axis:format(n,".13g") for axis,n in zip("xyz",v,strict=True)}
    new.write_text(json.dumps(source,ensure_ascii=False,separators=(",",":"))+"\n",encoding="utf-8")
    tracked[new.name]={"source":old.name,"before_mid_degrees":before,"after_mid_degrees":eulers[middle].tolist(),
                       "new_sha256":hashlib.sha256(new.read_bytes()).hexdigest()}
record.write_text(json.dumps({"trajectory_sha256":hashlib.sha256(runtime.read_bytes()).hexdigest(),
    "edited_channel":group+" | "+pose+" | rotation","editor_local_matrix_order":"ZYX",
    "key_count":len(times),"sources":tracked},indent=2)+"\n",encoding="utf-8")

