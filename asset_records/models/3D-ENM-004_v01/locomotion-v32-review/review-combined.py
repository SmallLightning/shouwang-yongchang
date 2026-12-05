"""Review the continuous Dora trials using the exact GLB loaded by the host."""
from collections import defaultdict
from hashlib import sha256
import json
from pathlib import Path
import re
import runpy
import sys

import numpy as np
from PIL import Image, ImageDraw, ImageFont

SCALE = 16 / 33.585
SAMPLE = re.compile(r"\[MOVE\] SAMPLE (\w+) (\d+) ([\d.]+) (\w+) (\w+) ([\d.]+) ([\d.]+) ([\d.]+)")
EVENT = re.compile(r"\[MOVE\] EVENT (\w+) (\w+) ([\d.]+) (\w+) (\w+) ([\d.]+) (-?[\d.]+)")
PASS = re.compile(r"\[MOVE\] PASS (\w+) (\d+) (\d+) (\d+) ([\d.]+)")
FRAME = re.compile(r"\[MOVE\] FRAME (\w+.png) 960x540")
FEET = ("FootR", "FootL")


def draw_board(output, folder):
    picture=Image.new("RGB",(1240,490),"#f5f0e6")
    draw=ImageDraw.Draw(picture)
    font="C:/Windows/Fonts/msyh.ttc"
    title=ImageFont.truetype(font,28)
    label=ImageFont.truetype(font,17)
    draw.text((29,15),"敌方将领 · Dora 起停联动试景",fill="#211b17",font=title)
    rows=(
        ("按下移动、松键、收步", "NORMAL_A", ("Idle1","Start1","Walk1","Stop1","Idle2"),
         ("初始待机","起步","行走","收步","最后待机")),
        ("收步时重新按下，收完再起步", "PRESS_IN_STOP", ("Start1","Walk1","Stop1","Start2","Idle2"),
         ("第一次起步","行走","第一段收步","第二次起步","最后待机"))
    )
    for i,(heading,case,shot_tags,captions) in enumerate(rows):
        y=65+i*206
        draw.text((29,y),heading,fill="#211b17",font=label)
        for j,(tag,caption) in enumerate(zip(shot_tags,captions)):
            x=29+j*242
            with Image.open(folder/f"{case}_{tag}.png") as pic:
                pic=pic.crop((258,118,765,393)).resize((224,122),Image.Resampling.NEAREST)
            picture.paste(pic,(x,y+26))
            draw.text((x,y+152),caption,fill="#211b17",font=label)
    picture.save(output,quality=94,subsampling=0)


def read_logs(log, folder):
    text=log.read_text(encoding="utf-8-sig")
    assert "[MOVE] DONE 7" in text and "[error]" not in text
    results={case:{"starts":int(a),"stops":int(b),"cancellations":int(c),"final_z":float(z)}
             for case,a,b,c,z in PASS.findall(text)}
    assert len(results)==7
    traces=defaultdict(list)
    for case,k,t,state,clip,elapsed,z,speed in SAMPLE.findall(text):
        assert int(k)==len(traces[case])+1
        traces[case].append((float(t),state,clip,float(elapsed),float(z),float(speed)))
    events=defaultdict(list)
    for case,kind,t,state,tag,z,parameter in EVENT.findall(text):
        events[case].append({"kind":kind,"time":float(t),"state":state,"tag":tag,
                             "z":float(z),"parameter":float(parameter)})
    assert traces.keys()==results.keys()==events.keys()
    matching=FRAME.findall(text)
    assert len(matching)==len(set(matching))
    assert set(matching)=={p.name for p in folder.glob("*.png")}
    for name in matching:
        with Image.open(folder/name) as im:
            assert im.size==(960,540)
            im.verify()
    return results,traces,events


def analyze_contacts(model, shoes, rows, constant_speed):
    values={name:[] for name in ("walk_slip","constant_speed_walk_slip","stop_slip","lower_sole_height")}
    tracks={name:model.curves(name) for name in {row[2] for row in rows}}
    length={name:float(max(t[-1] for group in track.values() for t,_ in group.values())) for name,track in tracks.items()}
    previous=None
    for row in rows:
        clock,state,clip,time,root,_=row
        elapsed=time%length[clip] if state in ("Walk","Idle") else min(time,length[clip])
        world=model.world(tracks[clip],elapsed)
        current={name:shoes[name] @ world[model.ids[name]].T * SCALE for name in FEET}
        values["lower_sole_height"].append(min(x[:,1].min() for x in current.values()))
        if previous and previous[0][2]==clip and state in ("Walk","Stop"):
            prev,shoe_pose=previous
            from_time=prev[3]
            if not 0 < time-from_time < .10:
                previous=(row,current)
                continue
            if state=="Walk" and int(from_time*2)!=int(time*2):
                previous=(row,current)
                continue
            near={name:(current[name]+shoe_pose[name])*.5 for name in FEET}
            chosen=FEET[int(time*2)%2] if state=="Walk" else min(FEET,key=lambda name:near[name][:,1].min())
            point=near[chosen][:,1].argmin()
            sole_delta=current[chosen][point,2]-shoe_pose[chosen][point,2]
            move_delta=root-prev[4]
            if state=="Walk":
                values["walk_slip"].append(abs(move_delta-sole_delta))
                values["constant_speed_walk_slip"].append(abs(constant_speed*(time-from_time)-sole_delta))
            else:
                values["stop_slip"].append(abs(move_delta-sole_delta))
        previous=(row,current)
    return {k:{"samples":len(v),"total":float(sum(v)),"maximum":float(max(v)),"minimum":float(min(v))}
            for k,v in values.items()}


def main(asset, folder, build):
    profile=json.loads((build/"ROOT_PROFILE.json").read_bytes())
    glb=asset/"appearance-v31-review/character.glb"
    digest=sha256(glb.read_bytes()).hexdigest()
    loaded=json.loads((build/"DORA_FINAL_INPUTS.json").read_bytes())
    assert next(p["sha256"] for p in loaded if p["file"]=="character.glb")==digest==profile["glb_sha256"]
    script=runpy.run_path(str(build/"build-profile.py"))
    m=runpy.run_path(str(asset/"appearance-v14-review/fit-coat-motion.py"))["Model"](glb)
    feet=script["shoe_vertices"](m)
    log=build/"DORA_FINAL.txt"
    results,traces,events=read_logs(log,folder)
    expect={"NORMAL_A":(1,1,0),"NORMAL_B":(1,1,0),"EARLY_RELEASE":(1,1,0),"CANCEL_PENDING":(1,1,1),
            "PRESS_IN_STOP":(2,2,0),"TAP_IN_STOP":(1,1,0),"CROSS_WRAP":(1,1,0)}
    assert results.keys()==expect.keys()
    for case, report in results.items():
        assert tuple(report.get(k) for k in ("starts","stops","cancellations"))==expect[case]
        trace=traces[case]
        delta=np.diff([row[4] for row in trace])
        assert delta.min()>=-1e-7
        assert abs(trace[-1][4]-report["final_z"])<1e-7
        report["maximum_root_increment_dora"]=float(delta.max())
        report["steps"]=len(trace)
        report["contact_reconstruction"]=analyze_contacts(m,feet,trace,profile["walk_distance_per_cycle"])
        report["events"]=events[case]
        report["stop_phase_error_seconds"]=[event["parameter"] for event in events[case] if event["kind"]=="STATE" and event["state"]=="Stop"]
    report={"glb_sha256":digest,"dora_log_sha256":sha256(log.read_bytes()).hexdigest(),
            "contact_basis":"Adjacent real host z/dt readbacks with foot vertices reconstructed from the exact loaded GLB; stance shoe from authored phase or lowest stop sole. No engine collision.",
            "cases":results}
    (build/"COMBINED_METRICS.json").write_text(json.dumps(report,indent=2)+"\n",encoding="utf-8")
    draw_board(build/"LOCOMOTION_COMPARISON.jpg",folder)
    for name, row in results.items():
        c=row["contact_reconstruction"]
        print(name,row["steps"],row["final_z"],row["stop_phase_error_seconds"],
              *(round(c[key]["total"],5) for key in ("walk_slip","constant_speed_walk_slip","stop_slip")))


if __name__=="__main__":
    main(*map(Path,sys.argv[1:]))
