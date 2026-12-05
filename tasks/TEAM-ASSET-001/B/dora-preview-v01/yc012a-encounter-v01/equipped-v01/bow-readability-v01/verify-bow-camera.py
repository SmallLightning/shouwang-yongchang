"""Compare native bow pose captures and generate original-scale blinded crops."""
import hashlib
import json
from pathlib import Path
import random
import re
import sys

import numpy as np
from PIL import Image, ImageDraw, ImageFont

FONT="C:/Windows/Fonts/msyh.ttc"


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def differ(a,b):
    mask=np.any(np.asarray(a)!=np.asarray(b),axis=2)
    coords=np.argwhere(mask)
    if not len(coords):
        return {"changed_pixels":0,"bounds":None}
    ly,lx=coords.min(axis=0)
    hy,hx=coords.max(axis=0)
    return {"changed_pixels":int(len(coords)), "bounds":[int(lx),int(ly),int(hx+1),int(hy+1)]}


def box(center,w,h):
    x,y=center
    return (x-w//2,y-h//2,x+(w+1)//2,y+(h+1)//2)


def main(out,previous):
    log=(out/"DORA_BOW.txt").read_text(encoding="utf-8-sig")
    assert "[YCBOW] DONE 13" in log and "[runtime error]" not in log
    engine=re.search(r"\[YCBOW\] BOOT (\S+)",log).group(1)
    frames={}
    samples={}
    positions={}
    for line in log.splitlines():
        if "[YCBOW] " not in line: continue
        kind, *row=line.split("[YCBOW] ",1)[1].split()
        if kind=="FRAME":
            name,time,dims=row
            path=out/"frames"/(name+".png")
            frames[name]={"time":float(time),"event_size":dims,"sha256":digest(path)}
        if kind=="POINT":
            name,i,j,error=row
            samples.setdefault(name,{})[(i,j)]=float(error)
        if kind=="SLOT":
            name,*coords=row
            positions[name]=coords
    assert len(frames)==len(positions)==len(samples)==13
    assert set(map(len,samples.values()))=={9}
    assert len({tuple(x) for x in positions.values()})==1
    peak=max(v for row in samples.values() for v in row.values())
    assert peak<.0004
    imgs={}
    for name,info in frames.items():
        imgs[name]=Image.open(out/"frames"/(name+".png")).convert("RGB")
        info["size"]=list(imgs[name].size)
    contrasts={}
    controls={}
    for zoom in (18,8):
        body=Image.open(previous/"frames"/f"BOW_{zoom}_BODY.png").convert("RGB")
        controls[str(zoom)]=differ(imgs[f"ZOOM{zoom}_C0"],Image.open(previous/"frames"/f"BOW_{zoom}_FITTED.png").convert("RGB"))
        assert controls[str(zoom)]["changed_pixels"]==0
        for k in range(5):
            tag=f"ZOOM{zoom}_C{k}"
            contrasts[tag]={"previous_pose":differ(imgs[tag],imgs[f"ZOOM{zoom}_C0"]),
                            "without_bow":differ(imgs[tag],body)}
    for k in (0,1,4):
        tag=f"ZOOM105_C{k}"
        contrasts[tag]={"previous_pose":differ(imgs[tag],imgs["ZOOM105_C0"]),
                        "without_bow":differ(imgs[tag],Image.open(previous/"frames/OVERVIEW_BODY.png").convert("RGB"))}
    render_board(out,imgs)
    key=blind_board(out,previous,imgs)
    data={"engine":engine,"frames":frames,"slot":positions["ZOOM18_C0"],"native_point_readback":117,
          "max_point_error":peak,"previous_near_control":controls,"image_differences":contrasts,
          "blind_key":key}
    (out/"RESULTS.json").write_text(json.dumps(data,ensure_ascii=False,indent=2)+"\n",encoding="UTF-8")
    print(json.dumps({"peak":peak,"contrasts":contrasts,"key":key},ensure_ascii=False))


def render_board(out,imgs):
    canvas=Image.new("RGB",(1320,690),"#f5f0e8")
    d=ImageDraw.Draw(canvas)
    f=lambda n:ImageFont.truetype(FONT,n)
    d.text((28,20),"YC-012A 弓队 · 固定镜头持弓角度实拍",font=f(32),fill="#28241e")
    d.text((29,67),"同一组三名角色，按原指挥相机拍摄，局部等倍率放大",font=f(20),fill="#574b3c")
    labels=("C0 · 上轮挂位","C1 · 估算开口最大","C2","C3","C4 · 较小整体转角")
    for col,label in enumerate(labels):
        d.text((110+241*col,114),label,font=f(19),fill="#28241e")
    for row,zoom in enumerate((18,8)):
        y=153+259*row
        d.text((24,y+6),f"镜头 {zoom}",font=f(21),fill="#28241e")
        for col in range(5):
            focus=(639,346 if zoom==18 else 342)
            crop=imgs[f"ZOOM{zoom}_C{col}"].crop(box(focus,138,135))
            canvas.paste(crop.resize((227,222),Image.Resampling.NEAREST),(107+241*col,y))
    canvas.save(out/"BOW_CAMERA_COMPARE.png")


def blind_board(out,previous,imgs):
    card=[]
    for zoom in (18,8):
        for k in range(5):
            tag=f"ZOOM{zoom}_C{k}"
            card.append((tag,imgs[tag],(639,346 if zoom==18 else 342)))
        for name in ("SPEAR","SHIELD"):
            tag=f"{name}_{zoom}_FITTED"
            card.append((tag,Image.open(previous/"frames"/(tag+".png")).convert("RGB"),(636,345)))
    for k in (0,1,4):
        tag=f"ZOOM105_C{k}"
        card.append((tag,imgs[tag],(687,320)))
    random.Random(261).shuffle(card)
    canvas=Image.new("RGB",(845,730),"#f7f4ed")
    d=ImageDraw.Draw(canvas)
    f=lambda n:ImageFont.truetype(FONT,n)
    d.text((20,15),"兵种装备盲判 · 原图 1∶1 裁片",font=f(25),fill="#28241e")
    d.text((21,54),"每格可选弓队、枪队、刀盾队或无法判断。",font=f(18),fill="#574b3c")
    key={}
    for i,(tag,image,center) in enumerate(card):
        label=chr(65+i)
        x=20+(i%5)*163
        y=88+(i//5)*158
        d.text((x,y),label,font=f(17),fill="#28241e")
        canvas.paste(image.crop(box(center,145,121)),(x,y+25))
        key[label]=tag
    canvas.save(out/"BLIND_SHEET.png")
    return key


if __name__=="__main__":
    main(*map(Path,sys.argv[1:]))
