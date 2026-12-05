"""Make two collar-only GLB variants while retaining the v04 rig and source atlas."""
from copy import deepcopy
from io import BytesIO
import json
from itertools import product
from pathlib import Path
import runpy
import sys

import numpy as np
from PIL import Image

BRIDGE=Path("asset_records/models/3D-VMD-008_v01/runtime-attachment-v01/equipment-follow/build-equipment-follow.py")
FIT=Path("asset_records/models/3D-ENM-004_v01/appearance-v14-review/fit-coat-motion.py")
WALK=Path("tasks/TEAM-ASSET-001/B/dora-preview-v01/walk-contact-v01/forward-travel-v04/candidates/3D-SOL-001")
COLLARS=("cross linen collar","short linen collar")

def basis(degrees):
    angle=np.radians(degrees)
    return np.array(((np.cos(angle),-np.sin(angle),0),
                     (np.sin(angle),np.cos(angle),0),(0,0,1)))

def build(repo,initial,work):
    helpers=runpy.run_path(str(repo/BRIDGE))
    pack=helpers["fixture"]
    actor=runpy.run_path(str(repo/FIT))["Model"](initial)
    original=actor.doc
    primitive=original["meshes"][0]["primitives"][0]
    attr=primitive["attributes"]
    positions=actor.acc(attr["POSITION"])
    uv=actor.acc(attr["TEXCOORD_0"])
    assert np.min(uv)>=0 and np.max(uv)<=1
    groups={}
    elements=json.loads((repo/WALK/"model.bbmodel").read_bytes())["elements"]
    for b in (e for e in elements if e["name"] in COLLARS):
        lo=np.asarray(b["from"])
        hi=np.asarray(b["to"])
        origin=np.asarray(b["origin"])
        rotation=basis(b["rotation"][2])
        canonical=np.asarray(list(product(*zip(lo,hi))))
        corners=((canonical-origin)@rotation.T+origin)/16
        delta=np.linalg.norm(corners[:,None,:]-positions[None,:,:],axis=2)
        inds=np.flatnonzero(delta.min(axis=0)<1e-5)
        assert delta.min(axis=1).max()<1e-5 and len(inds)==24
        indices=actor.acc(primitive["indices"]).astype(int).reshape(-1,3)
        subset=indices[np.all(np.isin(indices,inds),axis=1)]
        assert len(subset)==12,b["name"]
        groups[b["name"]]=(inds,origin,rotation,lo,hi)
    assert set(groups)==set(COLLARS)
    assert len(np.union1d(groups[COLLARS[0]][0],groups[COLLARS[1]][0]))==48
    image,=original["images"]
    view=original["bufferViews"][image["bufferView"]]
    begin=view.get("byteOffset",0)
    old=Image.open(BytesIO(actor.data[begin:begin+view["byteLength"]])).convert("RGBA")
    old_matrix=np.asarray(old)
    colored=old_matrix.copy()
    factor=np.asarray((.88,.843,.827))
    colored[:,:,:3]=np.clip(np.rint(old_matrix[:,:,:3]*factor),0,255).astype(np.uint8)
    atlas=Image.fromarray(np.concatenate([old_matrix,colored],axis=1))
    atlas_bytes=BytesIO()
    atlas.save(atlas_bytes,format="PNG")
    new_atlas=atlas_bytes.getvalue()
    new_uv=uv.copy()
    new_uv[:,0]/=2
    for inds,*_ in groups.values():
        assert float(uv[inds,0].min())>0 and float(uv[inds,0].max())<1
        new_uv[inds,0]+=.5
    oldpx=np.minimum((uv*np.array(old.size)).astype(int),np.array(old.size)-1)
    newpx=np.minimum((new_uv*np.array(atlas.size)).astype(int),np.array(atlas.size)-1)
    assert np.array_equal(oldpx[:,1],newpx[:,1])
    assert np.array_equal(oldpx[:,0],newpx[:,0]%old.width)

    results={}
    for tag,trim in (("tone",0),("lapel",.26)):
        doc=deepcopy(original)
        buf=bytearray(actor.data)
        doc["images"][0]["bufferView"]=len(doc["bufferViews"])
        doc["bufferViews"].append({"buffer":0,"byteOffset":len(buf),"byteLength":len(new_atlas)})
        buf.extend(new_atlas)
        buf.extend(b"\0"*(-len(buf)%4))
        attr=doc["meshes"][0]["primitives"][0]["attributes"]
        attr["TEXCOORD_0"]=pack.append_accessor(doc,buf,new_uv.tolist(),"f","VEC2",5126,34962)
        changed=[]
        if trim:
            inds,origin,rotation,lo,hi=groups[COLLARS[0]]
            copy=positions.copy()
            local=(copy[inds]*16-origin)@rotation+origin
            low=local[:,1] < (lo[1]+hi[1])/2
            local[low,1]+=trim*(hi[1]-lo[1])
            copy[inds]=((local-origin)@rotation.T+origin)/16
            changed=np.flatnonzero(np.linalg.norm(copy-positions,axis=1)>1e-6).tolist()
            assert len(changed)==12 and set(changed).issubset(set(inds))
            attr["POSITION"]=pack.append_accessor(doc,buf,copy.tolist(),"f","VEC3",5126,34962,True)
        assert doc["skins"]==original["skins"] and doc["animations"]==original["animations"]
        target=work/("actor-"+tag+".glb")
        pack.write_glb(doc,buf,target)
        results[tag]={"trim_lower_collar_fraction":trim,"position_vertices_changed":changed}
    (work/"COLLAR.json").write_text(json.dumps({"atlas_original_size":old.size,
        "atlas_duplicated_size":atlas.size,"factors_srgb":factor.tolist(),"collars":list(groups),
        "variants":results},indent=2)+"\n",encoding="UTF-8")
    print(results,flush=True)

if __name__=="__main__":
    build(*map(Path,sys.argv[1:]))
