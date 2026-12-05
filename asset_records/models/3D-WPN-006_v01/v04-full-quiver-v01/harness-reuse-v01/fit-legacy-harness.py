"""Select the old authored four strap pieces by BBMODEL cube/GLB vertex matches."""
import copy
from collections import Counter
import hashlib
from itertools import product
import json
from pathlib import Path
import runpy
import subprocess
import sys

import numpy as np

PUBLISHED="5094230a73f653a0e32413176f2a62206837d970"
SRC=Path("asset_records/models/3D-SOL-001_v01")
PRIOR=Path("asset_records/models/3D-WPN-006_v01/v04-full-quiver-v01")
BARS=("front diagonal hemp strap","back diagonal hemp strap","hemp shoulder bridge","hip connection")


def sha(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()


def parts(model,blueprint,names):
    primitive=model.doc["meshes"][0]["primitives"][0]
    attrs=primitive["attributes"]
    points=model.acc(attrs["POSITION"])
    normals=model.acc(attrs["NORMAL"])
    uvs=model.acc(attrs["TEXCOORD_0"])
    slots=model.acc(attrs["JOINTS_0"]).astype(int)
    indices=model.acc(primitive["indices"]).astype(int).reshape(-1,3)
    elems={e["name"]:e for e in blueprint["elements"]}
    result=[]
    for name in names:
        e=elems[name]
        lo=np.asarray(e["from"])
        hi=np.asarray(e["to"])
        o=np.asarray(e["origin"])
        rot=e.get("rotation",(0,0,0))
        assert rot[0]==rot[1]==0
        a=np.radians(rot[2])
        mat=np.asarray(((np.cos(a),-np.sin(a),0),(np.sin(a),np.cos(a),0),(0,0,1)))
        corners=( (np.asarray(list(product(*zip(lo,hi))))-o)@mat.T+o)/16
        delta=np.linalg.norm(corners[:,None,:]-points[None,:,:],axis=2)
        chosen=np.flatnonzero(delta.min(axis=0)<1e-5)
        assert len(chosen)==24 and delta.min(axis=1).max()<1e-5
        joint_set=set(slots[chosen,0])
        expected=model.doc["skins"][0]["joints"].index(model.ids["Chest"])
        assert joint_set=={expected}
        face_ids=indices[np.isin(indices,chosen).all(axis=1)]
        assert len(face_ids)==12
        local_idx=np.searchsorted(chosen,face_ids)
        result.append((name,points[chosen],normals[chosen],uvs[chosen],local_idx))
    return result


def write_glb(trial,out,model,data_parts,fit):
    fit_api=trial.rig["fixture"]
    source=model.doc
    primitives=source["meshes"][0]["primitives"]
    assert len(primitives)==1 and primitives[0]["material"]==0
    doc={"asset":{"version":"2.0","generator":"YC-B isolated harness fit"},"scene":0,
         "scenes":[{"nodes":[]}],"nodes":[],"meshes":[],"buffers":[{}],
         "bufferViews":[],"accessors":[],"materials":copy.deepcopy(source["materials"]),
         "textures":copy.deepcopy(source["textures"]),"samplers":copy.deepcopy(source["samplers"]),"images":[]}
    assert len(source["images"])==1
    if "extensionsUsed" in source:
        doc["extensionsUsed"]=source["extensionsUsed"]
    image=copy.deepcopy(source["images"][0])
    view=source["bufferViews"][image["bufferView"]]
    offset=view.get("byteOffset",0)
    length=view["byteLength"]
    raw=bytearray(model.data[offset:offset+length])
    assert len(raw)==length
    raw.extend(b"\x00"*(-len(raw)%4))
    image["bufferView"]=0
    doc["images"].append(image)
    doc["bufferViews"].append({"buffer":0,"byteLength":length})
    append=fit_api.append_accessor
    center=np.array([0,1.23,0])
    scale=np.asarray(fit["scale"])
    offset=np.asarray(fit["offset"])
    for i,(name,p,n,uv,faces) in enumerate(data_parts):
        adjusted=(p-center)*scale+center+offset
        norms=n/scale
        norms/=np.linalg.norm(norms,axis=1,keepdims=True)
        attrs={"POSITION":append(doc,raw,adjusted.tolist(),"f","VEC3",5126,34962,True),
               "NORMAL":append(doc,raw,norms.tolist(),"f","VEC3",5126,34962),
               "TEXCOORD_0":append(doc,raw,uv.tolist(),"f","VEC2",5126,34962)}
        idx=append(doc,raw,faces.reshape(-1,1).tolist(),"H","SCALAR",5123,34963)
        doc["nodes"].append({"name":name,"mesh":i})
        doc["scenes"][0]["nodes"].append(i)
        doc["meshes"].append({"primitives":[{"attributes":attrs,"indices":idx,"material":0}]})
    fit_api.write_glb(doc,raw,out)


def main(repo,fixture,root):
    helper=runpy.run_path(str(repo/PRIOR/"check-full-quiver.py"))
    loaded=helper["Trial"](repo,fixture)
    old=repo/SRC/"3D-SOL-001_gray_DRAFT_v01.glb"
    blueprint=repo/SRC/"3D-SOL-001_gray_DRAFT_v01.bbmodel"
    for path in (old,blueprint):
        relative=path.relative_to(repo).as_posix()
        obj=subprocess.check_output(["git","-C",str(repo),"cat-file","blob",PUBLISHED+":"+relative])
        assert sha(path)==hashlib.sha256(obj).hexdigest()
    original=loaded.fit["Model"](old)
    rig=parts(original,json.loads(blueprint.read_bytes()),BARS)
    geom=np.concatenate([p[idx] for _,p,_,_,idx in rig])
    labels=np.array([name for name,_,_,_,idx in rig for _ in idx])
    chest=loaded.actor.world({},0)[loaded.qslot]
    inverse=np.linalg.inv(chest)
    qall=loaded.quiver_setup((.065,-.035,.25))

    def assess(local,poses,details=False):
        tally,contact=Counter(),Counter()
        for act,phase in poses:
            body,q,bow=loaded.get(act,phase)
            part=local@q[:3,:3].T+q[:3,3]
            geom_q=qall@q[:3,:3].T+q[:3,3]
            coll=loaded.c["overlaps"](part,body)[0]
            gear=loaded.c["overlaps"](part,geom_q)[0]
            hold=loaded.c["overlaps"](part,bow)[0] if act in ("Idle","Walk") else ()
            tally["body"]+=len(coll)
            tally["quiver"]+=len(gear)
            tally["bow"]+=len(hold)
            if details:
                contact.update(f"{labels[i]} / {loaded.skin[-1][j]}" for i,j in coll)
                contact.update(f"{labels[i]} / {loaded.groups[j]}" for i,j in gear)
                contact.update(f"{labels[i]} / {loaded.bow_groups[j]}" for i,j in hold)
        return {k:tally[k] for k in ("body","quiver","bow")},dict(contact)

    def place(sc,off):
        center=np.array([0,1.23,0])
        p=(geom-center)*sc+center+off
        return p@inverse[:3,:3].T+inverse[:3,3]

    phases=[(act,float(phase)) for act in helper["CLIPS"] for phase in np.arange(12)/12]
    variants=[]
    for sz,sy,dy,dz in product((1,1.07,1.14,1.21),(1,1.04),(-.02,0,.02),(-.02,0,.02)):
        sc=[1,sy,sz]
        off=[0,dy,dz]
        res,_=assess(place(sc,off),phases)
        distortion=abs(sz-1)*.22+abs(sy-1)*.50+abs(dy)+abs(dz)
        variants.append({"scale":sc,"offset":off,"counts":res,"distortion":distortion})
    variants.sort(key=lambda c:(c["counts"]["body"],c["counts"]["bow"],c["counts"]["quiver"],c["distortion"]))
    base=next(c for c in variants if c["scale"]==[1,1,1] and c["offset"]==[0,0,0])
    best=variants[0]
    chosen=[] 
    for name,f in (("raw",base),("fitted",best)):
        _,f["detail"]=assess(place(f["scale"],f["offset"]),phases,True)
        write_glb(loaded,root/(name+"-harness.glb"),original,rig,f)
        chosen.append((name,f))
        print(name,f,flush=True)
    refs={"original_bbmodel":sha(blueprint),"original_glb":sha(old),"parts":list(BARS),
          "static_cube_vertices":24,"triangles_per_cube":12,"phases_per_clip":12,"variants":variants,
          "cases":dict(chosen),"attach":"Chest with original rest-space positions and configurable shared scale/placement"}
    (root/"FITTING.json").write_text(json.dumps(refs,indent=2)+"\n",encoding="UTF-8")


if __name__=="__main__":
    main(*map(Path,sys.argv[1:]))
