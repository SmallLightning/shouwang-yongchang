"""Read actual Dora timestamps, reconstruct the same GLB, and make a frame board."""
from hashlib import sha256
import json
from math import dist
from pathlib import Path
import re
import runpy
import sys

import numpy as np
from PIL import Image,ImageDraw,ImageFont

POSE=re.compile(r"\[START\] POSE (\S+) (\S+) ([\d.]+) ([\d.]+)")
FRAME=re.compile(r"\[START\] FRAME (\S+)\.png elapsed=([\d.]+) root=([\d.]+) 720x576")
SCALE=16/33.585
FEET=("FootL","FootR")


def read_samples(path):
    text=path.read_text(encoding="utf-8-sig")
    assert "[START] DONE 5" in text and "[error]" not in text
    jobs={}
    for case,step,elapsed,root in POSE.findall(text):
        jobs.setdefault(case,{})[step]=(float(elapsed),float(root))
    assert jobs.keys()=={"HARD_CUT","NEUTRAL_START","SIDE_TRAVEL","GAME_TRAVEL","UNCAPTURED"}
    for name,t,z in FRAME.findall(text):
        case, key = next((j,name[len(j)+1:]) for j in jobs if name.startswith(j+"_"))
        assert (float(t),float(z))==jobs[case][key]
    return jobs


def pose(model, recipe, record, label):
    t, root=record
    name="Idle" if label=="IDLE_BEFORE" else "Walk" if label=="WALK_FIRST" else recipe["clip"]
    value=model.world(model.curves(name),t)
    def point(x):
        x=SCALE*x.copy()
        return [-x[0],x[1],root-x[2]]
    return {key:point(value[model.ids[key]][:3,3]) for key in model.ids if model.ids[key] in model.doc["skins"][0]["joints"]}


def delta(prior,next_):
    return {"max_foot_dora":max(dist(prior[n],next_[n]) for n in FEET),
            "max_rig_joint_dora":max(dist(prior[n],next_[n]) for n in prior)}


def image_changes(folder,case,stages,lower_leg_crop):
    pixels=[]
    for stage in stages:
        with Image.open(folder/(case+"_"+stage+".png")) as im:
            assert im.size==(720,576)
            pixels.append(np.asarray(im.convert("RGB")))
    a,b=pixels
    payload={"full_rgb_pixels_changed":int(np.any(a!=b,axis=2).sum())}
    if lower_leg_crop is not None:
        x0,y0,x1,y1=lower_leg_crop
        masks=[im[y0:y1,x0:x1].max(axis=2)<120 for im in pixels]
        n=int((masks[0]&masks[1]).sum())
        d=int((masks[0]|masks[1]).sum())
        assert d>100
        payload.update({"lower_leg_dark_mask_intersection":n,"lower_leg_dark_mask_union":d,
                       "lower_leg_dark_mask_iou":n/d})
    return payload


def chart(path,folder):
    rows=(
        ("直接切行走", "HARD_CUT", ("IDLE_BEFORE","WALK_FIRST"), ("待机","行走首帧")),
        ("v31 起步 · 侧视", "SIDE_TRAVEL", ("IDLE_BEFORE","START_FIRST","START_SWING","START_LANDED","WALK_FIRST"),
         ("待机","起步首帧","抬脚","右脚落地","接常速行走")),
        ("v31 起步 · 高位斜视", "GAME_TRAVEL", ("IDLE_BEFORE","START_FIRST","START_SWING","START_LANDED","WALK_FIRST"),
         ("待机","起步首帧","抬脚","右脚落地","接常速行走")),
    )
    board=Image.new("RGB",(1120,918),"#f5f0e6")
    draw=ImageDraw.Draw(board)
    title=ImageFont.truetype("C:/Windows/Fonts/msyh.ttc",27)
    text=ImageFont.truetype("C:/Windows/Fonts/msyh.ttc",17)
    draw.text((24,16),"敌方将领 · Dora 待机起步实拍",font=title,fill="#201b18")
    for i,(name,case,stages,captions) in enumerate(rows):
        y=68+i*276
        draw.text((24,y),name,font=text,fill="#252019")
        for j,(stage,caption) in enumerate(zip(stages,captions)):
            with Image.open(folder/(case+"_"+stage+".png")) as im:
                bounds=(176,86,526,478) if case!="GAME_TRAVEL" else (200,110,525,474)
                cropped=im.crop(bounds).resize((196,220),Image.Resampling.NEAREST)
            x=24+215*j
            board.paste(cropped,(x,y+27))
            draw.text((x,y+249),caption,font=text,fill="#252019")
    board.save(path,quality=94,subsampling=0)


def speed_check(asset, old, tuned, recipe):
    model_class = runpy.run_path(str(asset/"appearance-v14-review/fit-coat-motion.py"))["Model"]
    def estimates(filepath, configuration):
        m=model_class(filepath)
        start=m.curves(configuration["clip"])
        walk=m.curves("Walk")
        duration=configuration["duration"]
        travel=configuration["root_travel_dora"]
        rate=configuration["end_speed_dora_per_second"]
        step=1/60
        def position(track,t,name,root):
            out=m.world(track,t)[m.ids[name]][:3,3]*SCALE
            return np.array([-out[0],out[1],root-out[2]])
        values={}
        for key in ("Hips","FootL","FootR"):
            previous=(position(start,duration,key,travel)-
                      position(start,duration-step,key,travel*((duration-step)/duration)**configuration["root_exponent"]))/step
            next_=(position(walk,step,key,travel+rate*step)-position(walk,0,key,travel))/step
            values[key]={"last_frame_velocity":previous.tolist(),"first_frame_velocity":next_.tolist(),
                         "absolute_forward_velocity_difference":float(abs(previous[2]-next_[2]))}
        return values
    return {
        "sample_seconds":1/60,
        "first_fitted":estimates(old, json.loads((old.parent/"START_RECIPE_V3.json").read_bytes())),
        "retimed":estimates(tuned,recipe),
    }



def main(asset,trial,folder):
    glb=trial/"character.glb"
    log=trial/"DORA_FINAL.txt"
    recipe=json.loads((trial/"START_RECIPE_FINAL.json").read_bytes())
    Model=runpy.run_path(str(asset/"appearance-v14-review/fit-coat-motion.py"))["Model"]
    model=Model(glb)
    input_sha=json.loads((trial/"DORA_FINAL_INPUTS.json").read_text(encoding="utf-8-sig"))
    digest=sha256(glb.read_bytes()).hexdigest()
    assert next(item["sha256"] for item in input_sha if item["file"]=="character.glb")==digest
    jobs=read_samples(log)
    groups={}
    for case,frames in jobs.items():
        if case=="HARD_CUT":
            edges=(("IDLE_BEFORE","WALK_FIRST"),)
        else:
            edges=(("IDLE_BEFORE","START_FIRST"),("START_END","WALK_FIRST"))
        known={k:pose(model,recipe,frames[k],k) for edge in edges for k in edge}
        groups[case]={}
        for before,after in edges:
            vals=delta(known[before],known[after])
            if case!="UNCAPTURED":
                crop=(195,397,515,465) if case!="GAME_TRAVEL" else None
                vals["dora_frame_comparison"]=image_changes(folder,case,(before,after),crop)
            groups[case][before+"__"+after]=vals
    uncaptured=jobs["UNCAPTURED"]
    sim=np.array([value for k,value in uncaptured.items() if k.startswith("SIM_")])
    assert len(sim)>30 and (np.diff(sim,axis=0)>=-1e-7).all()
    assert abs(sim[-1,1]-recipe["root_travel_dora"])<1e-6
    planted=([],[])
    for time,root in sim:
        u=time/recipe["duration"]
        if u>1: break
        world=model.world(model.curves(recipe["clip"]),time)
        for i,name in enumerate(FEET):
            in_contact=u<=recipe["left_release_clip_fraction"] if i==0 else u>=recipe["right_landing_clip_fraction"]
            if in_contact:
                p=np.r_[np.array(recipe["fixed_contact_points_bb_local"][name[-1]])/16,1]
                planted[i].append(root-(world[model.ids[name]] @ p)[2]*SCALE)
    actual_root_drift={k:{"samples":len(v),"contact_point_longitudinal_drift_dora":float(np.ptp(v))}
                      for k,v in zip(FEET,planted)}
    report={"glb_sha256":digest,"dora_log_sha256":sha256(log.read_bytes()).hexdigest(),
            "dora_input_evidence_reconstructed_from_logged_timing_and_Model3D_position_after_native_updates":groups,
            "uncaptured_trial_start_root_position_samples":len(sim),
            "using_actual_root_simulated_contact_drift":actual_root_drift,
            "recorded_timing_and_root":jobs}
    report["sixty_hz_glb_velocity_reconstruction"]=speed_check(asset,trial/"timing-baseline.glb",glb,recipe)
    (trial/"DORA_FINAL_METRICS.json").write_text(json.dumps(report,indent=2)+"\n",encoding="utf-8")
    chart(trial/"START_FINAL_COMPARISON.jpg",folder)
    print(json.dumps({"transitions":groups,"contact":actual_root_drift,"speed_comparison":report["sixty_hz_glb_velocity_reconstruction"]},indent=2))


if __name__=="__main__":
    main(*map(Path,sys.argv[1:]))
