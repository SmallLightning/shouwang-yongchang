from pathlib import Path
import sys
import numpy as np
from PIL import Image, ImageDraw, ImageFont
repo,stage,out=map(Path,sys.argv[1:])
ims={p.stem:Image.open(p).convert("RGB") for p in stage.glob("*.png")}
paper="#f6efe5"
ink="#28201a"
dcolor="#504334"
def measure(a,b):
    diff=np.max(np.abs(np.asarray(ims[a],dtype=np.int16)-np.asarray(ims[b],dtype=np.int16)),axis=2)
    y,x=np.where(diff>0)
    return {"pixels":int(len(x)),"bbox":[int(x.min()),int(y.min()),int(x.max()),int(y.max())] if len(x) else []}
matches=[("FRONT_OLD","FRONT_FIT"),("REAR_OLD","REAR_FIT"),("SIDE_OLD","SIDE_FIT"),("CROSS_OLD","CROSS_FIT")]
for a,b in matches:
    print(a,b,measure(a,b))
board=Image.new("RGB",(1360,989),paper)
d=ImageDraw.Draw(board)
f=lambda n:ImageFont.truetype("C:/Windows/Fonts/msyh.ttc",n)
d.text((25,17),"箭囊跨胸带 · 腰带上的布质收口",font=f(35),fill=ink)
d.text((26,63),"原候选图与 Dora 同姿实拍。四片布件沿本来佩戴路线接到腰带。",font=f(20),fill=dcolor)
ref=Image.open(repo/"asset_records/models/3D-SOL-001_v01/REFERENCE_MAIN_DRAFT_v02.png").convert("RGB")
cards=(("候选稿 · 正面腰端",ref,(184,164,341,330)),
       ("原 v03 · 正面",ims["FRONT_OLD"],(390,220,820,681)),
       ("v04 · 正面",ims["FRONT_FIT"],(390,220,820,681)),
       ("v04 · 侧面",ims["SIDE_FIT"],(400,205,855,676)),
       ("候选稿 · 背面腰端",ref,(1097,163,1301,349)),
       ("原 v03 · 换位后斜",ims["REAR_ALT_OLD"],(393,223,857,672)),
       ("v04 · 换位后斜",ims["REAR_ALT_FIT"],(393,223,857,672)),
       ("v04 · 屈臂",ims["CROSS_FIT"],(379,160,879,682)))
for i,(label,image,box) in enumerate(cards):
    x=13+(i%4)*337
    y=113+(i//4)*426
    d.text((x+6,y),label,font=f(23),fill=ink)
    tile=image.crop(box)
    ratio=min(315/tile.width,381/tile.height)
    tile=tile.resize((round(tile.width*ratio),round(tile.height*ratio)),Image.Resampling.LANCZOS)
    board.paste(tile,(x+(316-tile.width)//2,y+32))
board.save(out/"WAIST_POCKET_COMPARE.png")
