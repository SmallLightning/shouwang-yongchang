"""Audit native surface rays against the exported shoe vertices and actual motion trace."""
from collections import defaultdict
import csv
import hashlib
import json
from pathlib import Path
import re
import sys

from PIL import Image,ImageDraw,ImageFont

NUM=r"(-?\d+(?:\.\d+)?)"
SOLE=re.compile(r"\[SHOE\] SOLE (\w+) (\d+) (\w+) (\d+) "+NUM+" "+NUM+r" (\w+) (\d+)"+(" "+NUM)*4)
BAND=.01


def sha(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()


def scan(root, fixture):
    raw_path=root/"DORA_SHOE_R2.txt"
    raw=raw_path.read_text(encoding="utf-8")
    inputs=json.loads((root/"DORA_SHOE_R2_INPUTS.json").read_bytes())
    for item in inputs:
        name=item["file"]
        p=(root if name=="shoe-ray-replay-r2.lua" else fixture)/name
        assert sha(p)==item["sha256"]
    spec=json.loads((root/"CONTACT_INPUTS.json").read_bytes())
    assert "[error]" not in raw and f'[SHOE] DONE rays={spec["points"]} pairs={2*spec["frames"]}' in raw
    rows=defaultdict(dict)
    proof={}
    total=0
    for case,frame,foot,count,minimum,maximum,terrain,point,x,y,z,ground in SOLE.findall(raw):
        assert int(count)==spec["vertex_count_by_foot"][foot]
        f=int(frame); total+=int(count)
        key=f"{case}:{frame}:{foot}"
        assert key in spec["samples_by_foot"]
        assert foot not in rows[(case,f)]
        u,v,w,g=map(float,(x,y,z,ground))
        assert abs(v-g-float(minimum))<=2e-9
        item={"foot":foot,"body":terrain,"gap_y":float(minimum),"peak_gap_y":float(maximum),
              "point_id":int(point),"world_xyz":[u,v,w],"ray_surface_y":g}
        rows[(case,f)][foot]=item
        proof[int(point)]=(case,frame,foot,u,v,w)
    assert total==spec["points"] and len(rows)==spec["frames"]
    assert all(len(s)==2 for s in rows.values())
    with (root/"FOOT_POINTS.csv").open(encoding="ascii",newline="") as stream:
        verified=0
        for idx,name,f,foot,j,x,y,z in csv.reader(stream):
            index=int(idx)
            if index not in proof: continue
            a,b,c,u,v,w=proof[index]
            assert (a,b,c)==(name,f,foot) and max(abs(u-float(x)),abs(v-float(y)),abs(w-float(z)))<2e-9
            verified+=1
    assert verified==len(proof)==spec["frames"]*2
    groups=defaultdict(list)
    for (case,frame), row in rows.items():
        meta=spec["samples_by_foot"][f"{case}:{frame}:FootR"]
        by_foot=list(row.values())
        low=min(by_foot,key=lambda i:i["gap_y"])
        groups[case].append({"frame":frame,**meta,"lower_foot":low,"each_foot":by_foot})
    return spec,raw_path,groups


def summarize(series):
    worst=min(series,key=lambda p:p["lower_foot"]["gap_y"])
    floating=max(series,key=lambda p:p["lower_foot"]["gap_y"])
    grounded=[row for row in series if row["grounded"]]
    floating_ground=[row for row in grounded if row["lower_foot"]["gap_y"]>BAND]
    terminal=[row for row in series if row["state"]=="Idle" and row["t"]>=series[-1]["t"]-.20]
    return {"frames":len(series),"grounded_frames":len(grounded),"worst":worst,
            "largest_both_foot_floor_gap":floating,
            "frames_any_shoe_below_band":sum(row["lower_foot"]["gap_y"] < -BAND for row in grounded),
            "frames_both_shoes_above_band":len(floating_ground),
            "last_idle_min_gap_by_foot":{f:min(p["gap_y"] for s in terminal for p in s["each_foot"] if p["foot"]==f)
               for f in ("FootR","FootL") if terminal}}


def plot(path,groups):
    bg="#f5f0e6";ink="#252019";gray="#d0c5b7"
    image=Image.new("RGB",(1100,793),bg)
    pen=ImageDraw.Draw(image)
    font="C:/Windows/Fonts/msyh.ttc"
    heading=ImageFont.truetype(font,27); label=ImageFont.truetype(font,17); tick=ImageFont.truetype(font,14)
    pen.text((32,16),"鞋底高度与原生地面射线",font=heading,fill=ink)
    pen.text((32,58),"每帧取两只鞋的最低有符号间距。负值表示模型顶点低于射线命中的表面。",font=label,fill=ink)
    cases=("FLAT","TURN_90","LOW_STEP","RAMP","RAMP_RESTART","SIDE_IDLE")
    labels=("平地","平地转向","低台阶","14° 上坡","长坡停车再起步","双向倾斜坡面站立")
    series=[g["lower_foot"]["gap_y"] for rows in groups.values() for g in rows]
    low=min(-.04,float(min(series))-.005)
    high=max(.025,float(max(series))+.005)
    for i,(case,label_text) in enumerate(zip(cases,labels)):
        x=91+i%2*529;y=132+i//2*211
        w,h=410,147
        rows=groups[case]
        begin=rows[0]["t"]
        duration=rows[-1]["t"]-begin
        def display(t,g):
            return x+(t-begin)*w/duration,y+(high-g)*h/(high-low)
        pen.text((x,y-31),label_text,font=label,fill=ink)
        for tick_y in (low,0.,high):
            _,py=display(begin,tick_y)
            pen.line((x,py,x+w,py),fill=gray if tick_y else "#786558",width=1)
            pen.text((x-59,py-8),f"{tick_y:.3f}",font=tick,fill=ink)
        points=[display(q["t"],q["lower_foot"]["gap_y"]) for q in rows]
        pen.line(points,fill="#285b6b",width=3)
        pen.text((x,y+h+8),f"{begin:.2f} 秒",font=tick,fill=ink)
        pen.text((x+w-49,y+h+8),f"{rows[-1]['t']:.2f} 秒",font=tick,fill=ink)
    image.save(path,quality=94,subsampling=0)


def main(root,fixture):
    spec,raw,rows=scan(root,fixture)
    cases={name:summarize(series) for name,series in rows.items()}
    proof={"glb_sha256":spec["glb_sha256"],"raw_log_sha256":sha(raw),
           "original_motion_log_sha256":spec["sample_log_sha256"],
           "frames":spec["frames"],"native_rays":spec["points"],
           "description":"Same v36 GLB shoe vertices reconstructed from actual measured carrier and playback. Static Jolt ray height replay. Not physical contacts on shoe meshes.",
           "analytical_band_dora":BAND,"cases":cases}
    (root/"SHOE_GAP_METRICS.json").write_text(json.dumps(proof,indent=2)+"\n",encoding="utf-8")
    plot(root/"SHOE_GAP_COMPARISON.jpg",rows)
    for case,v in cases.items():
        low=v["worst"]; high=v["largest_both_foot_floor_gap"]
        print(case,"frames",v["frames"],"negative",v["frames_any_shoe_below_band"],
              "positive",v["frames_both_shoes_above_band"],"worst",low["frame"],
              low["lower_foot"]["gap_y"],low["lower_foot"]["body"],low["clip"],"highest",high["lower_foot"]["gap_y"],
              "idle",v["last_idle_min_gap_by_foot"])


if __name__=="__main__":
    main(*map(Path,sys.argv[1:]))
