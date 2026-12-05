"""Author a first step from rest to the existing Walk splice at phase zero."""
import argparse
from copy import deepcopy
from hashlib import sha256
import json
from math import acos, atan2, cos, pi, sin, sqrt
from pathlib import Path
import runpy
from uuid import NAMESPACE_URL, uuid5

import numpy as np

CLIP = "Walk_Start_DRAFT"
STEPS = 64
DURATION = .64
SCALE = 1 / 33.585
ROTATIONS = ("UpperArmL", "UpperArmR", "ForearmL", "ForearmR",
             "SkirtL", "SkirtR", "Chest", "Head")


def intended_support_vertices(model, a, rest, destination):
    attributes = model.doc["meshes"][0]["primitives"][0]["attributes"]
    vertices = model.acc(attributes["POSITION"])
    joints = model.acc(attributes["JOINTS_0"])[:,0]
    bind = model.acc(model.doc["skins"][0]["inverseBindMatrices"]).reshape(-1,4,4).transpose(0,2,1)
    supports = {}
    for side in "LR":
        idx = model.ids["Foot"+side]
        points = vertices[joints==idx]
        local = (np.column_stack((points,np.ones(len(points)))) @ bind[idx].T)[:,:3] * 16
        pitch = float(np.deg2rad(a["euler"](destination[idx][:3,:3])[0]))
        support = local[(local @ a["axis_x"](pitch).T)[:,1].argmin()]
        end = destination[idx][:3,3] * 16
        origin = rest[idx][:3,3] * 16
        supports[side] = (local, support, pitch, end, origin)
    return supports


def cubic_at_end(u, endpoint, derivative):
    return endpoint*u*u*(3-2*u)+derivative*u*u*(u-1)


def desired_feet(t, root, from_support, a, distance, slopes):
    result = {}
    for side, (local, support, end_pitch, end_ankle, origin) in from_support.items():
        # Right shoe takes the first step. Left heel rolls up on its existing toe.
        begin = .54 if side == "L" else .30
        pointing = max(0., (t-begin)/(1-begin))
        pitch = cubic_at_end(pointing,end_pitch,slopes[side]["pitch"]*(1-begin)*DURATION)
        roll = a["axis_x"](pitch) @ support
        start_contact = (origin + support)[2]
        final_contact = (end_ankle + a["axis_x"](end_pitch) @ support)[2] - distance
        flight = max(0., min(1., (t-.10)/.76))
        if side == "L":
            swing = max(0., (t-.88)/.12)
            contact_change = final_contact-start_contact
            exponent = max(1.,slopes[side]["contact_z"]*.12*DURATION/contact_change)
            travel = swing**exponent
        else:
            travel = a["smooth"](flight)
        contact = start_contact + (final_contact-start_contact)*travel
        z = contact + root - roll[2]
        if side == "R":
            height = sin(pi*flight)**2 * 1.36
        else:
            end_height = (local @ a["axis_x"](end_pitch).T)[:,1].min()+end_ankle[1]
            height = cubic_at_end(swing,end_height,slopes[side]["floor"]*.12*DURATION)
        y = height - float((local @ a["axis_x"](pitch).T)[:,1].min())
        result[side] = (float(y), float(z), pitch)
    return result


def fit_legs(model, a, rest, destination, support, t, root, distance, slopes):
    hip0 = a["local_matrix"](model, rest, "Hips")[:3,3] * 16
    hip1 = a["local_matrix"](model, destination, "Hips")[:3,3] * 16
    hip = hip0+(hip1-hip0)*a["smooth"](t)
    specs = desired_feet(t, root, support, a, distance, slopes)
    lengths = {}
    heights = []
    for side,(y,z,_) in specs.items():
        upper = -model.nodes[model.ids["Shin"+side]]["translation"][1]*16
        lower = -model.nodes[model.ids["Foot"+side]]["translation"][1]*16
        offset = -model.nodes[model.ids["Thigh"+side]]["translation"][1]*16
        reach = (upper+lower)**2 - z*z
        assert reach > 0, (side,y,z,t)
        heights.append(y+offset+sqrt(reach))
        lengths[side] = (upper,lower,offset)
    hip[1]=min(hip[1], *heights)
    spec = {"Hips":{"position":hip-hip0}}
    for side,(y,z,pitch) in specs.items():
        upper,lower,offset = lengths[side]
        dy = y-(hip[1]-offset)
        shin = -acos(float(np.clip((dy*dy+z*z-upper*upper-lower*lower)/(2*upper*lower),-1,1)))
        thigh = atan2(-z,-dy)-atan2(lower*sin(shin),upper+lower*cos(shin))
        for joint,value in zip(("Thigh","Shin","Foot"),(thigh,shin,pitch-thigh-shin)):
            name=joint+side
            spec[name]={"rotation":[float(np.rad2deg(value)),0,0]}
    if t in (0,1):
        pose=rest if t==0 else destination
        for name in list(spec.keys())[1:]:
            spec[name]["rotation"]=a["euler"](a["local_matrix"](model,pose,name)[:3,:3]).tolist()
        spec["Hips"]["position"]=(hip0 if t==0 else hip1)-hip0
    return spec


def author(args):
    previous = args.asset/"appearance-v30-review"
    h = runpy.run_path(str(args.asset/"appearance-v14-review/fit-coat-motion.py"))
    a = runpy.run_path(str(previous/"author-stops.py"))
    model = h["Model"](previous/"character.glb")
    source = json.loads((previous/"model.bbmodel").read_bytes())
    idle = model.world(model.curves("Idle"),0.)
    walk = model.curves("Walk")
    frame = model.world(walk,0.)
    foot = intended_support_vertices(model,a,idle,frame)
    _,left_site,left_pitch,left_end,left_origin = foot["L"]
    distance = float((left_end+a["axis_x"](left_pitch)@left_site-left_origin-left_site)[2]+1.45)
    tick=.0005
    w2=model.world(walk,tick)
    _,right_site,_,_,_=foot["R"]
    r = model.ids["FootR"]
    right0=(frame[r][:3,3]*16+frame[r][:3,:3]@right_site)[2]
    right1=(w2[r][:3,3]*16+w2[r][:3,:3]@right_site)[2]
    rate=float((right1-right0)/tick)
    slopes={}
    for side,(local,pivot,pitch,_,_) in foot.items():
        joint=model.ids["Foot"+side]
        this,next_=frame[joint],w2[joint]
        old_contact=(this[:3,3]*16+this[:3,:3]@pivot)[2]
        new_contact=(next_[:3,3]*16+next_[:3,:3]@pivot)[2]
        old_floor=((local @ this[:3,:3].T)[:,1]+16*this[1,3]).min()
        new_floor=((local @ next_[:3,:3].T)[:,1]+16*next_[1,3]).min()
        slopes[side]={
             "contact_z":float((new_contact-old_contact)/tick-rate),
             "floor":float((new_floor-old_floor)/tick),
             "pitch":float((np.deg2rad(a["euler"](next_[:3,:3])[0])-pitch)/tick)
        }
    exponent=rate*DURATION/distance
    assert 1.05 < exponent < 3.5,(exponent,rate)
    angles = {name:tuple(a["euler"](a["local_matrix"](model,w,name)[:3,:3]) for w in (idle,frame))
              for name in ROTATIONS}
    existing,=(c for c in source["animations"] if c["name"]=="Walk")
    track=deepcopy(existing)
    track.update(name=CLIP,length=DURATION,loop="once",uuid=str(uuid5(NAMESPACE_URL,"yongchang/enm004/v31/first-step")))
    named={item["name"]:uid for uid,item in track["animators"].items()}
    for item in track["animators"].values():
        item.pop("keyframes",None)
    for i in range(STEPS+1):
        u=i/STEPS
        spec=fit_legs(model,a,idle,frame,foot,u,distance*u**exponent,distance,slopes)
        for name,(start,finish) in angles.items():
            blend = a["smooth"](u)
            spec[name]={"rotation":start+(finish-start)*blend}
        for name,fields in spec.items():
            keys = track["animators"][named[name]].setdefault("keyframes",[])
            for mode, values in fields.items():
                keys.append(a["key"](CLIP,name,mode,i,u*DURATION,values))
    source["animations"].append(track)
    with args.output.open("x",encoding="utf-8") as f:
        json.dump(source,f,ensure_ascii=False,separators=(",",":"))
    config={
        "clip": CLIP, "duration": DURATION, "destination_walk_phase": 0.0, "first_step_foot": "R",
        "baseline_glb_sha256":sha256((previous/"character.glb").read_bytes()).hexdigest(),
        "root_travel_bb":distance, "root_travel_dora": distance*SCALE,
        "root_positive_forward":"Model3D rotation 180 degrees from source -Z",
        "root_exponent":exponent, "end_speed_dora_per_second":rate*SCALE,
        "walk_entry_slopes":slopes,
        "right_landing_clip_fraction":.86,"left_release_clip_fraction":.88,
        "fixed_contact_points_bb_local":{side:spec[1].tolist() for side,spec in foot.items()},
        "notes":"Separate proposed presentation root curve; the exported animation stays in place."
    }
    args.recipe.write_text(json.dumps(config,indent=2)+"\n",encoding="utf-8")
    print(json.dumps(config,indent=2))


if __name__ == "__main__":
    cli=argparse.ArgumentParser()
    for name in ("asset","output","recipe"):
        cli.add_argument(name,type=Path)
    author(cli.parse_args())
