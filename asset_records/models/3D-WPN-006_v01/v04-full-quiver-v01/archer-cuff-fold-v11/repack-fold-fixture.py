"""Repack two v11 sleeves into v10's verified native GLB for local Dora inspection."""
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
labels=("folded linen hem L","folded linen hem R")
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
    assert all(p["vertices"][k]==q["vertices"][k] for k in p["vertices"] if k.startswith(("r08","r09")))
    mesh,native_xyz,native_uv=native_mesh(label)
    exact_xyz,exact_uv=arrays(p)
    assert set(mesh["attributes"])=={"POSITION","TEXCOORD_0","NORMAL"}
    distance=np.stack([
        np.max(abs(native_xyz[:,None]-np.roll(exact_xyz,shift,axis=1)[None]),axis=(2,3))
        for shift in range(3)
    ],axis=0)
    nearest=distance.reshape(3,len(native_xyz),len(exact_xyz))
    paired=np.argmin(nearest.transpose(1,0,2).reshape(len(native_xyz),-1),axis=1)
    shift,index=np.divmod(paired,len(exact_xyz))
    err=float(distance[shift,np.arange(len(shift)),index].max())
    assert err<1e-7 and len(np.unique(index))==len(exact_xyz),err
    old_uv=np.array([np.roll(exact_uv[i],s,axis=0) for i,s in zip(index,shift)])
    uv_error=float(np.max(abs(old_uv-native_uv)))
    assert uv_error<1e-7,(label,uv_error)
    pos,uv=arrays(q)
    pos=np.array([np.roll(pos[i],s,axis=0) for i,s in zip(index,shift)])
    uv=np.array([np.roll(uv[i],s,axis=0) for i,s in zip(index,shift)])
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
    results[label]={"baseline_triangles_matched":len(index),"position_error":err,"uv_error":uv_error}
base["asset"]["generator"]="Blockbench 5.2.2 glTF exporter; local cuff mesh overlay v11"
pack.write_glb(base,data,out)
def sha(target):
    return hashlib.sha256(target.read_bytes()).hexdigest()
report.write_text(json.dumps({"base_native_sha256":sha(original),"source_sha256":sha(after_source),
  "runtime_sha256":sha(out),"patch_scope":results,
  "route":"Blockbench v10 native GLB and v11 BBMODEL cuff triangle overlay; source opened in Blockbench"},
  indent=2)+"\n",encoding="utf-8")
print(results,flush=True)
