"""Read native test output and assemble same-camera evidence from the raw PNGs."""
from collections import Counter
import hashlib
import json
from pathlib import Path
import random
import re
import sys

import numpy as np
from PIL import Image, ImageDraw, ImageFont


ROLES = ("BOW","SPEAR","SHIELD")
ZOOMS = (18,8)
FONT = "C:/Windows/Fonts/msyh.ttc"


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def parse(log):
    assert "[YCGEAR] DONE 16" in log and "[runtime error]" not in log
    engine = re.search(r"\[YCGEAR\] BOOT (\S+)",log).group(1)
    frames, slots, deviations = {}, {}, {}
    for line in log.splitlines():
        if "[YCGEAR] " not in line:
            continue
        kind, *args = line.split("[YCGEAR] ", 1)[1].split()
        if kind == "FRAME":
            tag, time, dims = args
            frames[tag] = {"clock":float(time),"callback_dimensions":dims}
        if kind == "SLOT":
            shot, i, x, y, z, number = args
            value = [float(x),float(y),float(z),int(number)]
            slots.setdefault(i,value)
            assert slots[i] == value
        if kind == "MOUNT":
            tag,i,j,point,distance = args
            deviations.setdefault(tag,{})[f"{i}-{j}-{point}"]=float(distance)
    assert len(frames) == 16 and len(slots) == 3
    assert len(deviations) == 9 and {len(row) for row in deviations.values()} == {27}
    maximum = max(x for row in deviations.values() for x in row.values())
    assert maximum<.0004
    return engine, frames, slots, deviations, maximum


def difference(first, second):
    a=np.asarray(first)
    b=np.asarray(second)
    mask=np.any(a!=b,axis=2)
    x = np.argwhere(mask)
    if not len(x):
        return {"pixels":0,"bounds":None}
    ymin,xmin=x.min(axis=0)
    ymax,xmax=x.max(axis=0)
    return {"pixels":len(x),"bounds":[int(xmin),int(ymin),int(xmax+1),int(ymax+1)]}


def centered(bounds,width,height):
    x,y=(bounds[0]+bounds[2])//2,(bounds[1]+bounds[3])//2
    return x-width//2,y-height//2,x+(width+1)//2,y+(height+1)//2


def compose(out, images, deltas):
    canvas=Image.new("RGB",(1370,919),"#f5f0e8")
    d=ImageDraw.Draw(canvas)
    f=lambda n:ImageFont.truetype(FONT,n)
    d.text((27,20),"YC-012A  指挥镜头持具对照",font=f(32),fill="#24211d")
    d.text((28,66),"沿用原槽位与同机位 · 图中局部等倍率放大，原始像素见原图",font=f(19),fill="#514737")
    for i,title in enumerate(("近景 18 · 人物","近景 18 · 持具","最近 8 · 人物","最近 8 · 持具")):
        d.text((111+307*i,113),title,font=f(22),fill="#24211d")
    for r,(role,label) in enumerate(zip(ROLES,("弓队","枪队","刀盾队"))):
        y=154+249*r
        d.text((24,y+8),label,font=f(24),fill="#24211d")
        for j,zoom in enumerate(ZOOMS):
            key=f"{role}_{zoom}"
            bounds=deltas[key]["bounds"]
            if zoom == 8:
                bounds=[bounds[0],bounds[1]-18,bounds[2],bounds[3]-18]
            box=centered(bounds,133,113)
            for k,mode in enumerate(("BODY","FITTED")):
                crop=images[f"{key}_{mode}"].crop(box).resize((286,243),Image.Resampling.NEAREST)
                canvas.paste(crop,(106+307*(j*2+k),y))
    canvas.save(out/"EQUIPPED_CAMERA_COMPARE.png")

    cards=[]
    for zoom in ZOOMS:
        for role in ROLES:
            key=f"{role}_{zoom}"
            cards.extend((key,mode) for mode in ("BODY","FITTED"))
    random.Random(407).shuffle(cards)
    plate=Image.new("RGB",(766,592),"#f6f4ee")
    p=ImageDraw.Draw(plate)
    p.text((21,18),"编队外观盲判 · 原图 1∶1 裁片",font=f(25),fill="#24211d")
    p.text((22,56),"每格可选弓队、枪队、刀盾队或无法判断。",font=f(18),fill="#514737")
    labels={}
    for index,(key,mode) in enumerate(cards):
        code=chr(65+index)
        x=22+(index%4)*184
        y=91+(index//4)*161
        p.text((x,y),code,font=f(17),fill="#24211d")
        crop=images[f"{key}_{mode}"].crop(centered(deltas[key]["bounds"],139,125))
        plate.paste(crop,(x,y+26))
        labels[code]={"group":key.split("_")[0],"zoom":int(key.split("_")[1]),"mode":mode}
    plate.save(out/"BLIND_SHEET.png")
    return labels


def main(out, previous):
    engine, frames, slots, errors, maximum=parse((out/"DORA_EQUIPPED.txt").read_text(encoding="utf-8-sig"))
    for group,raw in enumerate(json.loads((previous/"RESULTS.json").read_bytes())["scene_slots"]["BOW"][:3],1):
        fields=raw.split(":")[1].split(",")
        assert slots[str(group)] == [*(float(x) for x in fields[:3]),int(fields[3])]
    images={}
    for tag, info in frames.items():
        path=out/"frames"/(tag+".png")
        images[tag]=Image.open(path).convert("RGB")
        info["size"]=list(images[tag].size)
        info["sha256"]=digest(path)
    deltas={}
    for key in [f"{role}_{zoom}" for role in ROLES for zoom in ZOOMS]+["OVERVIEW"]:
        deltas[key]=difference(images[key+"_BODY"],images[key+"_FITTED"])
        assert deltas[key]["pixels"]
    correction={str(z):difference(images[f"BOW_{z}_INITIAL"],images[f"BOW_{z}_FITTED"]) for z in ZOOMS}
    previous_png=difference(images["OVERVIEW_BODY"],Image.open(previous/"frames/OVERVIEW_MATCHED.png").convert("RGB"))
    assert previous_png["pixels"]==0
    key=compose(out,images,deltas)
    info={"engine":engine,"slots":slots,"frames":frames,"attachment_points":sum(map(len,errors.values())),
          "attachment_error_peak":maximum,"frame_differences":deltas,"bow_correction_differences":correction,
          "overview_previous_body_comparison":previous_png,"blinded_trial_key":key}
    (out/"RESULTS.json").write_text(json.dumps(info,ensure_ascii=False,indent=2)+"\n",encoding="UTF-8")
    print(json.dumps({"difference":deltas,"correction":correction,"control_points":info["attachment_points"],
                      "max_error":maximum,"key":key},ensure_ascii=False))


if __name__ == "__main__":
    main(*map(Path,sys.argv[1:]))
