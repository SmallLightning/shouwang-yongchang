"""Build a pose comparison board and synchronized preview from actual Dora captures."""

import argparse
from hashlib import sha256
import json
import re
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFont


FONT=Path("C:/Windows/Fonts/msyh.ttc")
PAPER=(246,243,237)
INK=(43,39,36)
PHASES=(125,250,375,500,625,750,875)
CROP=(172,48,548,493)
ROWS=(("OBL","斜前"),("SIDE","侧面"))


def picture(frames,view,phase,version):
    path=frames/f"{view}_{phase:03d}_{version}.png"
    with Image.open(path) as image:
        return image.convert("RGB").crop(CROP)


def panel(image,width,height):
    width0,height0=image.size
    factor=min(width/width0,height/height0)
    return image.resize((round(width0*factor),round(height0*factor)),Image.Resampling.LANCZOS)


def save_peak(frames,out):
    board=Image.new("RGB",(1040,881),PAPER)
    draw=ImageDraw.Draw(board)
    large,small=[ImageFont.truetype(str(FONT),size) for size in (31,18)]
    draw.text((29,19),"将领深屈膝峰值对照",font=large,fill=INK)
    draw.text((29,64),"Dora 1.10.2.17 · 0.500001 秒 · 每组保留原机位和画面尺度",font=small,fill=INK)
    for row,(view,label) in enumerate(ROWS):
        y=123+row*367
        draw.text((29,y+106),label,font=small,fill=INK)
        for column,version in enumerate(("V26","V27")):
            x=115+column*438
            draw.text((x,y-25),version.lower(),font=small,fill=INK)
            image=panel(picture(frames,view,500,version),387,330)
            board.paste(image,(x,y))
    board.save(out/"DEEPBEND_PEAK.jpg",quality=94,optimize=True)


def save_sequence(frames,out,phases):
    text=ImageFont.truetype(str(FONT),17)
    title=ImageFont.truetype(str(FONT),30)
    board=Image.new("RGB",(1210,818),PAPER)
    draw=ImageDraw.Draw(board)
    draw.text((22,15),"深屈膝起落 · Dora 原帧对照",font=title,fill=INK)
    draw.text((22,52),"每列下方为该机位实际播放时间",font=text,fill=INK)
    for index,phase in enumerate(PHASES):
        x=88+index*158
        for row,(view,label) in enumerate(ROWS):
            for sub,version in enumerate(("V26","V27")):
                y=81+(row*2+sub)*180
                if index==0:
                    draw.text((18,y+49),label,font=text,fill=INK)
                    draw.text((18,y+80),version.lower(),font=text,fill=INK)
                raw=picture(frames,view,phase,version)
                board.paste(panel(raw,146,146),(x,y))
                if sub == 1:
                    draw.text((x+31,y+149),f"{phases[view,phase]:.3f}s",font=text,fill=INK)
    board.save(out/"DEEPBEND_SEQUENCE.jpg",quality=94,optimize=True)

    movie=[]
    for phase in (0,*PHASES,0):
        sheet=Image.new("RGB",(820,462),PAPER)
        draw=ImageDraw.Draw(sheet)
        draw.text((22,15),"将领深屈膝 · Dora 采样预览",font=title,fill=INK)
        draw.text((22,63),"v26",font=text,fill=INK)
        draw.text((431,63),"v27",font=text,fill=INK)
        for index,version in enumerate(("V26","V27")):
            if not phase:
                raw=Image.open(frames/f"IDLE_CONTROL_{version}.png").convert("RGB").crop(CROP)
            else:
                raw=picture(frames,"OBL",phase,version)
            sheet.paste(panel(raw,365,365),(22+409*index,89))
        movie.append(sheet)
    abscissa = [phases["OBL", phase] for phase in PHASES] + [1]
    durations = [round((stop-start)*1000) for start, stop in zip(abscissa, abscissa[1:])]
    movie[0].save(out/"DEEPBEND_PREVIEW.gif",save_all=True,append_images=movie[1:],
                  duration=[430]+durations+[430],loop=0,disposal=2,optimize=True)


def main():
    parser=argparse.ArgumentParser()
    parser.add_argument("frames",type=Path)
    parser.add_argument("out",type=Path)
    parser.add_argument("log",type=Path)
    args=parser.parse_args()
    for filename in (p for p in args.frames.glob("*.png")):
        assert Image.open(filename).size==(720,576),filename
    idle=[np.asarray(Image.open(args.frames/f"IDLE_CONTROL_{version}.png")) for version in ("V26","V27")]
    assert np.array_equal(*idle), "Idle controlled frames differ"
    save_peak(args.frames,args.out)
    records = re.findall(r"FRAME (OBL|SIDE)_(\d+)_V27\.png ([\d.]+) ([\d.]+)",
                         args.log.read_text(encoding="utf-8"))
    phases = {(view,int(phase)):float(post) for view,phase,pre,post in records
              if abs(float(pre)-float(post)) < .002}
    assert len(phases) == len(PHASES)*len(ROWS)
    save_sequence(args.frames,args.out,phases)
    (args.out/"CAPTURE_HASHES.json").write_text(
        json.dumps({p.name:sha256(p.read_bytes()).hexdigest() for p in sorted(args.frames.glob("*.png"))},
                   indent=2)+"\n",encoding="utf-8")


if __name__=="__main__":
    main()
