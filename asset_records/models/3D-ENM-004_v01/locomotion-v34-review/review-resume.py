"""Audit Dora recovery response, reconciling the actual input timing with v33."""
from collections import defaultdict
from hashlib import sha256
import json
from pathlib import Path
import re
import runpy
import sys
from PIL import Image,ImageDraw,ImageFont

EVENT=re.compile(r"\[MOVE\] EVENT (\w+) (\w+) ([\d.]+) (\w+) (\w+) ([\d.]+) (-?[\d.]+)")
PASS=re.compile(r"\[MOVE\] PASS (\w+) (\d+) (\d+) (\d+) (\d+) (\d+) ([\d.]+)")
SAMPLE=re.compile(r"\[MOVE\] SAMPLE (\w+) (\d+) ([\d.]+) (\w+) (\w+) ([\d.]+) ([\d.]+) ([\d.]+)")
MOVE_THRESHOLD=.001

def digest(p): return sha256(p.read_bytes()).hexdigest()

def read(path):
    text=path.read_text(encoding="utf-8")
    events=defaultdict(list); samples=defaultdict(list)
    for case,kind,t,mode,name,z,parameter in EVENT.findall(text):
        events[case].append({"type":kind,"time":float(t),"state":mode,"tag":name,"z":float(z),"value":float(parameter)})
    for case,i,t,mode,clip,seconds,z,speed in SAMPLE.findall(text):
        assert int(i)==len(samples[case])+1
        samples[case].append((float(t),mode,clip,float(seconds),float(z),float(speed)))
    return text,events,samples

def response(events,samples):
    press=next(e for e in events if e["type"]=="INPUT" and e["tag"]=="PRESS" and e["state"] in ("Stop","Abort"))
    ts=press["time"]
    action=next(e for e in events if e["type"]=="STATE" and e["state"] in ("Resume","Start") and e["time"]>=ts)
    trace=[[0.,0.]]+[[p[0]-ts,max(0.,p[4]-press["z"])] for p in samples if p[0]>=ts]
    move=next(p for p in trace if p[1]>=MOVE_THRESHOLD)
    return {"press_source_clip_elapsed":press["value"],"press_to_transition_seconds":action["time"]-ts,
            "press_to_forward_point001_seconds":move[0],"action":action["tag"],"measured_root_trace":trace}

def audit_contact(mod, feet, samples, routes, source_time):
    curves={}
    out={}
    for case, seq in samples.items():
        before=None
        accumulator=0.
        height=[]
        for _,state,clip,t,z,speed in seq:
            if state!="Resume":
                before=None
                continue
            if clip not in curves:
                curves[clip]=mod.curves(clip)
            w=mod.world(curves[clip],t)
            remain={n:f @ w[mod.ids[n]].T * (16/33.585) for n,f in feet.items()}
            height.append(float(min(v[:,1].min() for v in remain.values())))
            if before and before[0]==clip:
                _,z0,s0,t0=before
                mean={n:(s0[n]+remain[n])*.5 for n in feet}
                plan=routes[clip]
                origin=plan["resume_original_phase"]
                moving=plan["resume_original"]=="Walk"
                finish=1. if moving else .64
                reverse=plan["backtrack_seconds"]
                if t0>=reverse:
                    left,right=(source_time(v,origin,finish) for v in (t0,t))
                    split=.5 if moving else .87*.64
                    if left<split<=right:
                        before=clip,z,remain,t
                        continue
                    foot=("FootR" if right<split else "FootL") if moving else ("FootL" if right<split else "FootR")
                elif t<=reverse:
                    foot=min(mean,key=lambda n:mean[n][:,1].min())
                else:
                    before=clip,z,remain,t
                    continue
                j=mean[foot][:,1].argmin()
                accumulator+=abs(float(z-z0-(remain[foot][j,2]-s0[foot][j,2])))
            before=clip,z,remain,t
        if height:
            out[case]={"accumulated_reconstructed_support_z_change_dora":accumulator,
                       "lowest_sole_samples":min(height),"highest_lower_sole":max(height),
                       "frames":len(height)}
    return out

def chart(path, rows, baseline):
    paper=Image.new("RGB",(1040,542),"#f5f1e8")
    pen=ImageDraw.Draw(paper)
    font="C:/Windows/Fonts/msyh.ttc"
    big=ImageFont.truetype(font,27); small=ImageFont.truetype(font,17); tick=ImageFont.truetype(font,14)
    pen.text((35,17),"重新按下移动后的前向位移 · Dora 实跑",font=big,fill="#201b18")
    pen.text((35,55),"相同输入时刻设置对照，横轴从脚本注入按下开始",font=small,fill="#493c32")
    keys=("REPRESS_ABORT_EARLY","REPRESS_STOP_A")
    title=("起步取消中按下","普通收步中按下")
    for i,k in enumerate(keys):
        x=70+i*495
        top=134; width=416; height=288
        pen.text((x,101),title[i],font=small,fill="#282018")
        pen.text((x-45,top-24),"Dora",font=tick,fill="#493c32")
        for j in range(4):
            value=j*.25
            y=top+height-height*j/3
            pen.line((x,y,x+width,y),fill="#d3cab9",width=1)
            pen.text((x-43,y-9),f"{value:.2f}",font=tick,fill="#493c32")
        for ms in range(0,801,200):
            xx=x+width*ms/800
            pen.line((xx,top,xx,top+height),fill="#d3cab9",width=1)
            pen.text((xx-13,top+height+6),str(ms),font=tick,fill="#493c32")
        pen.text((x+width-14,top+height+29),"毫秒",font=tick,fill="#493c32")
        for ref,color in ((baseline[k],"#7f7168"),(rows[k],"#a24928")):
            pts=[(x+width*t/.8,top+height-height*min(y,.75)/.75) for t,y in ref["measured_root_trace"] if t<=.8001]
            pen.line(pts,fill=color,width=3)
    for idx,(label,color) in enumerate((("v33", "#7f7168"),("v34", "#a24928"))):
        x=420+112*idx; pen.line((x,492,x+32,492),fill=color,width=3)
        pen.text((x+40,481),label,font=small,fill="#282018")
    paper.save(path,quality=94,subsampling=0)

def main(asset,trial):
    g=trial/"character.glb"
    proof=json.loads((trial/"RESUME_CHECKED.json").read_bytes())
    inputs=json.loads((trial/"DORA_SIM_INPUTS.json").read_bytes())
    assert digest(g)==proof["glb_sha256"]==next(x["sha256"] for x in inputs if x["file"]=="character.glb")
    path=trial/"DORA_SIM.txt"
    text,events,samples=read(path)
    assert "[MOVE] DONE 14" in text and "[error]" not in text
    cases={}
    for c,a,b,d,e,f,z in PASS.findall(text):
        seq=samples[c]
        assert len(seq)>40 and seq[-1][1]=="Idle"
        assert all(q[4]>=p[4]-1e-7 for p,q in zip(seq,seq[1:]))
        assert max(q[4]-p[4] for p,q in zip(seq,seq[1:])) < .022
        cases[c]={"starts":int(a),"stops":int(b),"aborts":int(d),"resumes":int(e),"cancels":int(f),
                  "end_z":float(z),"samples":len(seq),"events":events[c]}
    assert len(cases)==14
    names=("REPRESS_ABORT_EARLY","REPRESS_ABORT_MID","REPRESS_ABORT_LATE","REPRESS_STOP_A","REPRESS_STOP_B","FALLBACK_LATE_PRESS")
    rows={c:response(events[c],samples[c]) for c in names}
    _,old_events,old_samples=read(asset/"locomotion-v33-review/DORA_ABORT_R2.txt")
    mapping={"REPRESS_ABORT_EARLY":"REPRESS_DURING_ABORT","REPRESS_STOP_A":"PRESS_IN_STOP"}
    baseline={c:response(old_events[earlier],old_samples[earlier]) for c,earlier in mapping.items()}
    for c,old in baseline.items():
        assert abs(rows[c]["press_source_clip_elapsed"]-old["press_source_clip_elapsed"])<.001
        assert rows[c]["press_to_forward_point001_seconds"] < old["press_to_forward_point001_seconds"]
    api=runpy.run_path(str(asset/"appearance-v14-review/fit-coat-motion.py"))
    m=api["Model"](g)
    feet=runpy.run_path(str(asset/"locomotion-v32-review/build-profile.py"))["shoe_vertices"](m)
    recipe=json.loads((trial/"RESUME_RECIPE.json").read_bytes())
    routes={row["clip"]:row for row in recipe["routes"]}
    author=runpy.run_path(str(trial/"author-resume.py"))
    drift=audit_contact(m,feet,samples,routes,author["source_time"])
    data={"glb_sha256":digest(g),"log_sha256":digest(path),"engine_samples":sum(a["samples"] for a in cases.values()),
          "movement_threshold_dora":MOVE_THRESHOLD,"cases":cases,"recovery":rows,"same_phase_v33":baseline,
          "reconstructed_support_contact":drift}
    (trial/"RESUME_RUNTIME_METRICS.json").write_text(json.dumps(data,indent=2)+"\n",encoding="utf-8")
    chart(trial/"RESUME_RESPONSE.jpg",rows,baseline)
    print("samples",data["engine_samples"])
    for k,x in rows.items():
        print(k,round(x["press_to_transition_seconds"],5),round(x["press_to_forward_point001_seconds"],5),
              round(baseline.get(k,{}).get("press_to_forward_point001_seconds",0),5),
              drift.get(k,{}))

if __name__=="__main__":
    main(*map(Path,sys.argv[1:]))
