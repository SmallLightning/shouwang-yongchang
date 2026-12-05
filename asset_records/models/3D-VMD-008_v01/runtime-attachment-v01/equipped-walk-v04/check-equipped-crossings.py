"""Discrete triangle surface crossings in the actually loaded clip and prop geometry."""
from collections import Counter
import argparse
import importlib.util
from pathlib import Path
import json
import runpy

import numpy as np

EPS=1e-7
GRIPS={"bow":("HandL","bow_grip"),"spear":("HandR","spear_pole"),"shield":("HandL","rear_grip")}


def load(path):
    spec=importlib.util.spec_from_file_location(path.stem,path)
    mod=importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def skinned_triangles(model):
    doc=model.doc
    primitive,=doc["meshes"][0]["primitives"]
    attributes=primitive["attributes"]
    points=model.acc(attributes["POSITION"])
    weights=model.acc(attributes["WEIGHTS_0"])
    slots=model.acc(attributes["JOINTS_0"]).astype(int)
    assert np.all(np.sum(weights,axis=1)==1) and np.all((weights==0)|(weights==1))
    joints=np.asarray(doc["skins"][0]["joints"],dtype=int)
    slot=slots[np.arange(len(weights)),np.argmax(weights,axis=1)]
    bind=model.acc(doc["skins"][0]["inverseBindMatrices"]).reshape(-1,4,4).transpose(0,2,1)
    indices=model.acc(primitive["indices"]).astype(int).reshape(-1,3)
    assert np.all(slot[indices]==slot[indices[:,0,None]])
    names=np.asarray([model.nodes[n]["name"] for n in joints[slot[indices[:,0]]]])
    homogeneous=np.column_stack((points,np.ones(len(points))))
    local=np.einsum("pij,pj->pi",bind[slot],homogeneous)
    return local,joints[slot],indices,names


def pose_triangles(skin,world):
    points,joints,indices,_=skin
    matrix=np.asarray([world[int(n)] for n in joints])
    placed=np.einsum("pij,pj->pi",matrix,points)[:,:3]
    return placed[indices]


def prop_geometry(pack,access,source):
    doc,raw=pack.read_glb(source)
    blocks=[]
    labels=[]
    for node in doc["nodes"]:
        mesh=doc["meshes"][node["mesh"]]
        for primitive in mesh["primitives"]:
            vertices=access(doc,raw,primitive["attributes"]["POSITION"])
            vertices=vertices+np.asarray(node.get("translation",(0,0,0)))
            indices=access(doc,raw,primitive["indices"]).astype(int).reshape(-1,3)
            blocks.append(vertices[indices])
            labels.extend([node["name"]]*len(indices))
    return np.concatenate(blocks),np.asarray(labels)


def overlaps(a,b):
    alo=a.min(axis=1); ahi=a.max(axis=1)
    blo=b.min(axis=1); bhi=b.max(axis=1)
    ca=np.flatnonzero(np.all((alo<=bhi.max(axis=0)+EPS)&(ahi>=blo.min(axis=0)-EPS),axis=1))
    if not len(ca):
        return np.empty((0,2),dtype=int),np.empty((0,2),dtype=int)
    mask=np.all((alo[ca,None]<=bhi+EPS)&(ahi[ca,None]>=blo-EPS),axis=2)
    i,j=np.nonzero(mask)
    if not len(i):
        return np.empty((0,2),dtype=int),np.empty((0,2),dtype=int)
    ia,ib=ca[i],j
    x,y=a[ia],b[ib]
    ae=np.roll(x,-1,axis=1)-x
    be=np.roll(y,-1,axis=1)-y
    an=np.cross(ae[:,0],ae[:,1])
    bn=np.cross(be[:,0],be[:,1])
    an/=np.maximum(np.linalg.norm(an,axis=1,keepdims=True),1e-30)
    bn/=np.maximum(np.linalg.norm(bn,axis=1,keepdims=True),1e-30)
    axes=np.concatenate((an[:,None],bn[:,None],np.cross(ae[:,:,None],be[:,None,:]).reshape(-1,9,3),
                         np.cross(an[:,None],ae),np.cross(bn[:,None],be)),axis=1)
    axes/=np.maximum(np.linalg.norm(axes,axis=-1,keepdims=True),1e-30)
    px=np.einsum("pvc,pkc->pvk",x,axes)
    py=np.einsum("pvc,pkc->pvk",y,axes)
    sat=np.all((px.min(axis=1)<=py.max(axis=1)+EPS)&(py.min(axis=1)<=px.max(axis=1)+EPS),axis=1)
    ax=np.einsum("pvc,pc->pv",y-x[:,0,None,:],an)
    by=np.einsum("pvc,pc->pv",x-y[:,0,None,:],bn)
    proper=sat&(ax.min(axis=1)<-EPS)&(ax.max(axis=1)>EPS)&(by.min(axis=1)<-EPS)&(by.max(axis=1)>EPS)
    pairs=np.column_stack((ia,ib))
    return pairs[proper],pairs[sat&~proper]


def positive_control():
    triangle=np.array([[[0,0,0],[1,0,0],[0,1,0]]],dtype=float)
    crossing=np.array([[[.25,.20,-1],[.25,.25,1],[.75,.25,0]]],dtype=float)
    separated=crossing+2
    assert len(overlaps(triangle,crossing)[0])==1
    assert len(overlaps(triangle,separated)[0])==0
    assert len(overlaps(triangle,triangle)[0])==0 and len(overlaps(triangle,triangle)[1])==1


def inspect(model,props,quaternion_matrix,rotate,phases):
    skin=skinned_triangles(model)
    bone_names=skin[-1]
    walk=model.curves("Walk")
    local={}
    for name,(tri,groups,info) in props.items():
        rotation=quaternion_matrix(rotate(*info["angle"]))
        local[name]=(tri@rotation.T*info["scale"]+np.asarray(info["offset"]),groups,info["bone"])
    summary={p:{"crossing_frames":0,"allowed_grip_frames":0,"non_transverse_frames":0,
                "crossings_by_bone_and_group":Counter(),"samples":[]} for p in props}
    clashes={}
    for phase in phases:
        world=model.world(walk,float(phase))
        body=pose_triangles(skin,world)
        placed={}
        for prop,(source,groups,anchor) in local.items():
            mat=world[model.ids[anchor]]
            equip=source@mat[:3,:3].T+mat[:3,3]
            placed[prop]=equip
            crossings,touches=overlaps(body,equip)
            entry=summary[prop]
            allowed=GRIPS.get(prop)
            hits=Counter((str(bone_names[i]),str(groups[j])) for i,j in crossings)
            grips=hits.pop(allowed,0) if allowed else 0
            if hits:
                entry["crossing_frames"]+=1
                entry["crossings_by_bone_and_group"].update({"/".join(k):v for k,v in hits.items()})
                entry["samples"].append({"phase":round(float(phase),8),
                                         "pairs":{"/".join(k):v for k,v in hits.items()}})
            if grips:
                entry["allowed_grip_frames"]+=1
            if len(touches):
                entry["non_transverse_frames"]+=1
        names=list(placed)
        for i,a in enumerate(names):
            for b in names[i+1:]:
                name=f"{a}/{b}"
                crossing,_=overlaps(placed[a],placed[b])
                if len(crossing):
                    clashes.setdefault(name,[]).append(round(float(phase),8))
    return {"body":summary,"prop_prop_crossing_phases":clashes}


def main(repo,fixture,samples,export):
    positive_control()
    r1=runpy.run_path(str(repo/"asset_records/models/3D-ENM-004_v01/appearance-v14-review/fit-coat-motion.py"))
    p=repo/"asset_records/models/3D-VMD-008_v01/runtime-attachment-v01"
    helper=load(p/"equipment-follow/build-equipment-follow.py")
    data=json.loads((fixture/"INPUTS.json").read_bytes())
    phases=np.linspace(0,1,samples)
    result={}
    for role,case in data["cases"].items():
        folder=fixture/role
        props={n:(*prop_geometry(helper.fixture,r1["accessor"],folder/(n+".glb")),info)
               for n,info in case["props"].items()}
        result[role]={}
        for variant,file in (("v03","baseline.glb"),("v04","actor.glb")):
            m=r1["Model"](folder/file)
            read=inspect(m,props,r1["quaternion_matrix"],helper.rotation_yxz,phases)
            result[role][variant]=read
            print(role,variant,{k:(v["crossing_frames"],v["crossings_by_bone_and_group"]) for k,v in read["body"].items()},{k:len(v) for k,v in read["prop_prop_crossing_phases"].items()},flush=True)
    export.write_text(json.dumps({"epsilon_model_units":EPS,"samples":samples,"cases":result},indent=2)+"\n",encoding="utf-8")


if __name__=="__main__":
    parser=argparse.ArgumentParser()
    parser.add_argument("repo",type=Path)
    parser.add_argument("fixture",type=Path)
    parser.add_argument("samples",type=int)
    parser.add_argument("output",type=Path)
    a=parser.parse_args()
    main(a.repo,a.fixture,a.samples,a.output)
