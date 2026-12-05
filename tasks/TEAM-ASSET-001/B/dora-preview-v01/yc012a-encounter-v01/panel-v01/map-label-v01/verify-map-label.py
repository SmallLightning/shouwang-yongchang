"""Prove that the trial labels reflect scene positions without altering the drawn map."""
from collections import defaultdict
import hashlib
import json
import math
from pathlib import Path
import re
import runpy
import sys

import numpy as np
from PIL import Image, ImageDraw, ImageFont

TAGS=("A_55_BASE","B_55_SELECTED","C_55_ALL","D_55_SPEAR","E_55_SHIELD_PANEL","F_55_SHIELD_PAN",
      "G_105_BASE","H_105_ALL","I_105_SELECTED","J_ROUTE_BEGIN","K_ROUTE_MOVING")
FONT="C:/Windows/Fonts/msyh.ttc"


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def events(log):
    assert "[YCLABEL] DONE 11" in log and "[error]" not in log
    engine,zoom=re.search(r"\[YCLABEL\] BOOT (\S+) GAME_ZOOM (\d+)",log).groups()
    assert int(zoom)==55
    frames,states,views,panels,labels={},{},{},{},defaultdict(list)
    for line in log.splitlines():
        if "[YCLABEL] " not in line:
            continue
        kind,*row=line.split("[YCLABEL] ",1)[1].split()
        if kind=="STATE":
            tag,selected,orders,phase,clock,eta,x,z=row
            states[tag]={"selected":int(selected),"orders":int(orders),"phase":phase,
                         "clock":float(clock),"shield_eta":float(eta),"shield_xz":[float(x),float(z)]}
        if kind=="FRAME":
            tag,t,dims=row
            frames[tag]={"time":float(t),"reported_size":dims}
        if kind=="MODE":
            tag,mode,x,z,zoom=row
            views[tag]={"mode":mode,"center":[float(x),float(z)],"zoom":float(zoom)}
        if kind=="PANEL":
            tag,*args=row
            panels[tag]=list(map(float,args))
        if kind=="LABEL":
            tag,i,typ,ax,ay,x,y,w,h,on,*words=row
            labels[tag].append({"id":int(i),"kind":typ,"anchor":[float(ax),float(ay)],
                                "rect":[float(x),float(y),float(w),float(h)],
                                "selected":on=="true","text":" ".join(words)})
    assert list(frames)==list(states)==list(views)==list(panels)==list(TAGS)
    for tag in TAGS:
        labels.setdefault(tag,[])
        selected=sum(item["selected"] for item in labels[tag])
        assert selected==(0 if views[tag]["mode"]=="off" else 1)
    return engine,states,frames,views,panels,dict(labels)


def diffmask(a,b):
    return np.any(np.asarray(a)!=np.asarray(b),axis=2)


def area_mask(img,rects,pad=5):
    expect=np.zeros((img.height,img.width),dtype=bool)
    for x,y,w,h in rects:
        expect[max(0,math.floor(y-pad)):min(img.height,math.ceil(y+h+pad)),
               max(0,math.floor(x-pad)):min(img.width,math.ceil(x+w+pad))]=True
    return expect


def map_verify(full,world,labels,panels):
    checks={}
    groups=(("A_55_BASE","B_55_SELECTED"),("A_55_BASE","C_55_ALL"),
            ("G_105_BASE","H_105_ALL"),("G_105_BASE","I_105_SELECTED"))
    for source,shown in groups:
        assert not diffmask(world[source],world[shown]).any()
        mask=diffmask(full[source],full[shown])
        areas=[tag["rect"] for tag in labels[shown]]
        match=area_mask(full[shown],areas)
        outside=int((mask & ~match).sum())
        count=int(mask.sum())
        assert count and outside==0
        per_label={}
        for lbl in labels[shown]:
            changed=int((mask & area_mask(full[shown],[lbl["rect"]])).sum())
            assert changed>500
            per_label[str(lbl["id"])]=changed
        checks[shown]={"changed_pixels":count,"changed_outside_label_regions":outside,"label_pixels":per_label}
    g="H_105_ALL"
    assert {x["id"] for x in labels[g]}=={1,2,3,4}
    info=next(tag for tag in labels["E_55_SHIELD_PANEL"] if tag["selected"])
    assert info["kind"]=="panel" and "面板后" in info["text"]
    p=panels["E_55_SHIELD_PANEL"]
    ax,ay=info["anchor"]
    assert p[0]<=ax<=p[0]+p[2] and p[1]<=ay<=p[1]+p[3] and info["rect"][0]>p[0]+p[2]
    pan=next(tag for tag in labels["F_55_SHIELD_PAN"] if tag["selected"])
    assert pan["kind"]=="anchor" and pan["anchor"]==[640,360]
    return checks


def compose(out,full):
    ui="#f6f1e8"
    ink="#27241e"
    canvas=Image.new("RGB",(1364,960),ui)
    d=ImageDraw.Draw(canvas)
    f=lambda n:ImageFont.truetype(FONT,n)
    d.text((23,17),"YC-012A 地图编队提示 · 同机位实拍",font=f(33),fill=ink)
    d.text((25,66),"试装文字取原队名和编号，保持本轮画面的游戏面板与地图",font=f(19),fill="#554837")
    for row,group in enumerate((
        (("A_55_BASE","55 档 · 原场景"),("E_55_SHIELD_PANEL","55 档 · 刀盾队选中但被面板盖住")),
        (("G_105_BASE","105 档 · 原场景"),("H_105_ALL","105 档 · 四支队伍同屏标识")),
    )):
        y=113+403*row
        for col,(tag,title) in enumerate(group):
            x=24+669*col
            d.text((x,y),title,font=f(20),fill=ink)
            tile=full[tag].resize((647,364),Image.Resampling.LANCZOS)
            canvas.paste(tile,(x,y+30))
    canvas.save(out/"MAP_LABEL_COMPARE.png")

    move=Image.new("RGB",(1150,437),ui)
    draw=ImageDraw.Draw(move)
    draw.text((21,17),"选中刀盾队，标识随原路线移动",font=f(29),fill=ink)
    draw.text((22,62),"同摄像机裁切，左为起点，右为推进 2.4 秒后",font=f(20),fill="#554837")
    for col,tag in enumerate(("J_ROUTE_BEGIN","K_ROUTE_MOVING")):
        crop=full[tag].crop((548,248,818,412)).resize((540,328),Image.Resampling.NEAREST)
        move.paste(crop,(20+570*col,99))
    move.save(out/"LABEL_ROUTE_COMPARE.png")

    full["H_105_ALL"].save(out/"OVERVIEW_105.png")
    full["E_55_SHIELD_PANEL"].save(out/"PANEL_55.png")


def main(out,fixture):
    log=(out/"DORA_LABELS.txt").read_text(encoding="utf-8-sig")
    engine,states,frames,views,panels,labels=events(log)
    manifest=json.loads((out/"PANEL_INPUTS.json").read_bytes())
    for key in ("game_files","candidate_files"):
        for name,sha in manifest[key].items():
            assert digest(fixture/"tasks/YC-012A"/name)==sha,name
    assert digest(out/"map-selection-overlay.lua")==digest(fixture/"tasks/YC-012A"/"map-selection-overlay.lua")
    full,world={},{}
    for tag in TAGS:
        fp=out/"full"/(tag+"_FULL.tga")
        wp=out/"world"/(tag+".png")
        full[tag]=Image.open(fp).convert("RGB")
        world[tag]=Image.open(wp).convert("RGB")
        assert full[tag].size==world[tag].size==(1280,720)
        frames[tag].update({"tga_sha256":digest(fp),"world_png_sha256":digest(wp)})
    marks=map_verify(full,world,labels,panels)
    first=states["J_ROUTE_BEGIN"]
    last=states["K_ROUTE_MOVING"]
    assert first["clock"]==0 and last["clock"]==2.4 and first["selected"]==last["selected"]==3
    prior=runpy.run_path(str(out.parent/"verify-panel-trial.py"))
    expected=prior["route_point"](fixture/"tasks/YC-012A/march.lua",last["clock"]*2.45)
    assert math.dist(expected,last["shield_xz"])<.00001
    begin=next(x["anchor"] for x in labels["J_ROUTE_BEGIN"] if x["selected"])
    finish=next(x["anchor"] for x in labels["K_ROUTE_MOVING"] if x["selected"])
    change={"path_distance_H":last["clock"]*2.45,
            "label_anchor_start_px":begin,"label_anchor_end_px":finish,"label_motion_px":math.dist(begin,finish)}
    compose(out,full)
    data={"engine":engine,"views":views,"state":states,"panel":panels,"labels":labels,
          "frames":frames,"paired_view_pixels":marks,"move":change}
    (out/"RESULTS.json").write_text(json.dumps(data,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
    print(json.dumps({"paired":marks,"route":change},ensure_ascii=False))


if __name__=="__main__":
    main(*map(Path,sys.argv[1:]))
