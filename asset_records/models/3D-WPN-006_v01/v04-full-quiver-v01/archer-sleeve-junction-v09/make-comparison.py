"""Create paired crops of the native screenshots and quantify selected cuff lining regions."""
import json
from pathlib import Path
import sys

import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageOps

folder, reference=map(Path,sys.argv[1:])
origin=Image.open(reference).convert("RGB")
small=ImageFont.truetype("C:/Windows/Fonts/msyh.ttc",18)
large=ImageFont.truetype("C:/Windows/Fonts/msyhbd.ttc",24)
bg="#f3eee4"
ink="#282b22"
def frame(key,variant):
    return Image.open(folder/"frames"/f"{key}_{variant}.png").convert("RGB")

def board(rows,labels,out):
    width,height=398,317
    margin=18
    result=Image.new("RGB",((width+margin)*len(labels)+margin,365*len(rows)+52),bg)
    pen=ImageDraw.Draw(result)
    for i,cap in enumerate(labels):
        pen.text((margin+i*(width+margin),11),cap,fill=ink,font=large)
    for row,(caption,inputs) in enumerate(rows):
        top=47+365*row
        pen.text((margin,top),caption,fill=ink,font=small)
        for i,item in enumerate(inputs):
            current=ImageOps.contain(item,(width,height),Image.Resampling.LANCZOS)
            x=margin+i*(width+margin)+(width-current.width)//2
            result.paste(current,(x,top+30+(height-current.height)//2))
    result.save(folder/out)

def double(key,box):
    return [frame(key,tag).crop(box) for tag in ("OLD","NEW")]

board([
    ("交叉臂 · 右斜袖口",[origin.crop((362,567,589,800))]+double("CROSS_R",(602,259,820,464))),
    ("交叉臂 · 左斜袖口",[origin.crop((362,567,589,800))]+double("CROSS_L",(454,258,665,495))),
],("衣装候选稿 · 屈肘细节","v08 · Dora 实拍","v09 · Dora 实拍"),"SLEEVE_DETAIL_COMPARE.png")
board([
    ("待机 · 肩颈和袖顶",double("STAND_HIGH",(434,166,857,481))),
    ("交叉臂 · 低机位",double("CROSS_LOW",(431,159,822,493))),
    ("抬臂 · 斜视",double("RAISE_L",(393,173,885,516))),
    ("步行 · 斜视",double("WALK",(398,172,876,588))),
],("v08 · Dora 实拍","v09 · Dora 实拍"),"SLEEVE_MOTION_COMPARE.png")

# Fixed regions around the old exposed cuff lining in the matched pictures.
# RGB threshold marks the visible green in these regions, not depth or contact pressure.
regions={"CROSS_R":[695,353,750,418], "CROSS_L":[517,394,577,438], "CROSS_LOW":[687,281,737,344]}
results={}
for key,box in regions.items():
    row={"pixel_crop_xyxy":box}
    for variant in ("OLD","NEW"):
        im=np.asarray(frame(key,variant).crop(box),dtype=np.int16)
        r,g,b=np.moveaxis(im,2,0)
        row[variant]={"green_pixels":int(np.sum((g-r>=8)&(g-b>=9))),
           "warm_skin_pixels":int(np.sum((r-g>=18)&(g-b>=12)&(r>=125)&(b<=182)))}
    results[key]=row
(folder/"CUFF_PHOTO_SAMPLES.json").write_text(json.dumps({"rule":"Green G-R>=8 and G-B>=9; warm skin R-G>=18, G-B>=12, R>=125, B<=182.",
    "captures":results},indent=2)+"\n",encoding="utf-8")
