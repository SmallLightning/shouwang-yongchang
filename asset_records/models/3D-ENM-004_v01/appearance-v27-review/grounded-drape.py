"""Author a grounded DeepBend and fit stiff skirt panels around its legs."""

import argparse
from itertools import product
import json
from math import asin, cos, pi, radians, sin
from pathlib import Path
import runpy
from uuid import NAMESPACE_URL, uuid5

import numpy as np

BONE_NAMES=("ThighL","ThighR","ShinL","ShinR","FootL","FootR")
CLIP="DeepBend"
SKIRTS=("SkirtL","SkirtR")
MAX_THIGH=34.0
KEY_RATE=120
SKIRT_RATE=30
TARGET_GAP=0.15


def turnaround(t):
    return sin(pi*t)**2


def source_peak(at, thigh_length, shin_length):
    thigh=radians(MAX_THIGH)*turnaround(at)
    shin_world=-asin(thigh_length*sin(thigh)/shin_length)
    hip=thigh_length*(cos(thigh)-1)+shin_length*(cos(shin_world)-1)
    return np.rad2deg([thigh,shin_world-thigh,-shin_world]),hip


def quaternions_x(angles):
    half=np.deg2rad(angles)*0.5
    zero=np.zeros_like(half)
    return np.column_stack((np.sin(half),zero,zero,np.cos(half)))


def build_body(tuning, lengths):
    model=tuning.model
    curves=tuning.curves
    times=np.arange(KEY_RATE+1)/KEY_RATE
    measurements=[source_peak(t,*lengths) for t in times]
    angles=np.stack([values for values,_ in measurements])
    offsets=np.asarray([offset for _,offset in measurements])
    for index,pair in enumerate((("ThighL","ThighR"),("ShinL","ShinR"),("FootL","FootR"))):
        qs=quaternions_x(angles[:,index])
        for joint in pair:
            curves.setdefault(model.ids[joint],{})["rotation"]=(times,qs)
    hip=model.ids["Hips"]
    positions=np.tile(model.nodes[hip]["translation"],(len(times),1))
    positions[:,1]+=offsets/16
    curves.setdefault(hip,{})["translation"]=(times,positions)
    return times,angles,offsets


def shortlist(tuning,name,time):
    base=tuning.at(name,time)
    shape=turnaround(time)
    signed_y=1 if name=="SkirtL" else -1
    angles=list(product((22,28,34,40,46,52,58), (0,8,16,24), (0,8,16,24,32)))
    triplets=np.asarray(angles)*np.asarray([1,signed_y,-signed_y])*shape
    tweaks=np.asarray([(0.,0.,0.),(-.19*signed_y,.05,-.16),(-.28*signed_y,.08,0.),
                       (0,.12,-.18),(-.18*signed_y,.08,.18)])*shape
    grid_angles=np.repeat(triplets,len(tweaks),axis=0)
    grid_shift=np.tile(tweaks,(len(triplets),1))
    choices=np.column_stack((grid_angles,grid_shift))
    results=tuning.metrics(name,time,grid_angles,grid_shift)
    feasible=np.flatnonzero(results[:,0]>=TARGET_GAP)
    if len(feasible)==0:
        return None, None, float(results[:,0].max())
    impact = (results[:,1]+8*results[:,2]+.009*(grid_angles[:,1]**2+grid_angles[:,2]**2)
              +8*np.linalg.norm(grid_shift,axis=1) + .001*np.sum((grid_angles-base)**2,axis=1))
    if time == 0:
        return choices[feasible[:1]],impact[feasible[:1]],float(results[feasible[0],0])
    selected=feasible[np.argsort(impact[feasible])[:36]]
    return choices[selected],impact[selected],float(results[selected[0],0])


def stable_path(tuning,joint,half_times):
    variants,weights=[],[]
    for time in half_times:
        opts,cost,edge=shortlist(tuning,joint,time)
        if opts is None:
            raise RuntimeError((joint,time,"no pose for target gap",edge))
        variants.append(opts)
        weights.append(cost)
    trace=[]
    cost=weights[0]
    for previous,next_pose,local in zip(variants,variants[1:],weights[1:]):
        diff=previous[None,:,:]-next_pose[:,None,:]
        cost_by_pair=cost[None,:] + .40*np.sum(diff[:,:,:3]**2,axis=2) + 22*np.sum(diff[:,:,3:]**2,axis=2)
        best=cost_by_pair.argmin(axis=1)
        trace.append(best)
        cost=local+cost_by_pair[np.arange(len(best)),best]
    picked=[int(cost.argmin())]
    for back in reversed(trace):
        picked.append(int(back[picked[-1]]))
    trimmed=np.stack([options[index] for options,index in zip(variants,reversed(picked))])
    return np.concatenate((trimmed, trimmed[-2::-1]))


def position_in_source(source_animator,times):
    current=[k for k in source_animator.get("keyframes",[]) if k["channel"]=="position"]
    if not current:
        return np.zeros((len(times),3))
    fit=[k["time"] for k in current]
    return np.column_stack([np.interp(times,fit,[float(k["data_points"][0][axis]) for k in current])
                            for axis in "xyz"])


def keys(name,field,times,values):
    return [{
        "channel":field,"time":round(float(time),9),"interpolation":"linear",
        "uuid":str(uuid5(NAMESPACE_URL,f"yongchang/enm004/v27/deepbend/{name}/{field}/{index}")),
        "data_points":[{axis:str(round(float(value),8)) for axis,value in zip("xyz",point)}],
    } for index,(time,point) in enumerate(zip(times,values))]


def main():
    parser=argparse.ArgumentParser()
    for field in ("asset","search_library","output","evidence"):
        parser.add_argument(field,type=Path)
    args=parser.parse_args()
    ref=runpy.run_path(str(args.search_library))["Drapery"](args.asset)
    model=ref.model
    def link(name):
        vector=model.nodes[model.ids[name]]["translation"]
        assert abs(vector[0])<1e-8 and abs(vector[2])<1e-8
        return -16*vector[1]
    lengths=(link("ShinL"),link("FootL"))
    assert lengths==(link("ShinR"),link("FootR"))
    body_times, rotations, offset=build_body(ref,lengths)
    clip,=(clip for clip in ref.source["animations"] if clip["name"]==CLIP)
    tracks={a["name"]:a for a in clip["animators"].values()}
    # X is the common local bend axis for all six leg joints.
    for index,pair in enumerate((("ThighL","ThighR"),("ShinL","ShinR"),("FootL","FootR"))):
        angles=np.column_stack((rotations[:,index],np.zeros((len(body_times),2))))
        for joint in pair:
            tracks[joint]["keyframes"]=keys(joint,"rotation",body_times,angles)
    tracks["Hips"]["keyframes"]=keys("Hips","position",body_times,
                                      np.column_stack((np.zeros_like(offset),offset,np.zeros_like(offset))))
    cloth_times=np.arange(SKIRT_RATE+1)/SKIRT_RATE
    rows={}
    for joint in SKIRTS:
        route=stable_path(ref,joint,cloth_times[:SKIRT_RATE//2+1])
        shift=position_in_source(tracks[joint],cloth_times)+route[:,3:]
        fit=ref.metrics(joint,.5,route[SKIRT_RATE//2:SKIRT_RATE//2+1,:3],route[SKIRT_RATE//2:SKIRT_RATE//2+1,3:])
        tracks[joint]["keyframes"]=(keys(joint,"rotation",cloth_times,route[:,:3])
                                    +keys(joint,"position",cloth_times,shift))
        rows[joint]={"rotation_deg_at_peak":route[SKIRT_RATE//2,:3].tolist(),
                     "pose_minimum_gap_tilt_fore":fit[0].tolist(),
                     "rotation_keys":len(cloth_times),"position_keys":len(cloth_times)}
        print(joint,rows[joint],flush=True)
    with args.output.open("x",encoding="utf-8") as file:
        json.dump(ref.source,file,ensure_ascii=False,separators=(",",":"))
    proof={"leg_lengths_bb":lengths,"peak_thigh_shin_foot_degrees":rotations[KEY_RATE//2].tolist(),
           "peak_hip_drop_bb":float(offset[KEY_RATE//2]),"source_pose_keys_per_curve":len(body_times),
           "skirt":rows,"pose_only_target_gap_bb":TARGET_GAP}
    args.evidence.write_text(json.dumps(proof,indent=2)+"\n",encoding="utf-8")


if __name__=="__main__":
    main()
