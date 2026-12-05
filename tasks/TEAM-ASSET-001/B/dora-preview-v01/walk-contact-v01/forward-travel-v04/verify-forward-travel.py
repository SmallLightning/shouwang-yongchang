"""Replay native Dora position logs against the actually loaded shoe vertices."""
import hashlib
import json
from pathlib import Path
import re
import runpy
import sys

import numpy as np
from PIL import Image, ImageDraw, ImageFont

ROLES=("3D-SOL-001","3D-SOL-002","3D-SOL-003","3D-ENM-001")
MODES=("BASE","POSE","SYNC")
SHOTS=("FIRST_SWING","FIRST_STANCE","SECOND_SWING","SECOND_STANCE","LOOP_REPEAT")
SCALE=16/33.585
AFFECTED={"Hips","ThighL","ThighR","ShinL","ShinR","FootL","FootR"}


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def canonical(animset):
    return next(c for c in animset["animations"] if c["name"]=="Walk")


def verify_source_equivalence(original,revised,source_editor,target_editor):
    old,new=original.doc,revised.doc
    assert revised.data[:len(original.data)]==original.data
    old_walk,new_walk=canonical(old),canonical(new)
    assert [new["nodes"][c["target"]["node"]]["name"] for c in new_walk["channels"][len(old_walk["channels"]):]]==["FootL","FootR"]
    for channel in old_walk["channels"]:
        node=old["nodes"][channel["target"]["node"]]["name"]
        if node not in AFFECTED:
            index=channel["sampler"]
            assert old_walk["samplers"][index]==new_walk["samplers"][index],node
    restored=json.loads(json.dumps(new))
    canonical(restored).update(old_walk)
    restored["accessors"]=old["accessors"]
    restored["bufferViews"]=old["bufferViews"]
    restored["buffers"][0]["byteLength"]=old["buffers"][0]["byteLength"]
    assert restored==old
    original_editor=json.loads(source_editor.read_bytes())
    editor=json.loads(target_editor.read_bytes())
    pose=canonical(editor)
    base=canonical(original_editor)
    by_name={a["name"]:a for a in pose["animators"].values()}
    for node,paths in revised.curves("Walk").items():
        name=new["nodes"][node]["name"]
        if name not in AFFECTED:
            continue
        kind,=paths.keys()
        t,v=paths[kind]
        keys=by_name[name]["keyframes"]
        assert len(t)==len(keys)==481
        editor_t=np.asarray([k["time"] for k in keys])
        assert np.max(abs(t-editor_t))<4e-8
        xyz=np.asarray([[float(k["data_points"][0][a]) for a in ("x","y","z")] for k in keys])
        if kind=="translation":
            expected=xyz/16+new["nodes"][node]["translation"]
        else:
            assert np.all(xyz[:,1:]==0)
            half=np.deg2rad(xyz[:,0])/2
            zero=np.zeros_like(half)
            expected=np.column_stack((np.sin(half),zero,zero,np.cos(half)))
        assert np.max(abs(expected-v))<2e-7
    for uid,a in list(pose["animators"].items()):
        if a["name"] in AFFECTED:
            if uid in base["animators"]:
                pose["animators"][uid]=base["animators"][uid]
            else:
                del pose["animators"][uid]
    assert editor==original_editor


def native_replay(model,feet,rows):
    curves=model.curves("Walk")
    phases=[row["elapsed"]%1 for row in rows]
    meshes={}
    for index,phase in enumerate(phases):
        position=model.world(curves,phase)
        meshes[index]={side:(points@position[model.ids[side]].T)[:,:3]*SCALE for side,points in feet.items()}
    old_z=rows[0]["z"]
    drift=[]
    scheduled_drift=[]
    non_scheduled=0
    lift=[]
    skips=0
    for i,(left,right) in enumerate(zip(rows,rows[1:])):
        assert right["z"]+1e-7>=left["z"]
        assert right["elapsed"]>left["elapsed"]
        if int(left["elapsed"]*2)!=int(right["elapsed"]*2):
            skips+=1
            continue
        scheduled="FootR" if phases[i]<.5 else "FootL"
        levels={side:meshes[i][side][:,1].min() for side in feet}
        support=scheduled
        if abs(levels["FootL"]-levels["FootR"])>.00030:
            support=min(levels,key=levels.get)
        if support!=scheduled:
            non_scheduled+=1

        def slip(side):
            before=meshes[i][side]
            after=meshes[i+1][side]
            vertices=(before+after)*.5
            selected=int(vertices[:,1].argmin())
            return (right["z"]-left["z"])-(after[selected,2]-before[selected,2])

        drift.append(slip(support))
        scheduled_drift.append(slip(scheduled))
        before=meshes[i][support]
        after=meshes[i+1][support]
        lift.append(float(max(before[:,1].min(),after[:,1].min())))
    return {"intervals":len(drift),"handoff_intervals_omitted":skips,"native_travel_delta":rows[-1]["z"]-old_z,
            "sagittal_abs_slip":float(np.abs(drift).sum()),"stance_max_height":max(lift),
            "non_scheduled_foot_intervals":non_scheduled,
            "scheduled_foot_abs_slip":float(np.abs(scheduled_drift).sum())}


def board(images,path):
    font_path="C:/Windows/Fonts/msyh.ttc"
    title=ImageFont.truetype(font_path,27)
    text=ImageFont.truetype(font_path,19)
    paper="#f8f5ee"
    ink="#20241e"
    canvas=Image.new("RGB",(1275,660),paper)
    draw=ImageDraw.Draw(canvas)
    draw.text((25,14),"四个 B 包角色 · Dora 向前移动试景",font=title,fill=ink)
    centers=(222,638,1054)
    for x,label in zip(centers,("v03 · 等速","v04 · 等速","v04 · 随步态推进")):
        draw.text((x,67),label,font=text,fill=ink,anchor="mt")
    top=99
    for shot,label in (("FIRST_SWING","第一步摆动"),("SECOND_SWING","第二步摆动"),("LOOP_REPEAT","下一循环摆动")):
        draw.text((20,top),label,font=text,fill=ink)
        for x,col in zip(centers,MODES):
            frame=images[f"{shot}_{col}"].crop((0,237,1152,570))
            frame.thumbnail((400,149),Image.Resampling.LANCZOS)
            canvas.paste(frame,(x-frame.width//2,top+26))
        top+=181
    canvas.save(path/"FORWARD_TRAVEL_DORA.png")


def main(repo,folder):
    kit=repo/"asset_records/models/3D-ENM-004_v01"
    Model=runpy.run_path(str(kit/"appearance-v14-review/fit-coat-motion.py"))["Model"]
    shoe_vertices=runpy.run_path(str(kit/"locomotion-v32-review/build-profile.py"))["shoe_vertices"]
    source=folder.parent/"loop-v03/candidates"
    source_checks=json.loads((folder/"CONTACT_TRAVEL.json").read_bytes())["roles"]
    log=(folder/"DORA_FORWARD_TRAVEL.txt").read_text(encoding="utf8")
    version,=re.findall(r"\[TRAVEL\] BOOT (\S+)",log)
    logged,=map(int,re.findall(r"\[TRAVEL\] DONE (\d+) 15",log))
    phases={}
    for frame,role,mode,t,x,z,yaw in re.findall(r"\[TRAVEL\] PATH (\d+) (\S+) (\S+) (\S+) (\S+) (\S+) (\S+)",log):
        assert float(yaw)==180
        phases.setdefault((role,mode),[]).append({"frame":int(frame),"elapsed":float(t),"x":float(x),"z":float(z)})
    assert len(phases)==12
    images={}
    capture_data={}
    for name,clock,w,h,frame,phase in re.findall(r"\[TRAVEL\] FRAME (\S+) (\S+) (\d+)x(\d+) path=(\d+) elapsed=(\S+)",log):
        file=folder/"frames"/(name+".png")
        with Image.open(file) as pixels:
            assert pixels.size==(int(w),int(h))==(1152,648)
            images[name]=pixels.convert("RGB")
        capture_data[name]={"clock":float(clock),"tick":int(frame),"sample_elapsed":float(phase),"sha256":sha(file)}
    assert len(images)==15
    for shot in SHOTS:
        assert len({capture_data[f"{shot}_{mode}"]["tick"] for mode in MODES})==1
    results={}
    for role in ROLES:
        original=source/role/"loop.glb"
        candidate=folder/"candidates"/role/"moving-contact.glb"
        editor=folder/"candidates"/role/"model.bbmodel"
        reference=source_checks[role]
        assert sha(original)==reference["source_sha256"] and sha(candidate)==reference["candidate_sha256"]
        assert sha(editor)==reference["editor_sha256"]
        old,new=Model(original),Model(candidate)
        verify_source_equivalence(old,new,source/role/"model.bbmodel",editor)
        feet={k:np.unique(np.round(v,9),axis=0) for k,v in shoe_vertices(old).items()}
        assert [row["elapsed"] for row in phases[(role,"BASE")]]==[row["elapsed"] for row in phases[(role,"SYNC")]]
        role_result={}
        for mode in MODES:
            rows=phases[(role,mode)]
            assert len(rows)==logged and [r["frame"] for r in rows]==list(range(1,logged+1))
            assert len({r["x"] for r in rows})==1
            if mode=="BASE" or mode=="POSE":
                assert all(abs(row["z"]-row["elapsed"]*reference["comparable_forward_distance"])<2e-7 for row in rows)
            role_result[mode]=native_replay(old if mode=="BASE" else new,feet,rows)
        assert role_result["SYNC"]["sagittal_abs_slip"]<role_result["POSE"]["sagittal_abs_slip"]
        assert role_result["POSE"]["sagittal_abs_slip"]<role_result["BASE"]["sagittal_abs_slip"]
        results[role]=role_result
        print(role,{mode:role_result[mode]["sagittal_abs_slip"] for mode in MODES})
    board(images,folder)
    (folder/"DORA_FORWARD_TRAVEL.json").write_text(json.dumps({"engine":version,"native_ticks":logged,
                "renders":capture_data,"results":results},indent=2)+"\n",encoding="utf8")


if __name__=="__main__":
    main(*map(Path,sys.argv[1:]))
