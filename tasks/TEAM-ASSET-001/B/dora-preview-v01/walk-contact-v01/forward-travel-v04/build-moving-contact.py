"""Author a flat-ground travelling Walk diagnostic from the four v03 R1 candidates."""
import argparse
import copy
import hashlib
import importlib.util
import json
import math
from pathlib import Path
import runpy
from uuid import NAMESPACE_URL,uuid5

import numpy as np

AUTHOR_RATE=480
VERIFY_RATE=958
SCALE=16/33.585
LIFT=.012
FADE=1/24
HOLD=1/480
HIP_SEAM_HOLD=10/AUTHOR_RATE
HIP_SEAM_FADE=30/AUTHOR_RATE
LIMBS=("L","R")
ROLES=("3D-SOL-001","3D-SOL-002","3D-SOL-003","3D-ENM-001")


def load(path):
    spec=importlib.util.spec_from_file_location(path.stem,path)
    module=importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def smoothstep(x):
    x=min(1,max(0,x))
    return x*x*(3-2*x)


def walk(doc):
    return next(clip for clip in doc["animations"] if clip["name"]=="Walk")


def hip_and_legs(model):
    ids=model.ids
    angles={}
    for side in LIMBS:
        shin=model.nodes[ids["Shin"+side]]["translation"]
        foot=model.nodes[ids["Foot"+side]]["translation"]
        assert shin[0]==shin[2]==foot[0]==foot[2]==0
        assert shin[1]<0 and foot[1]<0
        assert model.parents[ids["Foot"+side]]==ids["Shin"+side]
        assert model.parents[ids["Shin"+side]]==ids["Thigh"+side]
        assert model.parents[ids["Thigh"+side]]==ids["Hips"]
        angles[side]=(-shin[1],-foot[1])
    return angles


def axis_angle(matrix):
    return math.atan2(float(matrix[2,1]),float(matrix[1,1]))


def shortest(x):
    return (x+math.pi)%(2*math.pi)-math.pi


def solve_sagittal(y,z,a,b):
    cosine=(y*y+z*z-a*a-b*b)/(2*a*b)
    assert -1.0000001<=cosine<=1.0000001,(y,z,a,b,cosine)
    knee=-math.acos(max(-1,min(1,cosine)))
    thigh=math.atan2(-z,-y)-math.atan2(b*math.sin(knee),a+b*math.cos(knee))
    assert abs(-a*math.cos(thigh)-b*math.cos(thigh+knee)-y)<1e-8
    assert abs(-a*math.sin(thigh)-b*math.sin(thigh+knee)-z)<1e-8
    return thigh,knee


def pose_track(model,shoes,t,curves,lengths,minimum_shift=0.0):
    world=model.world(curves,t)
    ids=model.ids
    local_hips=world[ids["Hips"]][:3,3].copy()
    local_half=(2*t)%1
    to_switch=min(local_half,1-local_half)*.5 if t<1 else 0
    must_plant="R" if t<.5 else "L"
    fade=smoothstep((to_switch-HOLD)/(FADE-HOLD))
    required={}
    hip_shift=minimum_shift
    for side in LIMBS:
        thigh,shin,foot=(world[ids[label+side]] for label in ("Thigh","Shin","Foot"))
        vertices=shoes["Foot"+side]
        lowest=float((vertices@foot[1]).min())
        clearance=LIFT/SCALE
        target_y=0 if side==must_plant else fade*max(lowest,clearance)
        delta=target_y-lowest
        y,z=(foot[:3,3]-thigh[:3,3])[1:]
        a,b=lengths[side]
        max_down=math.sqrt((a+b-.00005)**2-z*z)
        hip_shift=max(hip_shift, -max_down-y-delta)
        required[side]=(y+delta,z,a,b,thigh,shin,foot)
    result={"Hips":local_hips-np.array([0.,hip_shift,0.])}
    maximum=0.0
    for side,(y,z,a,b,thigh,shin,foot) in required.items():
        old_thigh=axis_angle(thigh)
        old_shin=shortest(axis_angle(shin)-old_thigh)
        old_foot=shortest(axis_angle(foot)-axis_angle(shin))
        assert old_shin<=1e-7 and abs(old_foot)<1e-6
        first,second=solve_sagittal(y+hip_shift,z,a,b)
        pitch=shortest(axis_angle(foot)-first-second)
        for label,new,old in (("Thigh",first,old_thigh),("Shin",second,old_shin),("Foot",pitch,old_foot)):
            result[label+side]=new
            maximum=max(maximum,abs(shortest(new-old)))
    return result,hip_shift,maximum


def quaternion(x):
    return [math.sin(x*.5),0,0,math.cos(x*.5)]


def glb_candidate(model,pack,times,values,path):
    doc=copy.deepcopy(model.doc)
    data=bytearray(model.data)
    clip=walk(doc)
    channels={doc["nodes"][item["target"]["node"]]["name"]:item for item in clip["channels"]}
    input_id=pack.append_accessor(doc,data,[(float(t),) for t in times],"f","SCALAR",5126,with_bounds=True)
    for name,value in values.items():
        is_hips=name=="Hips"
        positions=value if is_hips else [quaternion(v) for v in value]
        output_id=pack.append_accessor(doc,data,positions,"f","VEC3" if is_hips else "VEC4",5126)
        sampler={"input":input_id,"output":output_id,"interpolation":"LINEAR"}
        if name in channels:
            clip["samplers"][channels[name]["sampler"]]=sampler
        else:
            clip["channels"].append({"sampler":len(clip["samplers"]),
                    "target":{"node":model.ids[name],"path":"rotation"}})
            clip["samplers"].append(sampler)
    pack.write_glb(doc,data,path)


def editor_candidate(source,output,role,times,values,model):
    doc=json.loads(source.read_bytes())
    clip=walk(doc)
    ids={item["name"]:item["uuid"] for item in doc["groups"]}
    for name,value in values.items():
        is_hips=name=="Hips"
        if is_hips:
            editor_values=(value-np.asarray(model.nodes[model.ids[name]]["translation"]))*16
        else:
            editor_values=np.column_stack((np.rad2deg(value),np.zeros_like(value),np.zeros_like(value)))
        keys=[{"channel":"position" if is_hips else "rotation",
               "uuid":str(uuid5(NAMESPACE_URL,f"yongchang/{role}/moving-contact-v04/{name}/{i}")),
               "data_points":[{axis:repr(float(v)) for axis,v in zip(("x","y","z"),vector)}],
               "time":float(time),"interpolation":"linear"}
              for i,(time,vector) in enumerate(zip(times,editor_values))]
        clip["animators"][ids[name]]={"name":name,"type":"bone","keyframes":keys}
    with output.open("x",encoding="utf-8") as file:
        json.dump(doc,file,ensure_ascii=False,separators=(",",":"))


def positions(model,shoes,curve,times):
    frames=[]
    for t in times:
        pose=model.world(curve,float(t))
        frames.append({side:(shoes["Foot"+side]@pose[model.ids["Foot"+side]].T)[:,:3]*SCALE for side in LIMBS})
    return {side:np.stack([frame[side] for frame in frames]) for side in LIMBS}


def moving_stats(original,candidate,times,baked_travel=None):
    mid=(times[:-1]+times[1:])/2
    active=np.where(mid<.5,"R","L")
    source_low={side:original[side][:,:,1].min(axis=1) for side in LIMBS}
    target_low={side:candidate[side][:,:,1].min(axis=1) for side in LIMBS}
    v3_positions=[]
    v4_positions=[]
    v3_geometric_low=[]
    v3_intended=[]
    v4_intended=[]
    low_swing=[]
    for i,side in enumerate(active):
        other="L" if side=="R" else "R"
        b=original[side][i:i+2]
        c=candidate[side][i:i+2]
        row=(b[0]+b[1])*.5
        index=row[:,1].argmin()
        v3_positions.append(b[1,index,2]-b[0,index,2])
        v4_positions.append(c[1,index,2]-c[0,index,2])
        v3_intended.append(max(source_low[side][i],source_low[side][i+1]))
        v4_intended.append(max(target_low[side][i],target_low[side][i+1]))
        if max(target_low[other][i],target_low[other][i+1])<=.00030:
            swing=candidate[other][i:i+2]
            v=((swing[0]+swing[1])*.5)[:,1].argmin()
            low_swing.append((i,swing[1,v,2]-swing[0,v,2]))
        lowest=side if source_low[side][i]<=source_low[other][i] else other
        b=original[lowest][i:i+2]
        floor=(b[0]+b[1])*.5
        key=floor[:,1].argmin()
        v3_geometric_low.append(b[1,key,2]-b[0,key,2])
    intended=np.asarray(v4_positions)
    assert np.min(intended)>-8e-6
    delta=max(-float(intended.min()),0.0)
    total=float(np.maximum(0,intended).sum())
    travel=np.r_[0,np.cumsum(np.maximum(0,intended))]
    external=travel if baked_travel is None else baked_travel
    assert len(external)==len(times)
    before_speed=np.diff(times)*external[-1]
    after_speed=np.diff(external)
    assert abs(external[-1]-total)<.01
    cleared=np.minimum(target_low["L"],target_low["R"])
    report={
        "comparable_forward_distance":float(external[-1]),
        "smallest_stance_vertex_step_z":float(intended.min()),
        "max_clamped_negative_step_z":float(delta),
        "source_intended_foot_max_lift":float(max(v3_intended)),
        "candidate_intended_foot_max_lift":float(max(v4_intended)),
        "candidate_lowest_sole_y":float(cleared.min()),
        "source_lowest_foot_backtracks_share":float(np.mean(np.asarray(v3_geometric_low)<-1e-7)),
        "source_lowest_foot_constant_absolute_slip":float(np.abs(before_speed-v3_geometric_low).sum()),
        "source_scheduled_foot_constant_absolute_slip":float(np.abs(before_speed-v3_positions).sum()),
        "candidate_intended_foot_constant_absolute_slip":float(np.abs(before_speed-intended).sum()),
        "candidate_intended_foot_phase_absolute_slip":float(np.abs(after_speed-intended).sum()),
        "candidate_intended_foot_phase_max_interval_slip":float(np.max(np.abs(after_speed-intended))),
        "near_ground_swing_seconds":float(sum(times[i+1]-times[i] for i,_ in low_swing)),
        "near_ground_swing_absolute_slip":float(sum(abs(after_speed[i]-delta) for i,delta in low_swing)),
    }
    return report,travel


def seam_jump(model,curve):
    t,v=curve[model.ids["Hips"]]["translation"]
    at=np.interp([0,1/60,1-1/60,1],t,v[:,1])*SCALE
    return float(abs((at[1]-at[0])-(at[3]-at[2]))*60)


def main(repo,out):
    parts=repo/"asset_records/models/3D-ENM-004_v01"
    Model=runpy.run_path(str(parts/"appearance-v14-review/fit-coat-motion.py"))["Model"]
    shoes_for=runpy.run_path(str(parts/"locomotion-v32-review/build-profile.py"))["shoe_vertices"]
    pack=load(repo/"asset_records/models/3D-VMD-008_v01/runtime-attachment-v01/sidecar-follow/build-follow-fixture.py")
    source=repo/"tasks/TEAM-ASSET-001/B/dora-preview-v01/walk-contact-v01/loop-v03/candidates"
    out.mkdir(parents=True,exist_ok=False)
    result={}
    lua=["return {",f"rate={AUTHOR_RATE},","roles={"]
    ts=np.arange(AUTHOR_RATE+1)/AUTHOR_RATE
    checks=np.arange(VERIFY_RATE+1)/VERIFY_RATE
    for role in ROLES:
        base=source/role
        model=Model(base/"loop.glb")
        shoes={k:np.unique(np.round(v,9),axis=0) for k,v in shoes_for(model).items()}
        sizes=hip_and_legs(model)
        tracks=model.curves("Walk")
        candidate=out/role
        candidate.mkdir()
        initial=[pose_track(model,shoes,t,tracks,sizes) for t in ts]
        reach=np.asarray([item[1] for item in initial])
        seam_distance=np.minimum(ts,1-ts)
        seam_set=seam_distance<=HIP_SEAM_FADE
        seam_peak=reach[seam_set].max()
        poses=[]
        shifts=[]
        maximum=0.0
        for i,t in enumerate(ts):
            if not seam_set[i]:
                pose,shift,angle=initial[i]
            else:
                blend=smoothstep((seam_distance[i]-HIP_SEAM_HOLD)/(HIP_SEAM_FADE-HIP_SEAM_HOLD))
                minimum_shift=seam_peak+(reach[i]-seam_peak)*blend
                pose,shift,angle=pose_track(model,shoes,t,tracks,sizes,float(minimum_shift))
            poses.append(pose)
            shifts.append(shift)
            maximum=max(maximum,angle)
        values={name:np.asarray([sample[name] for sample in poses]) for name in poses[0]}
        for name,keyframes in values.items():
            assert np.max(abs(keyframes[0]-keyframes[-1]))<1e-7,name
            keyframes[-1]=keyframes[0]
        glb=candidate/"moving-contact.glb"
        editor=candidate/"model.bbmodel"
        glb_candidate(model,pack,ts,values,glb)
        editor_candidate(base/"model.bbmodel",editor,role,ts,values,model)
        revised=Model(glb)
        revised_tracks=revised.curves("Walk")
        before,after=positions(model,shoes,tracks,ts),positions(revised,shoes,revised_tracks,ts)
        _,profile=moving_stats(before,after,ts)
        track=np.interp(checks,ts,profile)
        before,after=positions(model,shoes,tracks,checks),positions(revised,shoes,revised_tracks,checks)
        record,_=moving_stats(before,after,checks,track)
        assert record["candidate_intended_foot_max_lift"]<.00015,(role,record)
        assert record["candidate_lowest_sole_y"]>-.00030,(role,record)
        seam_before,seam_after=seam_jump(model,tracks),seam_jump(revised,revised_tracks)
        assert abs(seam_before-seam_after)<1e-5, (role,seam_before,seam_after)
        record.update(max_downward_hip_shift=max(shifts)*SCALE,
                      hip_60hz_seam_jump_before_after=[seam_before,seam_after],
                      max_local_leg_angle_change_degrees=math.degrees(maximum),
                      source_sha256=sha(base/"loop.glb"),candidate_sha256=sha(glb),editor_sha256=sha(editor),
                      phase_speed_range_scene_units_per_s=[float(np.diff(profile).min()*AUTHOR_RATE),
                                                           float(np.diff(profile).max()*AUTHOR_RATE)])
        result[role]=record
        row=",".join(f"{v:.10f}" for v in profile)
        lua.append(f'["{role}"]={{distance={profile[-1]:.10f},walk={{{row}}}}},')
        print(role,record)
    lua.extend(("}","}"))
    (out/"travel-profile.lua").write_text("\n".join(lua)+"\n",encoding="utf-8")
    (out/"CONTACT_TRAVEL.json").write_text(json.dumps({"author_hz":AUTHOR_RATE,"verify_hz":VERIFY_RATE,
        "source":"loop-v03","swing_clearance_peak_scene_units":LIFT,"fade_seconds":FADE,
        "stance":"right first half, left second half","roles":result},indent=2)+"\n",encoding="utf-8")


if __name__=="__main__":
    p=argparse.ArgumentParser()
    p.add_argument("repo",type=Path)
    p.add_argument("output",type=Path)
    args=p.parse_args()
    main(args.repo,args.output)
