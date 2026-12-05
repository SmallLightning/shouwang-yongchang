from pathlib import Path
import sys
import numpy as np
from PIL import Image,ImageFont,ImageDraw
repo,stage,first,out=map(Path,sys.argv[1:])
ref=Image.open(repo/"asset_records/models/3D-SOL-001_v01/REFERENCE_MAIN_DRAFT_v02.png").convert("RGB")
ims={p.stem:Image.open(p).convert("RGB") for p in stage.glob("*.png")}
plate=Image.new("RGB",(1366,1024),"#f5efe5")
d=ImageDraw.Draw(plate)
font=lambda n:ImageFont.truetype("C:/Windows/Fonts/msyh.ttc",n)
ink="#2c241e"
d.text((24,15),"弓箭手肩带 · 硬直肩桥和连续绕肩",font=font(34),fill=ink)
d.text((25,62),"保留候选稿与同姿实拍，用侧近景和高俯核对肩顶贴合。",font=font(20),fill="#574a3b")
items=(
    ("候选稿 · 左肩",ref,(216,124,345,237)),
    ("v04 · 正面",ims["FRONT_OLD"],(462,188,794,611)),
    ("初版连续带 · 正面",Image.open(first/"FRONT_NEW.png").convert("RGB"),(462,188,794,611)),
    ("v05 · 正面",ims["FRONT_NEW"],(462,188,794,611)),
    ("v04 · 侧近景",ims["LEFT_OLD"],(360,171,859,626)),
    ("v05 · 侧近景",ims["LEFT_NEW"],(360,171,859,626)),
    ("v05 · 高俯",ims["TOP_NEW"],(380,180,883,656)),
    ("v05 · 抬臂",ims["RAISE_NEW"],(370,157,886,665)),
)
for i,(title,p,box) in enumerate(items):
    x=16+(i%4)*338
    y=103+(i//4)*450
    d.text((x+5,y),title,font=font(23),fill=ink)
    tile=p.crop(box)
    factor=min(312/tile.width,385/tile.height)
    tile=tile.resize((round(tile.width*factor),round(tile.height*factor)),Image.Resampling.LANCZOS)
    plate.paste(tile,(x+(314-tile.width)//2,y+35))
plate.save(out)
for tag in ("FRONT","LEFT","REAR","TOP","WALK","RAISE","CROSS","TURN"):
 a=np.asarray(ims[tag+"_OLD"],np.int16)
 b=np.asarray(ims[tag+"_NEW"],np.int16)
 dv=np.max(np.abs(a-b),axis=2)
 y,x=np.where(dv>0)
 print(tag,len(x),[int(x.min()),int(y.min()),int(x.max()),int(y.max())] if len(x) else None,int(dv.max()))
