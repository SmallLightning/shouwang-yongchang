"""Check the slope hold against native Dora position and grounding readbacks."""
from collections import defaultdict
from hashlib import sha256
import json
from math import hypot
from pathlib import Path
import re
import runpy
import sys

from PIL import Image,ImageDraw,ImageFont

HOLD = re.compile(r"\[PHYS\] HOLD (\w+) (\d+) (-?[\d.]+) (-?[\d.]+) (-?[\d.]+)")
PILOT = re.compile(r"\[SLOPE-PILOT\] STEP (\w+) (\w+) (-?[\d.]+) (-?[\d.]+) (-?[\d.]+) (-?[\d.]+) (-?[\d.]+) (-?[\d.]+) true")
JUMP = re.compile(r"\[PHYS\] JUMP (\w+) ([\d.]+)")
FLAT_CASES = ("FLAT","TURN_90","WALL_HOLD","WALL_TURN","LOW_STEP")

def digest(path):
    return sha256(path.read_bytes()).hexdigest()

def trace(pattern, log):
    records=defaultdict(list)
    text=log.read_text(encoding="utf-8")
    assert "[error]" not in text
    for row in pattern.findall(text):
        case,num,t,dt,state,clip,phase,x,y,z,heading,g,normal,along,speed=row
        bucket=records[case]
        assert int(num)==len(bucket)+1
        bucket.append(dict(frame=int(num),t=float(t),dt=float(dt),state=state,clip=clip,phase=float(phase),
            x=float(x),y=float(y),z=float(z),heading=float(heading),grounded=g=="1",
            normal_y=float(normal),along=float(along),speed=float(speed)))
    return text,records

def after_last_travel(rows):
    index=max(i for i,row in enumerate(rows) if row["speed"]>1e-8)+1
    return rows[index:]

def drift(rows):
    start,end=rows[0],rows[-1]
    return {"elapsed":end["t"]-start["t"],"forward_z":end["z"]-start["z"],
            "horizontal":hypot(end["x"]-start["x"],end["z"]-start["z"]),
            "peak_from_first":max(hypot(r["x"]-start["x"],r["z"]-start["z"]) for r in rows),
            "dz_start":start["z"],"finish_z":end["z"],"frames":len(rows)}

def plot(path, compare):
    bg="#f5f0e6"; color="#292019"
    image=Image.new("RGB",(910,510),bg)
    pen=ImageDraw.Draw(image)
    font="C:/Windows/Fonts/msyh.ttc"
    heading=ImageFont.truetype(font,28)
    small=ImageFont.truetype(font,16)
    pen.text((38,17),"14° 坡面 · 停止推进后的胶囊位移",font=heading,fill=color)
    pen.text((38,62),"横轴从推进指令归零开始，纵轴为实际前向位置变化",font=small,fill=color)
    x,y,w,h=99,117,752,275
    width=1.2; low=-.05
    for step in range(6):
        value=low*step/5 if step else 0.0
        yy=y+h*step/5
        pen.line((x,yy,x+w,yy),fill="#d2c7b6")
        pen.text((x-67,yy-9),f"{value:.02f}",font=small,fill=color)
    for step in range(7):
        t=width*step/6
        xx=x+w*step/6
        pen.line((xx,y,xx,y+h),fill="#d2c7b6")
        pen.text((xx-13,y+h+13),f"{t:.1f}",font=small,fill=color)
    pen.text((x+w-4,y+h+40),"秒",font=small,fill=color)
    pen.text((37,91),"Dora 单位",font=small,fill=color)
    for i,(r,label,ink) in enumerate(zip(compare,("v35","v36"),("#83705e","#256575"))):
        a=r[0]
        points=[(x+(s["t"]-a["t"])*w/width,y+h*max(0,min(1,(s["z"]-a["z"])/low)))
                for s in r if s["t"]-a["t"]<=width]
        pen.line(points,fill=ink,width=4)
        xx=370+i*95
        pen.line((xx,461,xx+24,461),fill=ink,width=4)
        pen.text((xx+34,450),label,font=small,fill=color)
    image.save(path,quality=93,subsampling=0)

def main(asset,trial,fixture):
    before=asset/"physics-v35-review"
    check=runpy.run_path(str(before/"review-physics.py"))
    oldlog=before/"DORA_PHYSICS_R2.txt"; newlog=trial/"DORA_SLOPE.txt"
    _,base=trace(check["SAMPLE"],oldlog)
    raw,new=trace(check["SAMPLE"],newlog)
    assert "[PHYS] DONE 10" in raw
    for contract in json.loads((trial/"DORA_SLOPE_INPUTS.json").read_bytes()):
        name=contract["file"]
        p=(trial if name=="slope-fixture.lua" else fixture)/name
        assert digest(p)==contract["sha256"],name

    cases={}
    for case,count,ground,blocks,x,y,z,maxy,maxz in check["PASS"].findall(raw):
        rows=new[case]
        assert int(count)==len(rows) and int(ground)==sum(r["grounded"] for r in rows)
        assert rows[-1]["state"]=="Idle"
        cases[case]={"frames":len(rows),"grounded":int(ground),"blocks":int(blocks),
                   "end_xyz":[float(x),float(y),float(z)],"peak_y":float(maxy)}
    assert len(cases)==10
    holds=defaultdict(list)
    for case,i,hx,hz,nx in HOLD.findall(raw):
        assert int(i)==len(holds[case])+1
        holds[case].append((float(hx),float(hz)))
    assert holds.keys()==cases.keys()
    for case,r in cases.items():
        assert len(holds[case])==len(new[case])
        nonzero=0
        for row,(a,b) in zip(new[case],holds[case]):
            if hypot(a,b)>1e-7:
                assert row["grounded"] and row["speed"]<=1e-8 and .7071067<=row["normal_y"]<.9999999, (case,row)
                nonzero+=1
        r["hold_correction_frames"]=nonzero
    for case in FLAT_CASES:
        a=new[case][-1]; b=base[case][-1]
        assert cases[case]["hold_correction_frames"]==0
        assert max(abs(a[axis]-b[axis]) for axis in "xyz")<.003,case
    comp=[after_last_travel(r["RAMP"]) for r in (base,new)]
    compare={k:drift(r) for k,r in zip(("v35","v36"),comp)}
    assert compare["v35"]["horizontal"]>.04 and compare["v36"]["peak_from_first"]<.001
    for name in ("REVERSE_IDLE","SIDE_IDLE"):
        cases[name]["standing"]=drift([p for p in new[name] if p["t"]>=.55])
        assert cases[name]["standing"]["peak_from_first"]<.001
    ramp_restart=new["RAMP_RESTART"]
    keys=check["KEY"].findall(raw)
    restart=float([t for case,t,k in keys if case=="RAMP_RESTART" and k=="0"][-1])
    center=next(r for r in ramp_restart if r["t"]>=restart)["z"]
    moved=next(r["t"] for r in ramp_restart if r["t"]>=restart and r["z"]>center+.001)
    cases["RAMP_RESTART"]["repress_to_forward_point001_seconds"]=moved-restart
    assert moved-restart<.2
    jump_time=float(JUMP.findall(raw)[0][1])
    air=[p for p in new["SLOPE_JUMP"] if p["t"]>jump_time and not p["grounded"]]
    assert len(air)>10 and new["SLOPE_JUMP"][-1]["grounded"]
    cases["SLOPE_JUMP"]["airborne_after_jump"] = len(air)
    cases["SLOPE_JUMP"]["airborne_corrections"]=sum(hypot(*holds["SLOPE_JUMP"][p["frame"]-1])>1e-7 for p in air)
    assert cases["SLOPE_JUMP"]["airborne_corrections"]==0

    pilot=trial/"DORA_SLOPE_PILOT.txt"
    pilots=defaultdict(dict)
    for name,mode,x,y,z,nx,ny,nz in PILOT.findall(pilot.read_text(encoding="utf-8")):
        pilots[name][mode]={"delta_xyz":[float(x),float(y),float(z)],"normal_xyz":[float(nx),float(ny),float(nz)],
                            "horizontal_drift":hypot(float(x),float(z))}
    assert len(pilots)==3 and all(len(row)==3 and row["PROJECTED"]["horizontal_drift"]<1e-5 for row in pilots.values())
    result={"raw_sha256":digest(newlog),"previous_raw_sha256":digest(oldlog),"pilot_sha256":digest(pilot),
            "runtime_samples":sum(r["frames"] for r in cases.values()),"slope_same_input_after_motion_stops":compare,
            "cases":cases,"pilot":pilots}
    (trial/"SLOPE_METRICS.json").write_text(json.dumps(result,indent=2)+"\n",encoding="utf8")
    plot(trial/"SLOPE_STOP_COMPARISON.jpg",comp)
    print(json.dumps(result,indent=2))

if __name__=="__main__":
    main(*map(Path,sys.argv[1:]))
