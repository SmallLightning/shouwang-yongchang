"""Reconcile native Jolt trial outputs and draw actual capsule paths."""
from collections import defaultdict
from hashlib import sha256
import json
from math import hypot
from pathlib import Path
import re
import sys

from PIL import Image,ImageDraw,ImageFont

N=r"(-?\d+(?:\.\d+)?)"
SAMPLE=re.compile(r"\[PHYS\] SAMPLE (\w+) (\d+) "+N+" "+N+r" (\w+) (\w+)"+(" "+N)*5+r" ([01])"+(" "+N)*3)
PASS=re.compile(r"\[PHYS\] PASS (\w+) (\d+) (\d+) (\d+)"+(" "+N)*5)
RAY=re.compile(r"\[PHYS\] RAY (\w+) END (\w+)"+(" "+N)*3)
BLOCK=re.compile(r"\[PHYS\] BLOCK (\w+)"+(" "+N)*4)
KEY=re.compile(r"\[PHYS\] KEY (\w+) "+N+r" (\S+)")
EVENT=re.compile(r"\[PHYS\] EVENT (\w+) (\w+) "+N+r" (\w+) (\w+) "+N+" "+N)

def sha(f):
    return sha256(f.read_bytes()).hexdigest()

def track_plot(path, rows):
    bg="#f5f0e6"; ink="#252019"; gray="#d0c5b7"
    board=Image.new("RGB",(1100,583),bg)
    pen=ImageDraw.Draw(board)
    f="C:/Windows/Fonts/msyh.ttc"
    heading=ImageFont.truetype(f,29); label=ImageFont.truetype(f,17); small=ImageFont.truetype(f,15)
    pen.text((33,19),"敌方将领 · Dora 实测胶囊轨迹",font=heading,fill=ink)
    pen.text((33,67),"位置单位为 Dora 单位，轨迹取自实际角色节点",font=label,fill="#554638")
    views=(
        (74,155,410,278,1.3,1.25,("FLAT","TURN_90","WALL_HOLD","WALL_TURN"),
         "平地与挡墙俯视","横向 X","前向 Z",lambda p:(p["x"],p["z"])),
        (633,155,410,278,2.2,.41,("LOW_STEP","RAMP"),
         "台阶与斜坡侧视","前向 Z","高度 Y",lambda p:(p["z"],p["y"])),
    )
    palette={"FLAT":("#897b72","直行"),"TURN_90":("#a4482a","90° 转向"),"WALL_HOLD":("#658174","挡墙停住"),
             "WALL_TURN":("#245d71","沿墙转向"),"LOW_STEP":("#a4482a","低台阶"),"RAMP":("#245d71","斜坡")}
    for x,y,w,h,mx,my,cases,title,x_axis,y_axis,choose in views:
        pen.text((x,y-35),title,font=label,fill=ink)
        pen.text((x+w-25,y+h+31),x_axis,font=small,fill=ink)
        pen.text((x-61,y+3),y_axis,font=small,fill=ink)
        to=(lambda point:(x+point[0]*w/mx,y+h-point[1]*h/my))
        for i in range(5):
            delta=i/4
            px=x+w*delta; py=y+h-h*delta
            pen.line((px,y,px,y+h),fill=gray,width=1)
            pen.line((x,py,x+w,py),fill=gray,width=1)
            pen.text((px-13,y+h+5),f"{mx*delta:.2f}",font=small,fill=ink)
            pen.text((x-47,py-10),f"{my*delta:.2f}",font=small,fill=ink)
        if x<100:
            pen.line((to((0,1)),to((mx,1))),fill="#77513a",width=2)
            pen.text((x+w-45,to((0,1))[1]-23),"墙面",font=small,fill="#77513a")
        for i,c in enumerate(cases):
            color,label_text=palette[c]
            pts=[to(choose(p)) for p in rows[c]]
            pen.line(pts,fill=color,width=4)
            u,v=pts[-1]
            pen.ellipse((u-4,v-4,u+4,v+4),fill=color,outline=bg,width=1)
            tx=x+200*(i%2); ty=495+29*(i//2)
            pen.line((tx,ty+9,tx+27,ty+9),fill=color,width=4)
            pen.text((tx+36,ty),label_text,font=label,fill=ink)
    board.save(path,quality=94,subsampling=0)

def main(trial,host):
    p=trial/"DORA_PHYSICS_R2.txt"
    log=p.read_text(encoding="utf-8")
    assert "[PHYS] DONE 6" in log and "[error]" not in log
    inputs=json.loads((trial/"DORA_PHYSICS_R2_INPUTS.json").read_bytes())
    for contract in inputs:
        name=contract["file"]
        src=trial/name if name=="physics-fixture-r2.lua" else host/name
        assert sha(src)==contract["sha256"],name
    traces=defaultdict(list)
    for match in SAMPLE.findall(log):
        case,i,t,dt,state,clip,phase,x,y,z,heading,ground,norm,along,demand=match
        assert int(i)==len(traces[case])+1
        row=dict(zip(("time","dt","phase","x","y","z","heading","normal_y","physical_along","requested_speed"),
                     map(float,(t,dt,phase,x,y,z,heading,norm,along,demand))))
        traces[case].append(dict(row,state=state,clip=clip,grounded=bool(int(ground))))
    stats={}
    for case,f,g,h,x,y,z,peak_y,peak_z in PASS.findall(log):
        rows=traces[case]; full=int(f); on=int(g)
        assert full==len(rows) and on==sum(r["grounded"] for r in rows) and rows[-1]["state"]=="Idle"
        actual=[float(x),float(y),float(z)]
        assert all(abs(a-rows[-1][axis])<1e-7 for a,axis in zip(actual,"xyz"))
        assert abs(max(r["y"] for r in rows)-float(peak_y))<1e-7
        assert abs(max(r["z"] for r in rows)-float(peak_z))<1e-7
        dx=[hypot(q["x"]-r["x"],q["z"]-r["z"]) for r,q in zip(rows,rows[1:])]
        assert max(dx)<(.05 if case=="LOW_STEP" else .025)
        vertical=[abs(q["y"]-r["y"]) for r,q in zip(rows,rows[1:])]
        stats[case]={"frames":full,"grounded_samples":on,"driver_wall_latches":int(h),"last_position_xyz":actual,
           "max_y":float(peak_y),"max_z":float(peak_z),"maximum_horizontal_step":max(dx),"maximum_vertical_step":max(vertical)}
    assert len(stats)==6
    for case,kind,y,ny,nz in RAY.findall(log):
        stats[case]["ray_ground"]={"body":kind,"y":float(y),"normal_y":float(ny),"normal_z":float(nz)}
    for case,t,x,z,progress in BLOCK.findall(log):
        stats[case]["wall_latch"]={"time":float(t),"x":float(x),"z":float(z),"last_projected_motion":float(progress)}
    for case in ("WALL_TURN","WALL_HOLD"):
        impact=stats[case]["wall_latch"]["time"]
        stop=next(float(t) for trial,e,t,s,action,z,err in EVENT.findall(log) if trial==case and e=="STATE" and s=="Stop" and float(t)>=impact)
        stats[case]["from_wall_latch_to_stop_seconds"]=stop-impact
    turning=traces["WALL_TURN"]
    requested=next(float(t) for k,t,d in KEY.findall(log) if k=="WALL_TURN" and d=="90")
    sideways=next(r["time"] for r in turning if r["time"]>=requested and r["x"]>.001)
    heading=max(r["heading"] for r in turning)
    stats["WALL_TURN"]["turn_to_forward_threshold_seconds"]=sideways-requested
    stats["WALL_TURN"]["final_heading_degrees"]=heading
    report={"log_sha256":sha(p),"engine_samples":sum(len(a) for a in traces.values()),"cases":stats,
            "authoritative":"Dora CharacterController3D grounded/groundNormal and physical Node3D coordinates; no shoe contact telemetry"}
    (trial/"PHYSICS_METRICS.json").write_text(json.dumps(report,indent=2)+"\n",encoding="utf-8")
    track_plot(trial/"CAPSULE_PATHS.jpg",traces)
    print(json.dumps(report,indent=2))

if __name__=="__main__":
    main(*map(Path,sys.argv[1:]))
