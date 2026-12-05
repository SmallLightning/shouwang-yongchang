from pathlib import Path
import sys
import numpy as np
from PIL import Image,ImageDraw,ImageFont
source,dest=map(Path,sys.argv[1:])
font=lambda size:ImageFont.truetype("C:/Windows/Fonts/msyh.ttc",size)
board=Image.new("RGB",(1340,1026),"#f5efe5")
d=ImageDraw.Draw(board)
d.text((26,16),"两种原生导出 · 首次诊断的分件屈臂仍带弓",font=font(32),fill="#2a2620")
fields=(("FRONT","待机正面"),("REAR","待机后斜"),("CROSS","屈臂侧斜"))
sets=(("OLD","v03 分件试装"),("PARTS","原生分件 GLB"),("ARMATURE","原生蒙皮 GLB"))
for i,(key,label) in enumerate(fields):
  for j,(kind,m) in enumerate(sets):
    x=12+j*444
    y=66+i*318
    d.text((x+7,y+4),f"{label} · {m}",font=font(21),fill="#2a2620")
    f=Image.open(source/f"{key}_{kind}.png").convert("RGB")
    f=f.crop((448,32,847,710))
    f.thumbnail((420,279))
    board.paste(f,(x+(430-f.width)//2,y+33))
board.save(dest)
for key in ("FRONT","REAR","WALK","CROSS"):
    rows=[np.asarray(Image.open(source/f'{key}_{kind}.png').convert("RGB"),dtype=np.int16) for kind,_ in sets]
    for kind,z in zip(("parts","armature"),rows[1:]):
        diff=np.abs(rows[0]-z)
        v=(diff.max(axis=2)>0)
        y,x=np.where(v)
        print(key,kind,"diff",int(v.sum()),tuple(map(int,(x.min(),y.min(),x.max(),y.max()))) if len(x) else (),int(diff.max()))
