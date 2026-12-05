"""Make a front-view design comparison and paired in-engine motion evidence."""
import json
from pathlib import Path
import sys
from PIL import Image,ImageDraw,ImageFont

folder,design=map(Path,sys.argv[1:])
font=lambda size: ImageFont.truetype("C:/Windows/Fonts/msyh.ttc",size)
clock=json.loads((folder/"FOLLOW_CAPTURES.json").read_bytes())["same_pose"]
f=folder/"frames"
paper="#eee8df"
ink="#262b29"
def tile(im,box,maximum):
    r=im.width/1280
    a=im.crop(tuple(round(v*r) for v in box))
    a.thumbnail(maximum,Image.Resampling.LANCZOS)
    return a
record=Image.new("RGB",(1100,432),paper)
d=ImageDraw.Draw(record)
d.text((25,18),"守望·永昌 / 站姿中线与短袄侧开",fill=ink,font=font(29))
d.text((26,63),"设计稿和 Dora 正面实拍。按各自腰带宽度近似对齐，图中为局部裁切。",fill="#505753",font=font(17))
for x,label in ((27,"项目正面参考"),(378,"v17 · 原中缝"),(735,"v18 · 收窄中缝")):
    d.text((x,110),label,fill=ink,font=font(22))
with Image.open(design) as src:
    cropped=src.crop((83,210,317,411))
    cropped=cropped.resize((round(cropped.width*1.37),round(cropped.height*1.37)),Image.Resampling.LANCZOS)
    record.paste(cropped,(27,145))
for x,variant in ((378,"OLD"),(735,"NEW")):
    with Image.open(f/f"IDLE_{variant}.png") as image:
        crop=tile(image,(495,296,783,511),(335,260))
        crop=crop.resize((round(crop.width*1.08),round(crop.height*1.08)),Image.Resampling.LANCZOS)
        record.paste(crop,(x,145))
record.save(folder/"CENTER_REFERENCE_COMPARE.png",optimize=True)

canvas=Image.new("RGB",(1000,738),paper)
d=ImageDraw.Draw(canvas)
d.text((25,18),"中缝修正后的动作对照",fill=ink,font=font(28))
d.text((211,66),"v17 · 原中缝",fill=ink,font=font(20))
d.text((600,66),"v18 · 收窄中缝",fill=ink,font=font(20))
for i,(key,label,box) in enumerate((("WALK_FORWARD","步行 · 斜侧",(425,253,865,482)),
   ("BEND_FRONT","单膝 · 正面",(419,257,859,486)),("DEEP_FRONT","深屈膝 · 正面",(419,257,859,486)))):
    y=103+i*205
    d.text((26,y+17),label,fill=ink,font=font(19))
    entry=clock[key]["pose"]
    d.text((26,y+52),f"{entry['clip']} {entry['t']:.3f} s",fill="#505753",font=font(14))
    for x,variant in ((211,"OLD"),(600,"NEW")):
        with Image.open(f/f"{key}_{variant}.png") as im:
            canvas.paste(tile(im,box,(375,182)),(x,y))
canvas.save(folder/"CENTER_MOTION_COMPARE.png",optimize=True)

