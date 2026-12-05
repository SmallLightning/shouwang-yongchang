"""Render same-pixel-scale comparisons across tactical azimuths."""

import argparse
import json
import os
from pathlib import Path
import sys

import numpy as np
from PIL import Image, ImageDraw, ImageFont

LIBRARY = Path(os.getenv("YC_ANALYSIS_DIR", Path(__file__).resolve().parents[1] / "comparison-enm003-v01"))
sys.path.insert(0,str(LIBRARY))
from analyze import extract

LABELS = {
    "ENM003":"ENM-003 Elite",
    "ENM004":"ENM-004 v25",
    "ENM004_V26":"ENM-004 v26",
}
MAIN = ("CLOSE","LOW3","HIGH8","FAR15","MAX45")
FAR = ("FAR15","FAR15_FRONT","FAR15_RIGHT","FAR15_REAR")
SHOTS = {
    "CLOSE":"Close / 15 deg",
    "LOW3":"3H / 42 deg",
    "HIGH8":"8H / 56 deg",
    "FAR15":"15H / yaw -34",
    "FAR15_FRONT":"15H / yaw 0",
    "FAR15_RIGHT":"15H / yaw +36",
    "FAR15_REAR":"15H / yaw +146",
    "MAX45":"45H / yaw -34",
}
YAW_BLIND_ORDER = {
    "FAR15":("ENM003","ENM004_V26"),
    "FAR15_FRONT":("ENM004_V26","ENM003"),
    "FAR15_RIGHT":("ENM003","ENM004_V26"),
    "FAR15_REAR":("ENM004_V26","ENM003"),
    "MAX45":("ENM004_V26","ENM003"),
}
SOURCE_FONT=Path("C:/Windows/Fonts/segoeui.ttf")
INK=(45,41,38)
PAPER=(246,243,237)


def get_frame_set(frames):
    data={}
    for view in SHOTS:
        background_file=frames/f"DRAPERY_{view}_EMPTY.png"
        background=np.asarray(Image.open(background_file).convert("RGB"),dtype=np.int16)
        data[view]={r:extract(frames,f"DRAPERY_{view}_{r}",background) for r in LABELS}
    return data


def native_pair(board, data, roles, view, top, row_height, labelled, zoom):
    draw=ImageDraw.Draw(board)
    font=ImageFont.truetype(str(SOURCE_FONT),16)
    bounds=[data[view][role][2]["bbox_xyxy_exclusive"] for role in roles]
    l,t,r,b=[operation(values) for values,operation in zip(zip(*bounds),(min,min,max,max))]
    original_bounds=(l-5,t-4,r+5,b+4)
    padding=26
    width=(board.width-(len(roles)+1)*padding)//len(roles)
    draw.text((padding,top),SHOTS[view],font=font,fill=INK)
    for index,role in enumerate(roles):
        image,_,measured=data[view][role]
        x=padding + index*(width+padding)
        label=f"{LABELS[role]}  /  {measured['height_px']} px" if labelled else "AB"[index]
        draw.text((x+150,top),label,font=font,fill=INK)
        crop=image.crop(original_bounds)
        bg=image.getpixel((l-7,t-5))
        draw.rectangle((x,top+25,x+width,top+25+row_height),fill=bg)
        if view == "CLOSE":
            panels=((width//2,.44),)
        elif view == "LOW3":
            panels=((width//2,1),)
        else:
            panels=((width//4,1),(3*width//4,zoom))
        for center,factor in panels:
            scale=Image.Resampling.NEAREST if factor>=1 else Image.Resampling.LANCZOS
            thumb=crop.resize((round(crop.width*factor),round(crop.height*factor)),scale)
            board.paste(thumb,(x+center-thumb.width//2,top+25+(row_height-thumb.height)//2))
            draw.text((x+center+thumb.width//2+9,top+32),f"{factor:g}x",font=font,fill=INK)


def draw_board(path, data, views, blind=False):
    sizes={view:((296,.44) if view=="CLOSE" else (216,1) if view=="LOW3"
                 else (162,2) if view=="HIGH8" else (128,4) if view=="MAX45" else (136,3)) for view in views}
    width=1090
    board=Image.new("RGB",(width,104+sum(sizes[v][0]+39 for v in views)),PAPER)
    draw=ImageDraw.Draw(board)
    title=ImageFont.truetype(str(SOURCE_FONT),30)
    small=ImageFont.truetype(str(SOURCE_FONT),16)
    title_text="Identity at tactical scale" if blind else "Dora / same camera and render scale"
    draw.text((26,18),title_text,font=title,fill=INK)
    draw.text((26,56),"Crops from 1080 x 720 frames  /  Original-scale panels indicated as 1x",
              font=small,fill=INK)
    top=91
    for view in views:
        height,zoom=sizes[view]
        roles=YAW_BLIND_ORDER[view] if blind else tuple(LABELS)
        native_pair(board,data,roles,view,top,height,not blind,zoom)
        top+=height+39
    board.save(path,optimize=True)


def main():
    parser=argparse.ArgumentParser()
    parser.add_argument("frames",type=Path)
    parser.add_argument("destination",type=Path)
    args=parser.parse_args()
    data=get_frame_set(args.frames)
    draw_board(args.destination/"DORA_SCALES_V26.png",data,MAIN)
    draw_board(args.destination/"DORA_YAW_V26.png",data,FAR)
    draw_board(args.destination/"BLIND_YAW.png",data,(*FAR,"MAX45"),blind=True)
    raw={view:{label:data[view][label][2] for label in LABELS} for view in SHOTS}
    (args.destination/"READABILITY_V26.json").write_text(json.dumps(raw,indent=2)+"\n",encoding="utf-8")
    for view, roles in raw.items():
        print(view, [(label,r["width_px"],r["height_px"]) for label,r in roles.items()])


if __name__ == "__main__":
    main()
