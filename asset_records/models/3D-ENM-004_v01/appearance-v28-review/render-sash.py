"""Create same-camera sash and near/far comparison evidence from paired Dora frames."""

import argparse
from hashlib import sha256
import json
from pathlib import Path
import re

import numpy as np
from PIL import Image, ImageDraw, ImageFont


FONT=Path("C:/Windows/Fonts/msyh.ttc")
INK=(47,39,35)
PAPER=(245,242,235)
DESIGN=(("正面","CLOSE_FRONT",(165,318,478,724)),
        ("背面","CLOSE_REAR",(720,318,1045,724)),
        ("左斜侧","CLOSE_OBL",(1274,318,1560,724)))
NEAR=("CLOSE_FRONT","CLOSE_REAR","CLOSE_LEFT","CLOSE_OBL")
FAR=(("HIGH8","8H"),("FAR15","15H −34°"),("FAR15_FRONT","15H 正面"),("FAR15_RIGHT","15H +36°"))
CLIPS=(("WALK_20","步行"),("WALK_50","步行"),("WALK_80","步行"),
       ("BEND_23","屈膝"),("BEND_50","屈膝"),("BEND_77","屈膝"),
       ("CUE_18","示意"),("CUE_35","示意"),("CUE_65","示意"))


def im(frames,view,tag):
    return Image.open(frames/f"{view}_{tag}.png").convert("RGB")


def put(board,picture,box,nearest=False):
    x,y,w,h=box
    factor=min(w/picture.width,h/picture.height)
    mode=Image.Resampling.NEAREST if nearest else Image.Resampling.LANCZOS
    v=picture.resize((round(picture.width*factor),round(picture.height*factor)),mode)
    board.paste(v,(x+(w-v.width)//2,y+(h-v.height)//2))


def design_board(frames,reference,out):
    board=Image.new("RGB",(1090,1110),PAPER)
    draw=ImageDraw.Draw(board)
    large,small=[ImageFont.truetype(str(FONT),n) for n in (31,17)]
    draw.text((25,19),"将领腰封和垂条对照",font=large,fill=INK)
    draw.text((25,61),"参考图为候选。两版 Dora 原帧同机位、同相位、同尺度。",font=small,fill=INK)
    image=Image.open(reference).convert("RGB")
    for col,(title,view,box) in enumerate(DESIGN):
        x=180+294*col
        draw.text((x+90,97),title,font=small,fill=INK)
        put(board,image.crop(box),(x,128,252,288))
        for row,tag in enumerate(("V27","V28")):
            put(board,im(frames,view,tag).crop((413,263,667,539)),(x,445+315*row,252,284))
    for y,label in ((242,"腰封候选图"),(545,"Dora v27"),(860,"Dora v28")):
        draw.text((26,y),label,font=small,fill=INK)
    board.save(out/"SASH_DESIGN_V27_V28.jpg",quality=94,optimize=True)


def side_board(frames,out,log):
    phases={filename:float(b) for filename,a,b in re.findall(
        r"FRAME ([A-Z_0-9]+_V28\.png) ([\d.]+) ([\d.]+)",log.read_text(encoding="utf-8"))
        if abs(float(a)-float(b))<.002}
    board=Image.new("RGB",(1319,878),PAPER)
    draw=ImageDraw.Draw(board)
    large,small=[ImageFont.truetype(str(FONT),n) for n in (31,16)]
    draw.text((24,18),"左侧贴合及动作时相",font=large,fill=INK)
    for column,tag in enumerate(("V27","V28")):
        x=132+column*380
        draw.text((x+65,68),tag.lower(),font=small,fill=INK)
        put(board,im(frames,"CLOSE_LEFT",tag).crop((450,267,625,538)),(x,94,306,274))
    for index,(view,label) in enumerate(CLIPS):
        x=80+137*index
        t=phases[f"{view}_V28.png"]
        draw.text((x,403),f"{label} {t:.3f}",font=small,fill=INK)
        for row,tag in enumerate(("V27","V28")):
            crop=im(frames,view,tag).crop((403,210,681,632))
            put(board,crop,(x,435+211*row,127,196))
    for y,tag in ((513,"v27"),(724,"v28")):
        draw.text((24,y),tag,font=small,fill=INK)
    board.save(out/"SASH_MOTION.jpg",quality=94,optimize=True)


def actor_bounds(raw,empty):
    delta=abs(np.asarray(raw,dtype=np.int16)-np.asarray(empty,dtype=np.int16)).max(axis=2)
    ys,xs=np.where(delta>=8)
    if not len(xs):
        raise ValueError("Empty actor frame")
    return np.array([xs.min(),ys.min(),xs.max()+1,ys.max()+1],dtype=int)


def far_board(frames,out):
    board=Image.new("RGB",(1040,764),PAPER)
    draw=ImageDraw.Draw(board)
    title,small=[ImageFont.truetype(str(FONT),n) for n in (30,16)]
    draw.text((25,18),"腰封在原像素尺寸下的可见性",font=title,fill=INK)
    draw.text((25,61),"原图 1080 × 720，放大图仅用于查看像素。",font=small,fill=INK)
    measurements={}
    for row,(view,label) in enumerate(FAR):
        y=104+row*160
        bg=im(frames,view,"EMPTY")
        upstream=[im(frames,view,v) for v in ("V27","V28")]
        bounds=np.stack([actor_bounds(raw,bg) for raw in upstream])
        size=bounds[:,2:]-bounds[:,:2]
        crop=(*((bounds[:,:2].min(axis=0)-5).tolist()),*((bounds[:,2:].max(axis=0)+5).tolist()))
        old,new=[np.asarray(raw,dtype=np.int16) for raw in upstream]
        diff=abs(old-new).max(axis=2)
        measurements[view]={"bbox_width_height_px":dict(zip(("v27","v28"),size.tolist())),
                            "changed_rgb_max_delta_at_least_8_pixels":int((diff>=8).sum())}
        draw.text((24,y),label,font=small,fill=INK)
        for col,(raw,tag) in enumerate(zip(upstream,("v27","v28"))):
            x=145+col*447
            draw.text((x+90,y),tag,font=small,fill=INK)
            pixels=raw.crop(crop)
            color=raw.getpixel((crop[0]-1,crop[1]-1))
            draw.rectangle((x,y+25,x+408,y+146),fill=color)
            zoom=1.5 if view=="HIGH8" else 3
            for px,fac in ((x+102,1),(x+311,zoom)):
                shape=(round(pixels.width*fac),round(pixels.height*fac))
                enlarged=pixels.resize(shape,Image.Resampling.NEAREST)
                board.paste(enlarged,(px-shape[0]//2,y+85-shape[1]//2))
                draw.text((px+shape[0]//2+7,y+31),f"{fac:g}×",font=small,fill=INK)
    board.save(out/"SASH_DISTANCE.png",optimize=True)
    return measurements


def main():
    p=argparse.ArgumentParser()
    for field in ("frames","reference","log","output"):
        p.add_argument(field,type=Path)
    a=p.parse_args()
    captures=sorted(a.frames.glob("*.png"))
    assert len(captures)==46
    design_board(a.frames,a.reference,a.output)
    side_board(a.frames,a.output,a.log)
    metrics=far_board(a.frames,a.output)
    record={"frames":{file.name:sha256(file.read_bytes()).hexdigest() for file in captures},"distance_pixels":metrics}
    (a.output/"CAPTURES.json").write_text(json.dumps(record,indent=2)+"\n",encoding="utf-8")
    print(metrics)


if __name__=="__main__":
    main()
