"""Append a seated sweep to two runtime variants of the existing adult rig."""
import argparse
from io import BytesIO
import json
import math
from pathlib import Path

import numpy as np
from PIL import Image

from bake_worksite_grips import GAME, PROJECT, GLB, SCALE, aim, rotation_quat, rotation_y, world_pose
from bake_siege_hit import read_accessor


SECONDS=2.0
FRAMES=72
ORIGIN=np.array((-.025,.125,-1.037))
LOCK=np.array((.515,.431,-.950))
SITES={"L":-.437,"R":-.625}
WRIST_LIFT=.016
SEATED_HEIGHT=.575


def rotation_x(degrees):
    a=math.radians(degrees)
    c,s=math.cos(a),math.sin(a)
    return np.array(((1,0,0),(0,c,-s),(0,s,c)))


def oar(time):
    phase=time/SECONDS*math.tau
    yaw=12.5*math.sin(phase)
    pitch=-16-14*math.cos(phase-.45)
    theta,phi=math.radians(yaw),math.radians(pitch)
    axis=np.array((math.cos(theta)*math.cos(phi),math.sin(phi),-math.sin(theta)*math.cos(phi)))
    return yaw,pitch,axis


def seated(glb,names,time):
    phase=time/SECONDS*math.tau
    hip=np.asarray(glb.d["nodes"][names["Hips"]]["translation"]).copy()
    hip[1]=SEATED_HEIGHT
    pose={(names["Hips"],"translation"):hip,
          (names["Spine"],"rotation"):rotation_quat(rotation_x(-7+4.5*math.cos(phase-.16))),
          (names["Chest"],"rotation"):rotation_quat(rotation_y(3.5*math.sin(phase))),
          (names["Head"],"rotation"):rotation_quat(rotation_y(-3*math.sin(phase)))}
    for side in SITES:
        pose[names["Thigh"+side],"rotation"]=rotation_quat(rotation_x(71))
        pose[names["Shin"+side],"rotation"]=rotation_quat(rotation_x(-67))
        pose[names["Foot"+side],"rotation"]=rotation_quat(rotation_x(-4))
    return pose


def pose_at(doc,changes):
    tracks={key:(np.array([0.]),np.asarray([value])) for key,value in changes.items()}
    return np.asarray(world_pose(doc,tracks,0))


def bend_arm(doc,names,pose,side,wrist,axis):
    shoulder,upper,fore,hand=[names[p+side] for p in ("Shoulder","UpperArm","Forearm","Hand")]
    start=pose[upper,:3,3]
    reach=wrist-start
    distance=np.linalg.norm(reach)
    fore_offset=np.asarray(doc["nodes"][fore]["translation"])
    hand_offset=np.asarray(doc["nodes"][hand]["translation"])
    a,b=np.linalg.norm(fore_offset),np.linalg.norm(hand_offset)
    if not abs(a-b)+.001<distance<a+b-.001:
        raise ValueError(f"{side} sweep grip reach {distance*SCALE:.4f} H; range {abs(a-b)*SCALE:.4f}–{(a+b)*SCALE:.4f} H")
    u=reach/distance
    elbow_out=np.array((-.5 if side=="L" else .5,-1,.48))
    elbow_out-=u*(u@elbow_out)
    elbow_out/=np.linalg.norm(elbow_out)
    along=(a*a+distance*distance-b*b)/(2*distance)
    elbow=start+u*along+math.sqrt(a*a-along*along)*elbow_out
    upper_base=pose[upper,:3,:3]
    upper_rot=aim(upper_base@fore_offset,elbow-start)@upper_base
    fore_rot=upper_rot@upper_base.T@pose[fore,:3,:3]
    fore_rot=aim(fore_rot@hand_offset,wrist-elbow)@fore_rot
    palm=aim(fore_rot@np.array((0.,-1.,0.)),axis if side=="L" else -axis)@fore_rot
    return {(upper,"rotation"):rotation_quat(pose[shoulder,:3,:3].T@upper_rot),
            (fore,"rotation"):rotation_quat(upper_rot.T@fore_rot),
            (hand,"rotation"):rotation_quat(fore_rot.T@palm)}


def skin_min(glb,pose):
    doc=glb.d
    skin=doc["skins"][0]
    inv=read_accessor(doc,glb.buf,skin["inverseBindMatrices"]).reshape(-1,4,4).transpose(0,2,1)
    attrs=doc["meshes"][0]["primitives"][0]["attributes"]
    pos=read_accessor(doc,glb.buf,attrs["POSITION"])
    ids=read_accessor(doc,glb.buf,attrs["JOINTS_0"])
    weights=read_accessor(doc,glb.buf,attrs["WEIGHTS_0"])
    trans=pose[skin["joints"]]@inv
    coords=np.column_stack((pos,np.ones(len(pos))))
    posed=np.sum((trans[ids]@coords[:,None,:,None])[...,0]*weights[...,None],axis=1)
    return float(posed[:,1].min())*SCALE+ORIGIN[1]


def add_clip(glb):
    names={n["name"]:i for i,n in enumerate(glb.d["nodes"])}
    times=np.linspace(0,SECONDS,FRAMES+1)
    space=rotation_y(180)
    channels={}
    minimum=math.inf
    for i,time in enumerate(times):
        stamp=seated(glb,names,time)
        current=pose_at(glb.d,stamp)
        _,_,axis=oar(time)
        for side,fraction in SITES.items():
            grip=LOCK+fraction*axis+np.array((0,WRIST_LIFT,0))
            target=space@(grip-ORIGIN)/SCALE
            stamp.update(bend_arm(glb.d,names,current,side,target,space@axis))
        for key,value in stamp.items():
            values=channels.setdefault(key,[])
            if values and key[1]=="rotation" and values[-1]@value<0:
                value=-value
            values.append(value)
        if i%12==0:
            minimum=min(minimum,skin_min(glb,pose_at(glb.d,stamp)))
    anim={"name":"RowSweep","channels":[],"samplers":[]}
    timeline=glb.acc(times,"SCALAR")
    refs={key:(times,np.asarray(values)) for key,values in channels.items()}
    max_error=0
    for time in np.linspace(0,SECONDS,FRAMES*2+1):
        bone=np.asarray(world_pose(glb.d,refs,time))
        _,_,axis=oar(time)
        for side,fraction in SITES.items():
            desired=LOCK+fraction*axis+np.array((0,WRIST_LIFT,0))
            mapped=ORIGIN+space@bone[names["Hand"+side],:3,3]*SCALE
            max_error=max(max_error,float(np.linalg.norm(desired-mapped)))
    assert max_error<.006,max_error
    for (node,path),values in channels.items():
        result=glb.acc(values,"VEC4" if path=="rotation" else "VEC3")
        anim["channels"].append({"sampler":len(anim["samplers"]),"target":{"node":node,"path":path}})
        anim["samplers"].append({"input":timeline,"output":result,"interpolation":"LINEAR"})
    glb.d["animations"]=[anim]
    return {"max_palm_error_H":max_error,"minimum_skin_y_H":minimum,"keys":len(times)}


def brick_coat(glb):
    index=glb.d["materials"][0]["pbrMetallicRoughness"]["baseColorTexture"]["index"]
    image=glb.d["images"][glb.d["textures"][index]["source"]]
    view=glb.d["bufferViews"][image["bufferView"]]
    offset=view.get("byteOffset",0)
    rgba=np.asarray(Image.open(BytesIO(glb.buf[offset:offset+view["byteLength"]])).convert("RGBA")).copy()
    r,g,b=rgba[:,:,:3].astype("int16").transpose(2,0,1)
    blue=(b-r>=11)&(b>g+3)&(g>=r+6)&(r>=25)
    value=(r*.20+g*.60+b*.20)[blue]
    rgba[blue,:3]=np.clip(np.column_stack((value*1.33+17,value*.78,value*.70)),0,255).astype("uint8")
    image_data=BytesIO()
    Image.fromarray(rgba).save(image_data,format="PNG")
    data=image_data.getvalue()
    while len(glb.buf)%4: glb.buf.append(0)
    glb.d["bufferViews"].append({"buffer":0,"byteOffset":len(glb.buf),"byteLength":len(data)})
    glb.buf.extend(data)
    image["bufferView"]=len(glb.d["bufferViews"])-1
    assert int(blue.sum())>100
    return int(blue.sum())


def write(output):
    bindings=dict(row.split(",",1) for row in (GAME/"APackActors.csv").read_text(encoding="utf-8").splitlines())
    root=output/"candidate-assets"
    folder=root/"motion/ferry"
    folder.mkdir(parents=True,exist_ok=True)
    summary={}
    for role in ("pilot","raider"):
        glb=GLB(PROJECT/bindings["resident"])
        stats=add_clip(glb)
        if role=="raider":
            stats["recolored_cloth_texels"]=brick_coat(glb)
        summary[role]=stats
        glb.save(folder/f"{role}.glb")
    def literal(seq): return "{"+",".join(f"{v:.7f}" for v in seq)+"}"
    values=[literal(oar(t)[:2]) for t in np.linspace(0,SECONDS,FRAMES+1)]
    lua=f"return {{seconds={SECONDS},origin={literal(ORIGIN)},lock={literal(LOCK)},angles={{"+",".join(values)+"}}\n"
    (root/"FerryRowPose.lua").write_text(lua,encoding="utf-8")
    (output/"rowing-fit.json").write_text(json.dumps(summary,indent=2)+"\n",encoding="utf-8")


if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("output",type=Path)
    write(parser.parse_args().output)
