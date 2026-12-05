
"""Show both project references and matched Dora captures for the relocated waist tie."""
import json
from pathlib import Path
import sys

from PIL import Image, ImageDraw, ImageFont

main, clothes, evidence=map(Path,sys.argv[1:])
captures=json.loads((evidence/"FOLLOW_CAPTURES.json").read_bytes())["same_pose"]
canvas=Image.new("RGB",(1180,884),"#ece8df")
draw=ImageDraw.Draw(canvas)
font=lambda px:ImageFont.truetype("C:/Windows/Fonts/msyh.ttc",px)
head="#292c23"
dim="#5e6257"

def title(where,text,size=18,color=head):
    draw.text(where,text,font=font(size),fill=color)

def crop(path,region,x,y,w,h):
    with Image.open(path) as image:
        part=image.crop(region)
    r=min(w/part.width,h/part.height)
    part=part.resize((round(part.width*r),round(part.height*r)),Image.Resampling.LANCZOS)
    canvas.paste(part,(x+(w-part.width)//2,y+(h-part.height)//2))

title((27,18),"弓箭手短带与长带比例",28)
title((28,61),"项目参考与同动作、同机位的 Dora 原帧局部",16,dim)
for x,label in ((28,"总览参考 · 正面"),(315,"衣装参考 · 正面"),(602,"v28 · 站姿正面"),(889,"v29 · 站姿正面")):
    title((x,105),label)
crop(main,(193,235,311,371),28,138,258,211)
crop(clothes,(104,214,300,411),315,138,258,211)
for x,ver in ((602,"OLD"),(889,"NEW")):
    crop(evidence/"frames"/f"IDLE_FRONT_{ver}.png",(498,284,782,538),x,138,258,211)

for row,(pose,label,box) in enumerate([
    ("IDLE_RIGHT","站姿右斜侧",(456,281,827,516)),
    ("DEEP_FRONT","深屈正面",(455,275,818,458)),
    ("WALK_STEP","步行右斜侧",(453,276,824,530)),
]):
    y=365+row*171
    title((27,y+23),label,20)
    title((28,y+58),f"{captures[pose]['pose']['t']:.3f} s",16,dim)
    for x,ver in ((260,"OLD"),(699,"NEW")):
        crop(evidence/"frames"/f"{pose}_{ver}.png",box,x,y,402,165)

canvas.save(evidence/"SASH_LENGTH_COMPARISON.png",optimize=True)
