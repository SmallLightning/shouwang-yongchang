"""Compose labeled crops of the reference and unmodified native screenshots."""
from pathlib import Path
import sys
from PIL import Image, ImageDraw, ImageFont, ImageOps

ref, folder = map(Path, sys.argv[1:])
frames = folder / "frames"
board = Image.open(ref).convert("RGB")
back = "#f4f0e8"
ink = "#22241d"
face = ImageFont.truetype("C:/Windows/Fonts/msyh.ttc", 18)
head = ImageFont.truetype("C:/Windows/Fonts/msyhbd.ttc", 24)
cell=(460,428)
pad=18

def photograph(key, box):
    return Image.open(frames/(key+".png")).convert("RGB").crop(box)

def panel(rows, labels, dest):
    total=(len(labels)*cell[0]+(len(labels)+1)*pad, len(rows)*(cell[1]+60)+pad+38)
    picture=Image.new("RGB",total,back)
    draw=ImageDraw.Draw(picture)
    for col,name in enumerate(labels):
        draw.text((pad+col*(cell[0]+pad),10),name,font=head,fill=ink)
    for row,(caption,images) in enumerate(rows):
        top=42+row*(cell[1]+60)
        draw.text((pad,top+7),caption,font=face,fill=ink)
        for col,card in enumerate(images):
            item=ImageOps.contain(card,cell,Image.Resampling.LANCZOS)
            x=pad+col*(cell[0]+pad)+(cell[0]-item.width)//2
            y=top+36+(cell[1]-item.height)//2
            picture.paste(item,(x,y))
    picture.save(folder/dest)

def pair(key,box):
    return [photograph(key+"_"+variant,box) for variant in ("OLD","NEW")]

panel([
    ("正面衣装", [board.crop((48,44,349,442))]+pair("FRONT",(428,160,859,582))),
    ("右侧衣装", [board.crop((691,45,954,423))]+pair("RIGHT",(533,146,887,529))),
], ("衣装设计候选稿", "v06 · Dora 实拍", "v07 · Dora 实拍"), "JACKET_REFERENCE_COMPARE.png")

panel([
    ("后视 · Idle", pair("REAR",(398,150,885,608))),
    ("跨步 · Walk", pair("WALK",(403,145,880,630))),
    ("抬臂 · RaiseHand", pair("RAISE",(416,90,900,565))),
    ("交叉臂 · CrossArms", pair("CROSS",(414,147,875,593))),
], ("v06 · Dora 实拍", "v07 · Dora 实拍"), "JACKET_MOTION_COMPARE.png")
