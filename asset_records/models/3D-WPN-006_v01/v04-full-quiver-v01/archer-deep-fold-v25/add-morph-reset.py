"""Supply neutral morph values in clips that should reset the DeepBend shape."""
import hashlib,json,sys,runpy
from pathlib import Path
import numpy as np

repo,before,after,proof=map(Path,sys.argv[1:])
base=repo/"asset_records/models/3D-VMD-008_v01/runtime-attachment-v01"
h=runpy.run_path(str(base/"equipment-follow/build-equipment-follow.py"))
pack=h["fixture"]
doc,buf=pack.read_glb(before)
deep=next(c for c in doc["animations"] if c["name"]=="DeepBend")
nodes=[c["target"]["node"] for c in deep["channels"] if c["target"]["path"]=="weights"]
assert len(nodes)==4 and len(set(nodes))==4
for i in nodes:
    mesh=doc["meshes"][doc["nodes"][i]["mesh"]]
    assert mesh["weights"]==[0]
    assert all(len(p["targets"])==1 for p in mesh["primitives"])
keys=pack.append_accessor(doc,buf,[[0.],[1.]],"f","SCALAR",5126,with_bounds=True)
zero=pack.append_accessor(doc,buf,[[0.],[0.]],"f","SCALAR",5126)
planned={}
for clip in doc["animations"]:
    if clip["name"]==deep["name"]:
        continue
    assert not any(c["target"]["path"]=="weights" for c in clip["channels"])
    i=len(clip["samplers"])
    clip["samplers"].append({"input":keys,"output":zero,"interpolation":"LINEAR"})
    for node in nodes:
        clip["channels"].append({"sampler":i,"target":{"node":node,"path":"weights"}})
    planned[clip["name"]]=[doc["nodes"][node]["name"] for node in nodes]
pack.write_glb(doc,buf,after)
proof.write_text(json.dumps({"unreset_sha256":hashlib.sha256(before.read_bytes()).hexdigest(),
    "new_sha256":hashlib.sha256(after.read_bytes()).hexdigest(),
    "original_DeepBend_channels":len(deep["channels"]),"zero_weight_tracks":planned},indent=2)+"\n",encoding="utf-8")

