
"""Layout of the head reference and matched runtime views. Crops retain aspect ratio."""
from pathlib import Path
import json
import sys
from PIL import Image, ImageDraw, ImageFont

reference,evidence=map(Path,sys.argv[1:])
canvas=Image.new("RGB",(1160,1155),"#ebe6dd")
draw=ImageDraw.Draw(canvas)
typeface="C:/Windows/Fonts/msyh.ttc"
dark="#292b24"
muted="#585d52"
def label(x,y,text,size=18,color=dark):
    draw.text((x,y),text,font=ImageFont.truetype(typeface,size),fill=color)
def paste(file,box,x,y,w,h):
    with Image.open(file) as original:
        crop=original.crop(box)
    scale=min(w/crop.width,h/crop.height)
    crop=crop.resize((round(crop.width*scale),round(crop.height*scale)),Image.Resampling.LANCZOS)
    canvas.paste(crop,(x+(w-crop.width)//2,y+(h-crop.height)//2))
cap=json.loads((evidence/"FOLLOW_CAPTURES.json").read_bytes())["same_pose"]
def pose(tag,version):
    return evidence/"frames"/f"{tag}_{version}.png"

label(24,18,"弓箭手下颌与鼻梁",29)
label(26,62,"头脸参考与 Dora 同一动作、同一机位原帧",16,muted)
for x,tag in ((24,"头脸参考 · 正面"),(398,"v30 · 正面"),(770,"v31 · 正面")):
    label(x,109,tag)
paste(reference,(68,28,390,413),24,144,347,326)
for x,version in ((398,"OLD"),(770,"NEW")):
    paste(pose("HEAD_FRONT",version),(404,85,880,685),x,144,348,326)
for x,tag in ((24,"头脸参考 · 侧面"),(398,"v30 · 侧面"),(770,"v31 · 侧面")):
    label(x,491,tag)
paste(reference,(484,28,837,407),24,526,347,293)
for x,version in ((398,"OLD"),(770,"NEW")):
    paste(pose("HEAD_RIGHT",version),(411,84,950,686),x,526,348,293)

label(26,852,"持弓全身 · 正面",20)
label(26,885,f'{cap["FULL_FRONT"]["pose"]["t"]:.3f} s',16,muted)
for x,version in ((398,"OLD"),(770,"NEW")):
    paste(pose("FULL_FRONT",version),(384,28,898,701),x,836,348,301)

canvas.save(evidence/"HEAD_PROFILE_COMPARISON.png",optimize=True)
