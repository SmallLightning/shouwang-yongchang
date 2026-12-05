"""Build phase-matched, in-place stopping clips on the existing commander rig."""

import argparse
from copy import deepcopy
from hashlib import sha256
import json
from math import acos, asin, atan2, cos, pi, sin, sqrt
from pathlib import Path
import runpy
from uuid import NAMESPACE_URL, uuid5

import numpy as np


STOPS={"Walk_Stop_A_DRAFT":(17/60,"L"),"Walk_Stop_B_DRAFT":(47/60,"R")}
DURATION=.62
STEPS=62


def smooth(t):
    q=max(0,min(1,t))
    return q*q*(3-2*q)


def euler(matrix):
    return np.rad2deg([atan2(matrix[2,1],matrix[2,2]),asin(float(np.clip(-matrix[2,0],-1,1))),
                       atan2(matrix[1,0],matrix[0,0])])


def local_matrix(model, world, name):
    node=model.ids[name]
    return np.linalg.inv(world[model.parents[node]])@world[node]


def key(clip,name,channel,i,t,values):
    return {"channel":channel,"time":round(float(t),9),"interpolation":"linear",
            "uuid":str(uuid5(NAMESPACE_URL,f"yongchang/enm004/v30/{clip}/{name}/{channel}/{i}")),
            "data_points":[{axis:str(round(float(value),10)) for axis,value in zip("xyz",values)}]}


def axis_x(angle):
    return np.asarray([[1.,0.,0.],[0.,cos(angle),-sin(angle)],[0.,sin(angle),cos(angle)]])


def ankle_and_sole(model, world, vertices, foot, t, early, rest):
    index=model.ids[foot]
    angle=np.deg2rad(euler(world[index][:3,:3])[0])
    local=vertices[foot]
    first=world[index][:3,3]*16
    height=float((local@axis_x(angle).T)[:,1].min()+first[1])
    transfer=smooth(t/.54) if early else smooth((t-.49)/.51)
    rotate=smooth(t/.43) if early else smooth((t-.02)/.38)
    bump=sin(pi*transfer)**2 * (.72 if early else .51)
    pitch=angle*(1-rotate)
    floor=height*(1-smooth(t/.27))+bump if not early else height*(1-transfer)+bump
    y=floor-float((local@axis_x(pitch).T)[:,1].min())
    z=float(first[2]+(rest[index][2,3]*16-first[2])*transfer)
    if t==0:
        y=float(first[1])
    return y,z,pitch,height


def fit_pose(model, original, rest, sole, early, t):
    spec={}
    legs={}
    for side in "LR":
        joint="Foot"+side
        y,z,pitch,height=ankle_and_sole(model,original,sole,joint,t,side==early,rest)
        upper=-model.nodes[model.ids["Shin"+side]]["translation"][1]*16
        lower=-model.nodes[model.ids[joint]]["translation"][1]*16
        raised=-model.nodes[model.ids["Thigh"+side]]["translation"][1]*16
        legs[side]=(y,z,pitch,upper,lower,raised,height)
    origin=local_matrix(model,original,"Hips")[:3,3]*16
    settled=local_matrix(model,rest,"Hips")[:3,3]*16
    hips=origin+(settled-origin)*smooth(t)
    max_height=min(y+raise_at+sqrt((upper+lower)**2-z*z)
                   for y,z,_,upper,lower,raise_at,_ in legs.values())
    hips[1]=min(hips[1],max_height)
    spec["Hips"]={"position":hips-settled}
    for side,(y,z,pitch,upper,lower,raised,_) in legs.items():
        dy=y-(hips[1]-raised)
        shin=-acos(float(np.clip((dy*dy+z*z-upper*upper-lower*lower)/(2*upper*lower),-1,1)))
        thigh=atan2(-z,-dy)-atan2(lower*sin(shin),upper+lower*cos(shin))
        foot=pitch-thigh-shin
        for joint,value in zip(("Thigh","Shin","Foot"),(thigh,shin,foot)):
            spec[joint+side]={"rotation":[float(np.rad2deg(value)),0,0]}
        if t==0 or t==1:
            for joint in ("Thigh","Shin","Foot"):
                name=joint+side
                pose=original if t==0 else rest
                spec[name]["rotation"]=euler(local_matrix(model,pose,name)[:3,:3]).tolist()
    if t==0:
        spec["Hips"]["position"]=origin-settled
    return spec


def write_stops(args):
    asset=args.asset
    h=runpy.run_path(str(asset/"appearance-v14-review/fit-coat-motion.py"))
    m=h["Model"](args.glb)
    source=json.loads(args.base.read_bytes())
    walk,=(a for a in source["animations"] if a["name"]=="Walk")
    names={d["name"]:u for u,d in walk["animators"].items()}
    idle=m.curves("Idle")
    rest=m.world({},0)
    ready=m.world(idle,0)
    cur=m.curves("Walk")
    g=m.doc["meshes"][0]["primitives"][0]["attributes"]
    verts=m.acc(g["POSITION"])
    joint=m.acc(g["JOINTS_0"])[:,0]
    inverse=m.acc(m.doc["skins"][0]["inverseBindMatrices"]).reshape(-1,4,4).transpose(0,2,1)
    sole={}
    for foot in ("FootL","FootR"):
        i=m.ids[foot]
        v=verts[joint==i]
        local=np.column_stack((v,np.ones(len(v))))@inverse[i].T
        sole[foot]=local[:,:3]*16
    info={}
    for clip,(phase,early) in STOPS.items():
        initial=m.world(cur,phase)
        transition=deepcopy(walk)
        transition.update(name=clip,length=DURATION,loop="once",
                          uuid=str(uuid5(NAMESPACE_URL,f"yongchang/enm004/v30/{clip}")))
        for animator in transition["animators"].values():
            animator.pop("keyframes",None)
        rotations=("UpperArmL","UpperArmR","ForearmL","ForearmR",
                   "SkirtL","SkirtR","Chest","Head")
        metadata={}
        for n in rotations:
            a=euler(local_matrix(m,initial,n)[:3,:3])
            b=euler(local_matrix(m,ready,n)[:3,:3])
            metadata[n]=(a,b)
        for i in range(STEPS+1):
            q=i/STEPS
            t=q*DURATION
            spec=fit_pose(m,initial,rest,sole,early,q)
            for n,(a,b) in metadata.items():
                angle=a+(b-a)*smooth(q)
                spec[n]={"rotation":angle}
            for name,channels in spec.items():
                track=transition["animators"][names[name]]
                track.setdefault("keyframes",[]).extend(key(clip,name,mode,i,t,v) for mode,v in channels.items())
        source["animations"].append(transition)
        info[clip]={"walk_handoff_phase":phase,"first_replant_foot":early,"duration":DURATION,
                    "source_keys_per_channel":STEPS+1}
    with args.output.open("x",encoding="utf-8") as f:
        json.dump(source,f,ensure_ascii=False,separators=(",",":"))
    args.audit.write_text(json.dumps({"baseline_input_sha256":sha256(args.glb.read_bytes()).hexdigest(),
                                     "recipe":info},indent=2)+"\n",encoding="utf-8")


if __name__=="__main__":
    parser=argparse.ArgumentParser()
    for name in ("asset","base","glb","output","audit"):
        parser.add_argument(name,type=Path)
    write_stops(parser.parse_args())
