"""Cross-check Dora source splices, regressions, response distances and screenshots."""
import hashlib
import json
from pathlib import Path
import re
import runpy
import sys

from PIL import Image,ImageDraw,ImageFont

EV = re.compile(r"\[MOVE\] EVENT (\w+) (\w+) ([\d.]+) (\w+) (\w+) ([\d.]+) (-?[\d.]+)")
SAMPLE = re.compile(r"\[MOVE\] SAMPLE (\w+) (\d+) ([\d.]+) (\w+) (\w+) ([\d.]+) ([\d.]+) ([\d.]+)")
PASS = re.compile(r"\[MOVE\] PASS (\w+) (\d+) (\d+) (\d+) (\d+) ([\d.]+)")
FRAMES = re.compile(r"\[MOVE\] FRAME (\S+\.png) 960x540")

def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()

def stats(events, milestone):
    inp=next(event for event in events if event["kind"]=="INPUT" and event["state"]=="Start" and event["action"]=="RELEASE")
    act=next(event for event in events if event["kind"]=="STATE" and event["state"]==milestone and event["time"]>=inp["time"])
    wait=next(event for event in events if event["kind"]=="STATE" and event["state"]=="Idle" and event["time"]>act["time"])
    return {"release_start_elapsed":inp["value"],"release_to_brake_seconds":act["time"]-inp["time"],
            "release_to_idle_seconds":wait["time"]-inp["time"],"additional_travel_dora":wait["z"]-inp["z"],
            "brake_clip":act["action"]}

def draw(root, frames):
    board=Image.new("RGB",(575,809),"#f5f0e6")
    pen=ImageDraw.Draw(board)
    font="C:/Windows/Fonts/msyh.ttc"
    title=ImageFont.truetype(font,27)
    small=ImageFont.truetype(font,17)
    pen.text((23,12),"敌方将领 · 起步中松键的 Dora 实拍",fill="#241f1b",font=title)
    positions=("Start1","Abort1","Idle1")
    row_names=("起步前段松键","起步中段松键","起步末段松键")
    for i,(case,row) in enumerate(zip(("EARLY_RELEASE","MID_RELEASE","LATE_RELEASE"),row_names)):
        y=55+245*i
        pen.text((23,y),row,fill="#29221d",font=small)
        for j,(label,caption) in enumerate(zip(positions,("起步","退出动作","回到待机"))):
            x=23+j*180
            with Image.open(frames/f"{case}_{label}.png") as shot:
                pic=shot.crop((560,117,800,418)).resize((165,207),Image.Resampling.NEAREST)
            board.paste(pic,(x,y+25))
            pen.text((x,y+235),caption,fill="#29221d",font=small)
    board.save(root/"ABORT_COMPARISON.jpg",quality=94,subsampling=0)

def contact_reconstruction(asset, glb, samples):
    source=runpy.run_path(str(asset/"appearance-v14-review/fit-coat-motion.py"))
    m=source["Model"](glb)
    shoes=runpy.run_path(str(asset/"locomotion-v32-review/build-profile.py"))["shoe_vertices"](m)
    names={row[2] for rows in samples.values() for row in rows if row[1]=="Abort"}
    curves={name:m.curves(name) for name in names}
    out={}
    for case,rows in samples.items():
        lowest=[]
        relative=[]
        before=None
        for clock,state,clip,time,z,speed in rows:
            if state!="Abort":
                before=None
                continue
            p=m.world(curves[clip],time)
            soles={name:verts @ p[m.ids[name]].T * (16/33.585) for name,verts in shoes.items()}
            lowest.append(min(x[:,1].min() for x in soles.values()))
            if before is not None and before[0]==clip:
                _,old_parts,last_z=before
                middle={name:(soles[name]+old_parts[name])*.5 for name in shoes}
                foot=min(middle,key=lambda name:middle[name][:,1].min())
                j=middle[foot][:,1].argmin()
                relative.append(abs((z-last_z)-(soles[foot][j,2]-old_parts[foot][j,2])))
            before=clip,soles,z
        if relative:
            out[case]={"adjacent_sample_pairs":len(relative),"estimated_accumulated_support_drift_dora":float(sum(relative)),
                       "lowest_sole_height_dora":float(min(lowest)),"highest_lower_sole_dora":float(max(lowest))}
    return out



def main(asset, root, frames, glb):
    old=asset/"locomotion-v32-review"
    initial=json.loads((old/"COMBINED_METRICS.json").read_bytes())
    inputs=json.loads((root/"DORA_R2_INPUTS.json").read_bytes())
    check=json.loads((root/"CANCEL_CHECKED.json").read_bytes())
    assert digest(glb)==check["glb_sha256"]==next(row["sha256"] for row in inputs if row["file"]=="character.glb")
    log=root/"DORA_ABORT_R2.txt"
    text=log.read_text(encoding="utf8")
    assert "[MOVE] DONE 12" in text and "[error]" not in text
    assertions={case:{"starts":int(a),"stops":int(s),"aborts":int(b),"cancels":int(c),"final_z":float(z)}
                for case,a,s,b,c,z in PASS.findall(text)}
    assert len(assertions)==12
    events={k:[] for k in assertions}
    for case,kind,t,state,tag,z,value in EV.findall(text):
        events[case].append({"kind":kind,"time":float(t),"state":state,"action":tag,"z":float(z),"value":float(value)})
    sample={k:[] for k in assertions}
    for case,i,t,state,clip,elapsed,z,speed in SAMPLE.findall(text):
        assert int(i)==len(sample[case])+1
        sample[case].append((float(t),state,clip,float(elapsed),float(z),float(speed)))
    for key,a in assertions.items():
        seq=sample[key]
        assert len(seq)>40 and all(q[4]>=p[4]-1e-7 for p,q in zip(seq,seq[1:])) and seq[-1][1]=="Idle"
        a["frames"]=len(seq)
        a["max_root_frame_increment"]=max(q[4]-p[4] for p,q in zip(seq,seq[1:]))
        a["phase_errors"]=[row["value"] for row in events[key] if row["kind"]=="STATE" and row["state"] in ("Abort","Stop")]
        assert all(abs(error)<=.0007 for error in a["phase_errors"])
        a["events"]=events[key]
    keys=("EARLY_RELEASE","MID_RELEASE","LATE_RELEASE","LAST_START_FRAME")
    comparison={k:stats(events[k],"Abort") for k in keys}
    old_events=[dict(e,action=e["tag"],value=e["parameter"]) for e in initial["cases"]["EARLY_RELEASE"]["events"]]
    comparison["V32_EARLY_RELEASE"]=stats(old_events,"Stop")
    assert all(assertions[k]["stops"]==0 and assertions[k]["aborts"]==1 for k in keys)
    assert comparison["EARLY_RELEASE"]["release_to_idle_seconds"]<comparison["V32_EARLY_RELEASE"]["release_to_idle_seconds"]
    assert comparison["EARLY_RELEASE"]["additional_travel_dora"]<comparison["V32_EARLY_RELEASE"]["additional_travel_dora"]
    names=FRAMES.findall(text)
    assert len(names)==len(set(names)) and set(names)=={f.name for f in frames.glob("*.png")}
    for name in names:
        with Image.open(frames/name) as img:
            assert img.size==(960,540)
            img.verify()
    data={"glb_sha256":digest(glb),"raw_log_sha256":digest(log),"engine_frames":sum(a["frames"] for a in assertions.values()),
          "raw_images":len(names),"release_comparison":comparison,"cases":assertions}
    data["abort_contact_reconstruction"]=contact_reconstruction(asset,glb,sample)
    (root/"ABORT_RUNTIME_METRICS.json").write_text(json.dumps(data,indent=2)+"\n",encoding="utf-8")
    draw(root,frames)
    print(json.dumps({"counts":(len(assertions),data["engine_frames"],len(names)),"comparison":comparison},indent=2))


if __name__=="__main__":
    main(*map(Path,sys.argv[1:]))
