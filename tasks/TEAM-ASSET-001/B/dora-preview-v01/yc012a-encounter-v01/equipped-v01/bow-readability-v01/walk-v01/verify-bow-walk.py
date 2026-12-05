"""Verify the v04 animated Dora captures using the native elapsed times and staged tracks."""
import hashlib
import json
from pathlib import Path
import runpy
import sys

import numpy as np
from PIL import Image, ImageDraw, ImageFont

FONT="C:/Windows/Fonts/msyh.ttc"
VARIANTS=("C0","C1","C4")


def sha(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()


def parse(log):
    assert "[YCBW] DONE 12" in log and "[runtime error]" not in log
    frames,poses,points={}, {}, {}
    engine=None
    for line in log.splitlines():
        if "[YCBW] " not in line:
            continue
        kind,*args=line.split("[YCBW] ",1)[1].split()
        if kind=="BOOT": engine=args[0]
        if kind=="FRAME":
            tag,clock,dims=args
            frames[tag]={"capture_time":float(clock),"event_size":dims}
        if kind=="POSE":
            tag,i,t,x,z=args
            poses.setdefault(tag,{})[i]=[float(t),float(x),float(z)]
        if kind=="POINT":
            tag,i,j,err=args
            points.setdefault(tag,{})[i+j]=float(err)
    assert len(frames)==len(poses)==len(points)==12
    assert all(len(row)==3 for row in poses.values())
    assert all(len(row)==9 for row in points.values())
    for i in range(1,5):
        assert all(poses[f"P{i}_{id}"]==poses[f"P{i}_C0"] for id in VARIANTS)
    peak=max(x for data in points.values() for x in data.values())
    assert peak<.0004
    return engine,frames,poses,peak


def read_track(path):
    src=path.read_text(encoding="UTF-8").split("\nWalk={\n",1)[1].split("\n},",1)[0]
    x=np.asarray([[float(p) for p in line.strip().strip(",").strip("{}").split(",")] for line in src.splitlines()])
    assert x.shape==(241,16)
    return x


def track_at(rows,phase):
    u=(phase%1)*240
    i=min(int(u),239)
    r=rows[i]+(u-i)*(rows[i+1]-rows[i])
    r[3:7]/=np.linalg.norm(r[3:7])
    return r


def changed(a,b):
    return int(np.count_nonzero(np.any(np.asarray(a)!=np.asarray(b),axis=2)))


def render_board(out,images,poses):
    canvas=Image.new("RGB",(1230,1175),"#f4f0e8")
    d=ImageDraw.Draw(canvas)
    f=lambda n:ImageFont.truetype(FONT,n)
    d.text((30,22),"YC-012A 弓队 · v04 步行同帧实拍",font=f(35),fill="#29241d")
    d.text((31,72),"三套持弓角度在每行共享同一 v04 动画时刻，指挥镜头 8，原槽位",font=f(20),fill="#5d5143")
    for col,label in enumerate(("C0 · 上轮对照","C1 · 静态估算开口最大","C4 · 最近镜头候选")):
        d.text((184+327*col,114),label,font=f(23),fill="#29241d")
    for row in range(1,5):
        y=156+244*(row-1)
        seq=poses[f"P{row}_C0"]
        d.text((30,y+14),f"{seq['1'][0]:.3f} 秒",font=f(24),fill="#29241d")
        for col,id in enumerate(VARIANTS):
            image=images[f"P{row}_{id}"].crop((553,271,723,410))
            canvas.paste(image.resize((286,234),Image.Resampling.NEAREST),(180+327*col,y))
    canvas.save(out/"WALK_COMPARE.png")


def main(repo,fixture,out):
    engine,frames,poses,peak=parse((out/"DORA_WALK.txt").read_text(encoding="utf-8-sig"))
    methods=runpy.run_path(str(out/"check-bow-walk.py"))
    t=methods["Trial"](repo,fixture)
    data=json.loads((out/"WALK_INPUTS.json").read_bytes())
    runtime={}
    imgs={}
    for tag,info in frames.items():
        path=out/"frames"/(tag+".png")
        imgs[tag]=Image.open(path).convert("RGB")
        info["sha256"]=sha(path)
        info["size"]=list(imgs[tag].size)
    for name in VARIANTS:
        cfg=data["variants"][name]
        file=out/(name+"_TRACK.lua")
        assert sha(file)==cfg["sha256"]
        track=read_track(file)
        local_rotation=t.angle(cfg["angle"])
        for i in range(1,5):
            tag=f"P{i}_{name}"
            times=[poses[tag][str(j)][0] for j in range(1,4)]
            bodies=[]
            props=[]
            for phase in times:
                _,body=t.pose(phase)
                row=track_at(track,phase)
                rotation=t.quaternion_matrix(row[3:7])@local_rotation
                props.append(t.prop@rotation.T+row[:3])
                bodies.append(body)
            observed,details=t.status_counts(bodies,props,include_body=True)
            exact,_=t.status(times,local_rotation,include_body=True)
            runtime[tag]={"track_surface_pairs":observed,"track_contact_details":details,
                          "exact_glb_surface_pairs":exact,
                          "changed_pixels_vs_C0":changed(imgs[tag],imgs[f"P{i}_C0"])}
            if name=="C4":
                assert not observed and not exact
    render_board(out,imgs,poses)
    output={"engine":engine,"poses":poses,"shots":frames,"native_point_readbacks":108,"max_point_error":peak,
            "geometry_at_capture":runtime}
    (out/"DORA_RESULTS.json").write_text(json.dumps(output,indent=2)+"\n",encoding="UTF-8")
    print(json.dumps({"peak":peak,"poses":[poses[f"P{i}_C0"]["1"][0] for i in range(1,5)],"observed":runtime}))


if __name__=="__main__":
    main(*map(Path,sys.argv[1:]))
