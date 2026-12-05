"""Build a positive-control baked mesh beside a one-target glTF morph trial."""
import json
from pathlib import Path
import runpy
import sys

import numpy as np

repo,folder,search,out=map(Path,sys.argv[1:])
pack=runpy.run_path(str(repo/"asset_records/models/3D-VMD-008_v01/runtime-attachment-v01/equipment-follow/build-equipment-follow.py"))["fixture"]
access=runpy.run_path(str(repo/"asset_records/models/3D-ENM-004_v01/appearance-v14-review/fit-coat-motion.py"))["accessor"]
label="front skirt panel R"
v15=folder/"3D-SOL-001_v15_TAIL_DORA.glb"
src=json.loads((folder/"3D-SOL-001_v15_TAIL_EDITABLE.bbmodel").read_bytes())
piece=next(x for x in src["elements"] if x["name"]==label)
fit=json.loads(search.read_bytes())["paths"]["locked_upper_ring"]
ring=np.array(fit["ring_displacements_at_peak_before_taper"])
names=list(piece["vertices"])
cloud=np.array(list(piece["vertices"].values()))

for mode in ("baked","morph"):
    doc,buf=pack.read_glb(v15)
    nd=next(i for i,n in enumerate(doc["nodes"]) if n["name"]==label)
    mesh=doc["meshes"][doc["nodes"][nd]["mesh"]]
    primitive,=mesh["primitives"]
    attrs=primitive["attributes"]
    xyz=access(doc,buf,attrs["POSITION"])
    old_norm=access(doc,buf,attrs["NORMAL"])
    faces=access(doc,buf,primitive["indices"]).astype(int).reshape(-1,3)
    match=np.argmin(np.linalg.norm(xyz[:,None,:]*16-cloud,axis=2),axis=1)
    assert np.allclose(xyz*16,cloud[match],atol=1e-5)
    params=np.array([[int(k) for k in names[i][1:].split("-")] for i in match])
    col=params[:,2]/6
    delta=ring[params[:,1]].copy()
    delta[:,0]*=np.clip(2*col,.17,1)
    delta[:,2]*=1-.62*col
    actual=xyz+delta/16
    n=np.cross(actual[faces[:,1]]-actual[faces[:,0]],actual[faces[:,2]]-actual[faces[:,0]])
    n/=np.linalg.norm(n,axis=1)[:,None]
    normals=np.empty_like(actual)
    normals[faces.reshape(-1)]=np.repeat(n,3,axis=0)
    if mode=="baked":
        attrs["POSITION"]=pack.append_accessor(doc,buf,actual.tolist(),"f","VEC3",5126,34962,True)
        attrs["NORMAL"]=pack.append_accessor(doc,buf,normals.tolist(),"f","VEC3",5126,34962)
    else:
        primitive["targets"]=[{
            "POSITION":pack.append_accessor(doc,buf,(delta/16).tolist(),"f","VEC3",5126,34962,True),
            "NORMAL":pack.append_accessor(doc,buf,(normals-old_norm).tolist(),"f","VEC3",5126,34962),
        }]
        mesh["weights"]=[0]
        clip=next(a for a in doc["animations"] if a["name"]=="DeepBend")
        times=pack.append_accessor(doc,buf,[[0],[.494],[.507],[1]],"f","SCALAR",5126,with_bounds=True)
        weights=pack.append_accessor(doc,buf,[[0],[1],[1],[0]],"f","SCALAR",5126)
        clip["channels"].append({"sampler":len(clip["samplers"]),"target":{"node":nd,"path":"weights"}})
        clip["samplers"].append({"input":times,"output":weights,"interpolation":"LINEAR"})
    pack.write_glb(doc,buf,out/(mode+"-full.glb"))

