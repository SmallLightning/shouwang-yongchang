"""Create comparable render crops and measure the two side-opening edges."""
from pathlib import Path
import json
import sys
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageOps

folder, reference, source = map(Path,sys.argv[1:])
origin=Image.open(reference).convert("RGB")
normal=ImageFont.truetype("C:/Windows/Fonts/msyh.ttc",19)
bold=ImageFont.truetype("C:/Windows/Fonts/msyhbd.ttc",23)
def crop(key,v,box):
    return Image.open(folder/"frames"/f"{key}_{v}.png").convert("RGB").crop(box)

def board(rows,labels,output):
    w,h=417,318
    hrow=361
    pad=18
    out=Image.new("RGB",(w*len(labels)+pad*(len(labels)+1),hrow*len(rows)+48),"#f4eee7")
    draw=ImageDraw.Draw(out)
    for i,label in enumerate(labels):
        draw.text((pad+i*(w+pad),10),label,font=bold,fill="#29291f")
    for n,(title,imgs) in enumerate(rows):
        y=45+n*hrow
        draw.text((pad,y),title,font=normal,fill="#29291f")
        for i,im in enumerate(imgs):
            tile=ImageOps.contain(im,(w,h),Image.Resampling.LANCZOS)
            x=pad+i*(w+pad)+(w-tile.width)//2
            out.paste(tile,(x,y+32+(h-tile.height)//2))
    out.save(folder/output)
def pair(key,box):
    return [crop(key,tag,box) for tag in ("OLD","NEW")]
board([
 ("待机 · 腰带、垂带与摆边",[origin.crop((77,226,317,402))]+pair("STAND_FRONT",(473,276,804,475))),
 ("跨步 · 左侧开弧",[origin.crop((666,555,979,807))]+pair("WALK_L",(475,313,770,545))),
],("衣装候选稿","v11 · Dora 实拍","v12 · Dora 实拍"),"SKIRT_REFERENCE_COMPARE.png")
board([
 ("待机 · 背摆",pair("STAND_REAR",(455,270,804,486))),
 ("普通屈膝 · 右侧",pair("BEND_R",(374,254,793,522))),
 ("深屈膝 · 左侧",pair("DEEP_L",(459,248,905,559))),
],("v11 · Dora 实拍","v12 · Dora 实拍"),"SKIRT_MOTION_COMPARE.png")

d=json.loads(source.read_bytes())
pieces={e["name"]:e for e in d["elements"]}
results={}
for s in "LR":
    edge=[]
    for i in range(4):
        line=[]
        for side in ("front","back"):
            e=pieces[f"{side} skirt panel {s}"]
            p=np.asarray(e["vertices"][f"p0-{i}-6"])+np.asarray(e["origin"])
            angle=np.radians(e["rotation"][2])
            q=p-np.asarray(e["origin"])
            x,y,z=q
            rotated=np.asarray(e["origin"])+np.asarray([x*np.cos(angle)-y*np.sin(angle),
                 x*np.sin(angle)+y*np.cos(angle),z])
            line.append(rotated.tolist())
        edge.append({"front":line[0],"back":line[1],"separation_along_z_BB":line[1][2]-line[0][2]})
    results[s]=edge
(folder/"SKIRT_SLIT_PROFILE.json").write_text(json.dumps({"type":"rest-world outer edges before skeleton posing",
   "left_right":results},indent=2)+"\n",encoding="utf-8")
