"""Build crown-review boards from exact paired Dora captures."""

import argparse
from hashlib import sha256
import json
from pathlib import Path

import numpy as np
from PIL import Image,ImageDraw,ImageFont

FONT=Path("C:/Windows/Fonts/msyh.ttc")
BG=(246,242,235)
INK=(43,37,34)
VIEWS=(("正面","CLOSE_FRONT",(179,88,370,268)),
       ("左侧","CLOSE_LEFT",(512,89,645,267)),
       ("左斜侧","CLOSE_OBL",(1415,83,1601,268)))
TESTS=(("RAISE_50","抬手"),("CROSS_50","抱臂"),("CUE_35","示意"),("BEND_50","屈膝"))
REGION=(410,158,671,382)


def frame(frames,kind,version):
    return Image.open(frames/f"{kind}_{version}.png").convert("RGB")


def place(canvas,image,x,y,width,height):
    size=image.size
    k=min(width/size[0],height/size[1])
    picture=image.resize((round(size[0]*k),round(size[1]*k)),Image.Resampling.LANCZOS)
    canvas.paste(picture,(x+(width-picture.width)//2,y+(height-picture.height)//2))


def review(frames,ref,dest):
    board=Image.new("RGB",(1140,952),BG)
    draw=ImageDraw.Draw(board)
    big,sm=[ImageFont.truetype(str(FONT),s) for s in (33,18)]
    draw.text((26,20),"将领肩冠近景对照",font=big,fill=INK)
    draw.text((26,68),"参考为候选设计。v28 和 v29 来自同机位、同尺度、同相位 Dora 原帧。",font=sm,fill=INK)
    draft=Image.open(ref).convert("RGB")
    for col,(label,view,crop) in enumerate(VIEWS):
        x=142+325*col
        draw.text((x+100,106),label,font=sm,fill=INK)
        place(board,draft.crop(crop),x,145,299,237)
        for row,tag in enumerate(("V28","V29")):
            place(board,frame(frames,view,tag).crop(REGION),x,410+258*row,299,237)
    for y,label in ((240,"候选参考"),(501,"Dora v28"),(760,"Dora v29")):
        draw.text((24,y),label,font=sm,fill=INK)
    board.save(dest/"CROWN_DESIGN_V28_V29.jpg",quality=94,optimize=True)


def movement(frames,dest):
    b=Image.new("RGB",(1200,655),BG)
    d=ImageDraw.Draw(b)
    big,sm=[ImageFont.truetype(str(FONT),s) for s in (32,18)]
    d.text((25,19),"肩袖动作对照",font=big,fill=INK)
    d.text((25,67),"每列两版实际播放相位相同。",font=sm,fill=INK)
    for i,(file,label) in enumerate(TESTS):
        x=77+276*i
        d.text((x+20,103),label,font=sm,fill=INK)
        for row,tag in enumerate(("V28","V29")):
            place(b,frame(frames,file,tag).crop((369,95,705,440)),x,138+248*row,258,233)
    d.text((18,224),"v28",font=sm,fill=INK)
    d.text((18,479),"v29",font=sm,fill=INK)
    b.save(dest/"CROWN_MOTION.jpg",quality=94,optimize=True)


def stats(frames):
    report={}
    roi=(410,158,671,320)
    for name in ("CLOSE_FRONT","CLOSE_LEFT","CLOSE_REAR","CLOSE_OBL","HIGH8","FAR15_FRONT"):
        bg=np.asarray(frame(frames,name,"EMPTY"),dtype=np.int16)
        old,new=[np.asarray(frame(frames,name,tag),dtype=np.int16) for tag in ("V28","V29")]
        boxes=[]
        for raw in (old,new):
            mask=abs(raw-bg).max(axis=2)>=8
            y,x=np.where(mask)
            boxes.append([int(x.max()-x.min()+1),int(y.max()-y.min()+1)])
        delta=abs(new-old).max(axis=2)>=8
        x0,y0,x1,y1=roi
        report[name]={"old_new_width_height_px":boxes,
                      "all_changed_pixels_at_threshold_8":int(delta.sum()),
                      "near_crown_crop_changed_pixels_at_threshold_8":int(delta[y0:y1,x0:x1].sum())}
    return report


def main():
    parser=argparse.ArgumentParser()
    for term in ("frames","reference","destination"):
        parser.add_argument(term,type=Path)
    a=parser.parse_args()
    originals=sorted(a.frames.glob("*.png"))
    assert len(originals)==50
    review(a.frames,a.reference,a.destination)
    movement(a.frames,a.destination)
    packet={"frame_hash":{p.name:sha256(p.read_bytes()).hexdigest() for p in originals},
            "pose_pixel_statistics":stats(a.frames)}
    (a.destination/"CAPTURES.json").write_text(json.dumps(packet,indent=2)+"\n",encoding="utf-8")
    print(packet["pose_pixel_statistics"])


if __name__=="__main__":
    main()
