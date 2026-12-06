"""Preserve the resident gaits and solve the worksite wrist constraints on top."""
import json
import math
from pathlib import Path
import sys

import numpy as np

GAME=Path(__file__).resolve().parents[2]
PROJECT=GAME.parents[3]
sys.path[:0]=[str(GAME),str(GAME.parents[2]/"YC-012A/tools")]
from glb import GLB
from bake_siege_hit import sample,tracks,world_pose

SCALE=16/33.52
MODES={
    "front":{"lead":1.35,"side":0,"yaw":90,"clips":["CartPush","CartPull","CartHold"],
             "grips":{"L":(.1902,.546,-1.221),"R":(-.1902,.546,-1.221)}},
    "guide":{"lead":1.18,"side":.44,"yaw":50,"clips":["CartGuidePush","CartGuidePull","CartGuideHold"],
             "grips":{"R":(.198,.531,-1.158)}},
}


def rotation_y(degrees):
    c,s=math.cos(math.radians(degrees)),math.sin(math.radians(degrees))
    return np.array([[c,0,s],[0,1,0],[-s,0,c]])


def rotation_quat(mat):
    trace=np.trace(mat)
    if trace>0:
        size=2*math.sqrt(1+trace)
        q=np.array([mat[2,1]-mat[1,2],mat[0,2]-mat[2,0],mat[1,0]-mat[0,1],size*size/4])/size
    else:
        i=int(np.argmax(np.diag(mat)))
        j,k=(i+1)%3,(i+2)%3
        size=2*math.sqrt(1+mat[i,i]-mat[j,j]-mat[k,k])
        q=np.zeros(4)
        q[i],q[j],q[k],q[3]=size/4,(mat[i,j]+mat[j,i])/size,(mat[i,k]+mat[k,i])/size,(mat[k,j]-mat[j,k])/size
    return q/np.linalg.norm(q)


def aim(source,target):
    a=source/np.linalg.norm(source)
    b=target/np.linalg.norm(target)
    v=np.cross(a,b)
    cosine=a@b
    if cosine<-.99999:
        other=np.eye(3)[int(np.argmin(abs(a)))]
        axis=np.cross(a,other)
        axis/=np.linalg.norm(axis)
        return 2*np.outer(axis,axis)-np.eye(3)
    m=np.array([[0,-v[2],v[1]],[v[2],0,-v[0]],[-v[1],v[0],0]])
    return np.eye(3)+m+m@m/(1+cosine)


def hands(doc,pose,names,mode):
    output={}
    body_map=rotation_y(-(mode["yaw"]+180))
    for side,grip in mode["grips"].items():
        shoulder,upper,fore,hand=[names[f"{key}{side}"] for key in ("Shoulder","UpperArm","Forearm","Hand")]
        target=rotation_y(90)@grip+np.array([mode["lead"],0,mode["side"]])
        wrist=body_map@target/SCALE
        # Place the palm across the top of the timber. The wrist itself sits above it.
        wrist[1]+=.020/SCALE
        start=pose[upper,:3,3]
        upper_base=pose[upper,:3,:3]
        fore_base=pose[fore,:3,:3]
        fore_offset=np.asarray(doc["nodes"][fore]["translation"])
        hand_offset=np.asarray(doc["nodes"][hand]["translation"])
        a,b=np.linalg.norm(fore_offset),np.linalg.norm(hand_offset)
        delta=wrist-start
        distance=np.linalg.norm(delta)
        if not abs(a-b)+.001<distance<a+b-.001:
            raise ValueError(f"{side} handle out of reach: {distance*SCALE:.4f} H, limit {(a+b)*SCALE:.4f} H")
        direction=delta/distance
        out=np.array([-.18 if side=="L" else .18,-1.,.06])
        out-=direction*(out@direction)
        out/=np.linalg.norm(out)
        along=(a*a+distance*distance-b*b)/(2*distance)
        elbow=start+along*direction+math.sqrt(a*a-along*along)*out
        upper_rot=aim(upper_base@fore_offset,elbow-start)@upper_base
        fore_rot=upper_rot@upper_base.T@fore_base
        fore_rot=aim(fore_rot@hand_offset,wrist-elbow)@fore_rot
        # The rest hand points down its local -Y. Lay the palm along the shaft.
        shaft=body_map@np.array([1.,0,0])
        palm=aim(fore_rot@np.array([0.,-1.,0]),shaft)@fore_rot
        output.update({(upper,"rotation"):rotation_quat(pose[shoulder,:3,:3].T@upper_rot),
                       (fore,"rotation"):rotation_quat(upper_rot.T@fore_rot),
                       (hand,"rotation"):rotation_quat(fore_rot.T@palm)})
    return output


def clip(glb,names,source,mode,name,reverse):
    base=tracks(glb.d,glb.buf,source)
    duration=float(max(t[-1] for t,_ in base.values()))
    times=np.linspace(0,duration,math.ceil(duration*36)+1)
    buffers={}
    for time in times:
        moment=duration-time if reverse else time
        stamp={key:sample(track,float(moment),key[1]=="rotation") for key,track in base.items()}
        keys=("Hips","Spine")
        if mode["yaw"]!=90:
            first,spine=[names[n] for n in keys]
            baked=np.asarray(world_pose(glb.d,base,float(moment)))
            hips=rotation_y(90-mode["yaw"])@baked[first,:3,:3]
            stamp[first,"rotation"]=rotation_quat(hips)
            stamp[spine,"rotation"]=rotation_quat(hips.T@baked[spine,:3,:3])
        at={key:(np.array([0.]),np.asarray([value])) for key,value in stamp.items()}
        pose=np.asarray(world_pose(glb.d,at,0))
        stamp.update(hands(glb.d,pose,names,mode))
        for key,value in stamp.items():
            values=buffers.setdefault(key,[])
            if values and key[1]=="rotation" and values[-1]@value<0:
                value=-value
            values.append(value)
    # Verify the result with the same glTF FK graph, including the untouched wrists' ancestry.
    times_1d=np.asarray(times)
    refs={key:(times_1d,np.asarray(values)) for key,values in buffers.items()}
    max_error=0
    points={side:[] for side in mode["grips"]}
    for at in np.linspace(0,duration,len(times)*2-1):
        pose=np.asarray(world_pose(glb.d,refs,float(at)))
        for side,grip in mode["grips"].items():
            points[side].extend(pose[names["Hand"+side],:3,3].tolist())
            result=rotation_y(mode["yaw"]+180)@pose[names["Hand"+side],:3,3]*SCALE
            expected=rotation_y(90)@grip+np.array([mode["lead"],.020,mode["side"]])
            max_error=max(max_error,float(np.linalg.norm(result-expected)))
    if max_error>.004:
        raise ValueError(f"{name}: wrist drift {max_error:.5f} H")
    timeline=glb.acc(times,"SCALAR")
    entry={"name":name,"channels":[],"samplers":[]}
    for (target,kind),values in buffers.items():
        output=glb.acc(values,"VEC4" if kind=="rotation" else "VEC3")
        entry["channels"].append({"sampler":len(entry["samplers"]),"target":{"node":target,"path":kind}})
        entry["samplers"].append({"input":timeline,"output":output,"interpolation":"LINEAR"})
    glb.d["animations"].append(entry)
    return max_error,duration,points


def write(output):
    source=dict(line.strip().split(",") for line in (GAME/"APackActors.csv").read_text(encoding="utf-8").splitlines()
                if line.split(",")[0] in {"smith","resident"})
    result={}
    wrist_tracks={}
    for actor,path in source.items():
        glb=GLB(PROJECT/path)
        names={node["name"]:i for i,node in enumerate(glb.d["nodes"])}
        base={a["name"]:a for a in glb.d["animations"]}
        result[actor]={}
        wrist_tracks[actor]={}
        for key,mode in MODES.items():
            if key=="guide" and actor!="resident":
                continue
            for tag,origin,reverse in zip(mode["clips"],("Walk","Walk","Idle"),(False,True,False)):
                err,duration,points=clip(glb,names,base[origin],mode,tag,reverse)
                result[actor][tag]=err
                wrist_tracks[actor][tag]=(duration,points)
        target=output/"motion/worksite"/f"{actor}.glb"
        target.parent.mkdir(parents=True,exist_ok=True)
        glb.save(target)
    records=["-- Generated by authoring/scene-r04/bake_worksite_grips.py.","return {"]
    for tag,mode in MODES.items():
        keys=",".join(f"{side}={{{','.join(str(v) for v in position)}}}" for side,position in mode["grips"].items())
        clips=",".join(json.dumps(name) for name in mode["clips"])
        records.append(f" {tag}={{lead={mode['lead']},side={mode['side']},yaw={mode['yaw']},clips={{{clips}}},grips={{{keys}}}}},")
    (output/"WorksiteGripPoses.lua").write_text("\n".join([*records,"}",""]),encoding="utf-8")
    (output.parent/"baked-wrist-fit.json").write_text(json.dumps(result,indent=2),encoding="utf-8")
    samples=["-- Generated from the exact worksite glTF animation tracks.","return {"]
    for actor,clips in wrist_tracks.items():
        samples.append(f" {actor}={{")
        for name,(duration,points) in clips.items():
            encoded=",".join(side+"={"+",".join(f"{value:.7f}" for value in p)+"}"
                             for side,p in points.items())
            samples.append(f"  {name}={{seconds={duration:.8f},{encoded}}},")
        samples.append(" },")
    (output.parent/"GripSampleTracks.lua").write_text("\n".join([*samples,"}",""]),encoding="utf-8")


if __name__=="__main__":
    write(Path(sys.argv[1]))
