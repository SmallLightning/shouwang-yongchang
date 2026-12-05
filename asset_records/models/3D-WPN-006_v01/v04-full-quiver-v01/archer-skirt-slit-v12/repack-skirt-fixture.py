"""Repack the skirt panels and two sash tabs into the v11 runtime fixture."""
import hashlib
import json
from pathlib import Path
import runpy
import sys
import numpy as np

repo, original, before_source, after_source, out, report=map(Path,sys.argv[1:])
path=repo/"asset_records/models/3D-VMD-008_v01/runtime-attachment-v01"
pack=runpy.run_path(str(path/"equipment-follow/build-equipment-follow.py"))["fixture"]
accessor=runpy.run_path(str(repo/"asset_records/models/3D-ENM-004_v01/appearance-v14-review/fit-coat-motion.py"))["accessor"]
base,data=pack.read_glb(original)
old,new=(json.loads(p.read_bytes()) for p in (before_source,after_source))
labels=tuple(f"{part} {s}" for part in ("front skirt panel","back skirt panel","outer skirt turn") for s in "LR")+("short sash tab","tall sash tab")
assert all(old[k]==new[k] for k in old.keys()-{"elements"})
old_e,new_e=({p["name"]:p for p in doc["elements"]} for doc in (old,new))
assert {k for k in old_e if old_e[k]!=new_e[k]}==set(labels)
def native_mesh(n):
    node,=(x for x in base["nodes"] if x["name"]==n)
    mesh,=base["meshes"][node["mesh"]]["primitives"]
    t=accessor(base,data,mesh["indices"]).astype(int).reshape(-1,3)
    p=accessor(base,data,mesh["attributes"]["POSITION"])[t]
    uv=accessor(base,data,mesh["attributes"]["TEXCOORD_0"])[t]
    return mesh,p,uv

def arrays(element):
    verts=[]
    uv=[]
    for face in element["faces"].values():
        assert face["texture"]==0
        keys=face["vertices"]
        assert len(keys)==3
        verts.append([element["vertices"][k] for k in keys])
        uv.append([face["uv"][k] for k in keys])
    return np.array(verts)/16,np.array(uv)/512

results={}
for label in labels:
    p=old_e[label]
    q=new_e[label]
    assert p["type"]=="cube" and q["type"]=="mesh"
    assert all(p[k]==q[k] for k in ("uuid","origin","rotation","name"))
    mesh,native_xyz,native_uv=native_mesh(label)
    assert set(mesh["attributes"])=={"POSITION","TEXCOORD_0","NORMAL"}
    before=16*native_xyz.reshape(-1,3)+np.array(p["origin"])
    minmax=np.stack((before.min(axis=0),before.max(axis=0)))
    mismatch=float(np.max(np.abs(minmax-np.stack((p["from"],p["to"])))))
    assert mismatch<2e-6,(label,mismatch)
    pos,uv=arrays(q)
    normal=np.cross(pos[:,1]-pos[:,0],pos[:,2]-pos[:,0])
    norm=np.linalg.norm(normal,axis=-1,keepdims=True)
    assert np.all(norm>1e-10)
    normal=np.repeat(normal/norm,3,axis=0)
    add=pack.append_accessor
    mesh["attributes"]={
        "POSITION":add(base,data,pos.reshape(-1,3).tolist(),"f","VEC3",5126,34962,True),
        "NORMAL":add(base,data,normal.tolist(),"f","VEC3",5126,34962),
        "TEXCOORD_0":add(base,data,uv.reshape(-1,2).tolist(),"f","VEC2",5126,34962),
    }
    mesh["indices"]=add(base,data,[[i] for i in range(pos.size//3)],"H","SCALAR",5123,34963)
    results[label]={"baseline_box_bounds_error_BB":mismatch,"new_triangles":len(pos)}
base["asset"]["generator"]="Blockbench 5.2.2 glTF exporter; local v11 cuff overlay and v12 skirt overlay"
pack.write_glb(base,data,out)
def sha(target):
    return hashlib.sha256(target.read_bytes()).hexdigest()
report.write_text(json.dumps({"base_native_sha256":sha(original),"source_sha256":sha(after_source),
  "runtime_sha256":sha(out),"patch_scope":results,
  "route":"v11 runtime fixture + six v12 skirt meshes and two sash tabs; native v12 full export pending"},
  indent=2)+"\n",encoding="utf-8")
print(results,flush=True)
