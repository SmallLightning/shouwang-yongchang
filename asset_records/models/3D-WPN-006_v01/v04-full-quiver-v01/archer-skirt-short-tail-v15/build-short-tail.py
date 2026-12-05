"""Replace only the two short-tail DeepBend tracks in the accepted comparison lineage."""
import hashlib
import json
from pathlib import Path
import runpy
import sys
from uuid import UUID, uuid5

import numpy as np

repo, baseline, fit, out=map(Path,sys.argv[1:5])
choice=sys.argv[5]
helper=runpy.run_path(str(repo/"asset_records/models/3D-VMD-008_v01/runtime-attachment-v01/equipment-follow/build-equipment-follow.py"))
pack=helper["fixture"]
math3d=runpy.run_path(str(repo/"asset_records/models/3D-ENM-004_v01/appearance-v14-review/fit-coat-motion.py"))
old_source=baseline/"3D-SOL-001_v14_FOLLOW_EDITABLE.bbmodel"
old_runtime=baseline/"3D-SOL-001_v14_FOLLOW_DORA.glb"
src=json.loads(old_source.read_bytes())
data,buf=pack.read_glb(old_runtime)
tuning=json.loads(fit.read_bytes())
section="pitch_yaw_roll_and_pivot_translation"
parameters=np.asarray(tuning[section][choice]["parameters"])
base_x,base_y,base_z=tuning["v14_profile_deg_y_BB_z_BB"]
pivot=np.asarray(tuning["tail_root_parent_BB"])
group="short sash follow"
label="DeepBend"
uuid=next(g["uuid"] for g in src["groups"] if g["name"]==group)
node=next(i for i,n in enumerate(data["nodes"]) if n["name"]==group)
base_t=np.asarray(data["nodes"][node]["translation"])
clip=next(c for c in data["animations"] if c["name"]==label)
src_clip=next(c for c in src["animations"] if c["name"]==label)
animator=src_clip["animators"][uuid]

def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()

assert sha(old_runtime)==tuning["baseline_runtime_sha256"]
baked_times=sorted(set(np.linspace(0,1,97).tolist()+[.095,.905]))
angles=[]
rotations=[]
offsets=[]
for t in baked_times:
    w=1-abs(2*t-1)
    scale=1 if choice=="apply_to_clip_endpoints" else min(w/.19,1)
    original=math3d["quaternion_matrix"](np.asarray(helper["rotation_yxz"](0,base_x*w,0)))
    angle=np.array((base_x*w,0,0))+parameters[:3]*w
    quat=np.asarray(helper["rotation_yxz"](angle[1],angle[0],angle[2]))
    new=math3d["quaternion_matrix"](quat)
    position=np.array((0,base_y*w,base_z*w))+parameters[3:]*scale+pivot@(original-new).T
    angles.append(angle.tolist())
    rotations.append(quat.tolist())
    offsets.append(position)

def key(channel,t,values):
    return {"channel":channel,"time":float(t),"interpolation":"linear",
            "uuid":str(uuid5(UUID(uuid),f"v15 {channel} {t:.9f}")),
            "data_points":[{axis:format(v,".12g") for axis,v in zip("xyz",values)}]}

animator["keyframes"]=[key("rotation",t,r) for t,r in zip(baked_times,angles,strict=True)]+[
                        key("position",t,p) for t,p in zip(baked_times,offsets,strict=True)]
in_a=pack.append_accessor(data,buf,[[t] for t in baked_times],"f","SCALAR",5126,with_bounds=True)
output_tracks={"rotation":pack.append_accessor(data,buf,rotations,"f","VEC4",5126),
    "translation":pack.append_accessor(data,buf,[(base_t+p/16).tolist() for p in offsets],"f","VEC3",5126)}
changed=[]
for c in clip["channels"]:
    if c["target"]["node"]!=node:
        continue
    path=c["target"]["path"]
    changed.append(path)
    clip["samplers"][c["sampler"]]={"input":in_a,"output":output_tracks[path],"interpolation":"LINEAR"}
assert sorted(changed)==["rotation","translation"]

runtime=out/"3D-SOL-001_v15_TAIL_DORA.glb"
source=out/"3D-SOL-001_v15_TAIL_EDITABLE.bbmodel"
data["asset"]["generator"]="Blockbench v10 native mesh lineage; v15 Dora short sash fit fixture"
pack.write_glb(data,buf,runtime)
source.write_text(json.dumps(src,ensure_ascii=False,separators=(",",":"))+"\n",encoding="utf-8")
out.joinpath("TAIL_EXPORT.json").write_text(json.dumps({
    "source_sha256":sha(source),"runtime_sha256":sha(runtime),
    "v14_source_sha256":sha(old_source),"v14_glb_sha256":sha(old_runtime),
    "selected":choice,"changed_node":group,"changed_clip":label,"changed_paths":changed,
    "keys_per_path":len(baked_times),"route":"v14 Dora GLB with two short sash motion tracks replaced",
},indent=2)+"\n",encoding="utf-8")

