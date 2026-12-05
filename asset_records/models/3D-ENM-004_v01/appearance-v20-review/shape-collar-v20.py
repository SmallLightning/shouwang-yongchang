"""Widen the gray crossover and soften the outer folds without UV sharing."""
import argparse
import base64
from copy import deepcopy
import io
import json
from pathlib import Path

from PIL import Image

WIDTHS = {
    "underlap gray at neck": .79,
    "underlap gray across chest": .74,
    "overlap gray at neck": .87,
    "overlap gray across chest": .81,
    "outer left stitched fold": .68,
    "outer right upper stitched fold": .73,
    "outer right wrap to chest": .72,
}
PALETTE = {
    "underlap gray across chest": (150,136,125),
    "outer left stitched fold": (102,78,72),
    "outer right upper stitched fold": (102,78,72),
    "outer right wrap to chest": (100,76,70),
}
LIGHT = {"north":1., "south":.94, "east":.93, "west":.93, "up":1.05, "down":.80}


def area(face):
    x0,y0,x1,y1=face["uv"]
    return (min(x0,x1),min(y0,y1),max(x0,x1),max(y0,y1))


def recolor(parts, atlas):
    records=[(part["name"],direction,area(face))
             for part in parts.values() for direction,face in part["faces"].items()]
    old=atlas.copy()
    for name,hue in PALETTE.items():
        for direction,face in parts[name]["faces"].items():
            x0,y0,x1,y1=map(int,area(face))
            assert all(
                label==name and axis==direction or x1 <= left or right <= x0 or y1 <= top or bottom <= y0
                for label,axis,(left,top,right,bottom) in records
            )
            region=list(old.crop((x0,y0,x1,y1)).get_flattened_data())
            mid=sum(pixel[0] for pixel in region)/len(region)
            for y in range(y0,y1):
                for x in range(x0,x1):
                    original=old.getpixel((x,y))
                    delta=max(-4,min(4,round(original[0]-mid)))
                    color=tuple(round(value*LIGHT[direction])+delta for value in hue)
                    atlas.putpixel((x,y),(*color,original[3]))


def build(source):
    model=deepcopy(source)
    parts={part["name"]:part for part in model["elements"]}
    for name,width in WIDTHS.items():
        part=parts[name]
        center=part["origin"][0]
        part["from"][0]=round(center-width*.5,6)
        part["to"][0]=round(center+width*.5,6)
        if name.startswith("outer "):
            amount=.17 if "right wrap" in name else .12
            for field in ("from","to","origin"):
                part[field][2]=round(part[field][2]+amount,6)
    tex,=model["textures"]
    before=base64.b64decode(tex["source"].split(",",1)[1])
    atlas=Image.open(io.BytesIO(before)).convert("RGBA")
    recolor(parts,atlas)
    buffer=io.BytesIO()
    atlas.save(buffer,format="PNG",optimize=True)
    tex["source"]="data:image/png;base64,"+base64.b64encode(buffer.getvalue()).decode("ascii")
    return model


if __name__=="__main__":
    parser=argparse.ArgumentParser()
    parser.add_argument("source",type=Path)
    parser.add_argument("output",type=Path)
    args=parser.parse_args()
    result=build(json.loads(args.source.read_bytes()))
    raw=json.dumps(result,ensure_ascii=False,separators=(",",":")).encode("utf-8")
    with args.output.open("xb") as writer:
        writer.write(raw)
