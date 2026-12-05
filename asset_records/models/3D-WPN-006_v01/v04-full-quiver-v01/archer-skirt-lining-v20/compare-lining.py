"""Lay out actual side-view screenshots and the matching design detail."""
from pathlib import Path
import json
import sys

from PIL import Image,ImageDraw,ImageFont

root,ref=map(Path,sys.argv[1:])
font=lambda n:ImageFont.truetype("C:/Windows/Fonts/msyh.ttc",n)
frames=root/"frames"
plan=[
 ("IDLE_RIGHT","站姿右侧",(449,252,828,489)),
 ("WALK_FORWARD","步行右侧",(447,260,826,497)),
 ("WALK_BACK","步行左侧",(447,260,826,497)),
 ("DEEP_R","深屈右侧",(431,252,821,487)),
]
paper="#eee7dd"
ink="#292d2b"
out=Image.new("RGB",(1030,890),paper)
draw=ImageDraw.Draw(out)
draw.text((24,14),"守望·永昌 / 侧开口内的裤装底色",font=font(27),fill=ink)
draw.text((196,63),"v19 · 胯布深绿",font=font(20),fill=ink)
draw.text((605,63),"v20 · 沿用灰褐裤色",font=font(20),fill=ink)
phase=json.loads((root/"FOLLOW_CAPTURES.json").read_bytes())["same_pose"]
for i,(key,label,box) in enumerate(plan):
    y=95+i*195
    draw.text((24,y+22),label,font=font(19),fill=ink)
    pose=phase[key]["pose"]
    draw.text((24,y+49),f"{pose['clip']} · {pose['t']:.3f} s",font=font(13),fill="#545b56")
    for x,variant in ((196,"OLD"),(605,"NEW")):
        with Image.open(frames/f"{key}_{variant}.png") as im:
            scale=im.width/1280
            photo=im.crop(tuple(round(p*scale) for p in box))
            photo.thumbnail((391,182),Image.Resampling.LANCZOS)
            out.paste(photo,(x,y))
out.save(root/"GORE_MOTION_COMPARE.png",optimize=True)

board=Image.new("RGB",(1110,437),paper)
draw=ImageDraw.Draw(board)
draw.text((24,16),"步行时的侧开口 / 相同方向的局部对照",font=font(27),fill=ink)
draw.text((25,59),"左图为团队参考中的跨步姿势。Dora 两帧的机位和动画时点相同。",font=font(16),fill="#505652")
for x,name in ((24,"参考稿 · 跨步侧开"),(382,"v19 · 胯布深绿"),(740,"v20 · 沿用灰褐裤色")):
    draw.text((x,99),name,font=font(19),fill=ink)
with Image.open(ref) as im:
    crop=im.crop((677,576,961,787))
    crop.thumbnail((324,250),Image.Resampling.LANCZOS)
    board.paste(crop,(24,150))
for x,variant in ((382,"OLD"),(740,"NEW")):
    with Image.open(frames/f"WALK_BACK_{variant}.png") as im:
        scale=im.width/1280
        crop=im.crop(tuple(round(v*scale) for v in (486,290,782,501)))
        crop.thumbnail((328,245),Image.Resampling.LANCZOS)
        board.paste(crop,(x,150))
board.save(root/"GORE_REFERENCE_COMPARE.png",optimize=True)

