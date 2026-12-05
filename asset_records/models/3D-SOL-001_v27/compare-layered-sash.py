
"""Lay out the source illustration and same-camera Dora comparison crops."""
import json
from pathlib import Path
import sys

from PIL import Image, ImageDraw, ImageFont
import numpy as np

reference, evidence=map(Path,sys.argv[1:])
measure=json.loads((evidence/"FOLLOW_CAPTURES.json").read_bytes())["same_pose"]
canvas=Image.new("RGB",(1120,795),"#ece8df")
draw=ImageDraw.Draw(canvas)
font=lambda pixels:ImageFont.truetype("C:/Windows/Fonts/msyh.ttc",pixels)
ink="#272b24"
quiet="#586057"

def add(photo,box,x,y,width,height):
    crop=photo.crop(box)
    crop=crop.resize((width,height),Image.Resampling.LANCZOS)
    canvas.paste(crop,(x,y))

draw.text((29,17),"弓箭手腰带布层",font=font(29),fill=ink)
draw.text((30,61),"参考稿局部与 Dora 同动作、同机位原帧",font=font(16),fill=quiet)
headings=("衣装参考稿 · 正面","v26 · 单层浅色","v27 · 浅麻搭接与深褐底层")
for x,tag in zip((29,396,763),headings,strict=True):
    draw.text((x,99),tag,font=font(19),fill=ink)

with Image.open(reference) as art:
    add(art,(111,186,290,303),29,133,330,215)
for x,ver in ((396,"OLD"),(763,"NEW")):
    with Image.open(evidence/"frames"/f"IDLE_FRONT_{ver}.png") as art:
        add(art,(472,252,805,469),x,133,330,215)

poses=[
    ("IDLE_LEFT","站姿左斜侧",(478,288,813,430)),
    ("IDLE_REAR","站姿背面",(480,283,815,425)),
    ("BEND_FRONT","普通单膝正面",(472,290,807,432)),
]
for i,(name,label,box) in enumerate(poses):
    y=366+i*140
    draw.text((30,y+34),label,font=font(19),fill=ink)
    draw.text((31,y+66),f'{measure[name]["pose"]["t"]:.3f} s',font=font(16),fill=quiet)
    for x,ver in ((396,"OLD"),(763,"NEW")):
        with Image.open(evidence/"frames"/f"{name}_{ver}.png") as art:
            add(art,box,x,y,330,139)

canvas.save(evidence/"SASH_COMPARISON.png",optimize=True)

def frame(name):
    with Image.open(evidence/"frames"/f"{name}.png") as src:
        return np.asarray(src.convert("RGB"))

old,new=(frame("IDLE_FRONT_"+version) for version in ("OLD","NEW"))
region=[550,332,730,369]
x0,y0,x1,y1=region
a=old[y0:y1,x0:x1].astype(int)
b=new[y0:y1,x0:x1].astype(int)
difference=np.any(a!=b,axis=2)
warm=(b[:,:,0]-b[:,:,1]>16)&(b[:,:,1]-b[:,:,2]>8)&(b[:,:,0]<190)&(b[:,:,0]>100)
visible=warm & difference & (a[:,:,0]>201)
y,x=np.where(visible)
data={"front_idle_phase":measure["IDLE_FRONT"]["pose"]["t"],"analysis_region":region,
      "newly_visible_brown_pixels":int(visible.sum()),
      "brown_pixels_box":[int(x.min()+x0),int(y.min()+y0),int(x.max()+x0),int(y.max()+y0)] if x.size else [],
      "visible_brown_columns":int(np.count_nonzero(visible.any(axis=0))),
      "definition":"New warm-brown pixels within the centered waist ROI that replace light pixels, same-pose RGB."}
(evidence/"SASH_VISIBILITY.json").write_text(json.dumps(data,indent=2)+"\n",encoding="utf-8")
