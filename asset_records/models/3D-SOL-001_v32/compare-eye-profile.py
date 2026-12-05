
"""Place the eye design beside matched near and whole-character Dora frames."""
from pathlib import Path
import json
import sys
from PIL import Image, ImageDraw, ImageFont

ref,root=map(Path,sys.argv[1:])
cap=json.loads((root/"FOLLOW_CAPTURES.json").read_bytes())["same_pose"]
board=Image.new("RGB",(1136,947),"#ebe6dd")
draw=ImageDraw.Draw(board)
font=lambda size:ImageFont.truetype("C:/Windows/Fonts/msyh.ttc",size)
ink="#282a22"
soft="#5d6156"
def write(x,y,s,size=18,color=ink):
    draw.text((x,y),s,font=font(size),fill=color)
def paste(file,box,x,y,w,h):
    with Image.open(file) as image:
        crop=image.crop(box)
    scale=min(w/crop.width,h/crop.height)
    crop=crop.resize((round(crop.width*scale),round(crop.height*scale)),Image.Resampling.LANCZOS)
    board.paste(crop,(x+(w-crop.width)//2,y+(h-crop.height)//2))
def shot(id,tag):
    return root/"frames"/f"{id}_{tag}.png"

write(24,16,"弓箭手眉眼与虹膜",30)
write(26,60,"项目头脸参考与 Dora 同动作、同机位原帧",16,soft)
for x,tag in ((24,"头脸参考 · 眉眼"),(391,"v31 · 正面"),(758,"v32 · 正面")):
    write(x,104,tag)
paste(ref,(123,173,349,287),24,139,342,181)
for x,version in ((391,"OLD"),(758,"NEW")):
    paste(shot("HEAD_FRONT",version),(430,322,850,482),x,139,342,181)

for y,id,label,box,height in (
    (341,"HEAD_3Q","斜侧近景",(410,187,870,545),201),
    (551,"TURN_FRONT","转头峰值",(410,200,870,565),181),
    (744,"FULL_HIGH","高位持弓全身",(375,13,930,702),181),
):
    write(25,y+36,label,20)
    write(26,y+69,f'{cap[id]["pose"]["t"]:.3f} s',15,soft)
    for x,version in ((391,"OLD"),(758,"NEW")):
        paste(shot(id,version),box,x,y,342,height)
board.save(root/"EYES_COMPARISON.png",optimize=True)
