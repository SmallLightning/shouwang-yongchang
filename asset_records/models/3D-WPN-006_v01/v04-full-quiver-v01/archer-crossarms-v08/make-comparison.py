"""Compose same-camera Dora crops of the v07 and v08 CrossArms clips."""
from pathlib import Path
import sys
from PIL import Image, ImageDraw, ImageFont, ImageOps

root=Path(sys.argv[1])
s=ImageFont.truetype("C:/Windows/Fonts/msyh.ttc",20)
h=ImageFont.truetype("C:/Windows/Fonts/msyhbd.ttc",26)
cols=2
tiles=(470,336)
margin=20
back="#f3efe6"

def board(spec,dest):
    row_h=380
    w=cols*tiles[0]+(cols+1)*margin
    picture=Image.new("RGB",(w,row_h*len(spec)+60),back)
    label=ImageDraw.Draw(picture)
    for j,title in enumerate(("v07 · Dora 实拍","v08 · Dora 实拍")):
        label.text((margin+j*(tiles[0]+margin),12),title,fill="#242622",font=h)
    for i,(name,caption,rect) in enumerate(spec):
        y=48+i*row_h
        label.text((margin,y),caption,fill="#242622",font=s)
        for j,version in enumerate(("OLD","NEW")):
            frame=Image.open(root/"frames"/f"{name}_{version}.png").convert("RGB").crop(rect)
            panel=ImageOps.contain(frame,tiles,Image.Resampling.LANCZOS)
            x=margin+j*(tiles[0]+margin)+(tiles[0]-panel.width)//2
            picture.paste(panel,(x,y+34+(tiles[1]-panel.height)//2))
    picture.save(root/dest)

board([
 ("PEAK_FRONT","峰值正面",(419,202,860,545)),
 ("PEAK_R","峰值斜侧",(380,170,921,590)),
],"CROSSARMS_PEAK_COMPARE.png")
board([
 ("APPROACH","起手",(407,206,877,608)),
 ("LIFT","抬臂",(362,185,914,587)),
 ("FOLD","前臂内收",(408,205,868,571)),
 ("UNFOLD","回落",(405,205,880,590)),
 ("RETURN","恢复中立位",(370,179,917,608)),
],"CROSSARMS_TRANSITION_COMPARE.png")
