"""Build the design board and movement contact sheet from native captures."""

import argparse
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFont

FONT = Path("C:/Windows/Fonts/segoeui.ttf")
PAPER = (245, 242, 235)
INK = (47, 40, 36)
CAPTIONS = ("Front", "Left side", "Oblique")
REFERENCE_BOXES = ((171, 10, 382, 476), (503, 10, 659, 476), (1408, 10, 1603, 476))
BLOCKBENCH_CELLS = ((0, 0), (1, 0), (1, 1))
MOTIONS = (("IDLE", "Idle"), ("WALK", "Walk"), ("RAISE", "Raise hand"),
           ("BEND", "Deep bend"), ("CROSS", "Cross arms"), ("CUE", "Command cue"))


def contained(image, size):
    ratio = min(size[0] / image.width, size[1] / image.height)
    return image.resize((round(image.width * ratio), round(image.height * ratio)), Image.Resampling.LANCZOS)


def body_crop(image, indices):
    row_width, row_height = image.width // 2, image.height // 2
    x, y = [a*b for a,b in zip(indices,(row_width,row_height))]
    cell = image.crop((x, y, x + row_width, y + row_height))
    background = cell.getpixel((0,row_height-1))
    ImageDraw.Draw(cell).rectangle((0,0,95,24),fill=background)
    pixels = np.asarray(cell, dtype=np.int16)
    marks = np.max(abs(pixels - pixels[-1,0,:]), axis=2) > 10
    yy, xx = np.where(marks)
    assert len(xx)
    return cell.crop((max(0,int(xx.min())-3), max(0,int(yy.min())-3),
                      min(row_width,int(xx.max())+4), min(row_height,int(yy.max())+4)))


def create_design(reference, previous, current, dest):
    board = Image.new("RGB", (1050, 1064), PAPER)
    draw = ImageDraw.Draw(board)
    title, label = [ImageFont.truetype(str(FONT), s) for s in (30,18)]
    draw.text((28,20),"Commander design and Blockbench model",fill=INK,font=title)
    draw.text((28,62),"Display height normalized for comparing proportions  /  Designer reference is pending review",
              fill=INK,font=label)
    art = Image.open(reference).convert("RGB")
    source = [Image.open(p).convert("RGB") for p in (previous,current)]
    groups = [[art.crop(box) for box in REFERENCE_BOXES]] + [
        [body_crop(image, indices) for indices in BLOCKBENCH_CELLS] for image in source
    ]
    for i, label_text in enumerate(CAPTIONS):
        draw.text((300+i*275,96),label_text,fill=INK,font=label,anchor="mt")
    for row,(name,views) in enumerate(zip(("Design draft","Blockbench v24","Blockbench v25"),groups)):
        y = 125 + row*307
        draw.text((28,y+105),name,font=label,fill=INK)
        for i,view in enumerate(views):
            center = 300+i*275
            draw.rectangle((center-111,y,center+111,y+285),fill=(235,230,221))
            resized = contained(view,(208,270))
            board.paste(resized,(center-resized.width//2,y+(285-resized.height)//2))
    board.save(dest/"DESIGN_V24_V25.jpg",quality=93,optimize=True)


def create_motion(frames, dest):
    board = Image.new("RGB",(1270,478),PAPER)
    draw=ImageDraw.Draw(board)
    title,label=[ImageFont.truetype(str(FONT),s) for s in (28,16)]
    draw.text((22,15),"Dora motion comparison / V24 above, V25 below",fill=INK,font=title)
    for i,(file,caption) in enumerate(MOTIONS):
        x=22+i*206
        draw.text((x,58),caption,fill=INK,font=label)
        for n,version in enumerate(("V24","V25")):
            capture=Image.open(frames/f"{file}_{version}.png").convert("RGB")
            crop=capture.crop((190,23,450,490))
            thumb=contained(crop,(201,183))
            y=82+195*n
            draw.rectangle((x,y,x+196,y+183),fill=capture.getpixel((40,225)))
            board.paste(thumb,(x+(196-thumb.width)//2,y))
    board.save(dest/"DORA_MOTION.jpg",quality=93,optimize=True)


def main():
    parser=argparse.ArgumentParser()
    for field in ("reference","previous","current","frames","dest"):
        parser.add_argument(field,type=Path)
    args=parser.parse_args()
    create_design(args.reference,args.previous,args.current,args.dest)
    create_motion(args.frames,args.dest)


if __name__ == "__main__":
    main()
