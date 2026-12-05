
from pathlib import Path
from PIL import Image,ImageDraw,ImageFont,ImageOps
import sys
c,w=map(Path,sys.argv[1:])
ref=w/"3D-ENM-001_v01/REFERENCE_DETAIL_CLOTH_CAPE_DRAFT_v01.png"
top=w/"3D-ENM-001_v01/REFERENCE_MAIN_DRAFT_v02.png"
fonts=lambda n:ImageFont.truetype("C:/Windows/Fonts/msyh.ttc",n)
def board(name, title, columns, rows, size):
    tw,th=size
    page=Image.new("RGB",(tw*len(columns)+24,th*len(rows)+114),"#252b2e")
    t=ImageDraw.Draw(page)
    t.text((12,9),title,font=fonts(24),fill="#fae9cf")
    for j,label in enumerate(columns): t.text((j*tw+12,52),label,font=fonts(18),fill="#fcf8ed")
    for i,(label,cells) in enumerate(rows):
        y=85+i*th
        t.text((12,y),label,font=fonts(16),fill="#fcf8ed")
        for j,(path,bounds) in enumerate(cells):
            im=Image.open(path).convert("RGB")
            if path==ref: 
                ratio=im.width/860
                bounds=tuple(round(k*ratio) for k in bounds)
            crop=im.crop(bounds)
            scale=min((tw-14)/crop.width,(th-30)/crop.height)
            crop=crop.resize((round(crop.width*scale),round(crop.height*scale)),Image.Resampling.LANCZOS)
            page.paste(crop,(j*tw+12+(tw-crop.width)//2,y+24+(th-30-crop.height)//2))
    page.save(c/name)
def frame(k,variant,bounds):
    return c/"camera/frames"/f"{k}_{variant}.png",bounds
front=(395,192,682,412)
side=(396,190,683,415)
board("CHEST_COMPARISON.png","近战兵胸前覆盖层",("设计稿","Dora v09","Dora v10"),[
    ("胸片与浅灰交领",[(ref,(373,208,497,295)),frame("IDLE_FRONT","BASE",front),frame("IDLE_FRONT","NEW",front)]),
    ("斜侧与腰部接合",[(top,(539,163,693,321)),frame("IDLE_RIGHT","BASE",side),frame("IDLE_RIGHT","NEW",side)]),
],(323,257))
board("CHEST_MOTION.png","近战兵胸片动作对照",("交臂","深屈膝","战姿"),[
    (variant,[frame(k,tag,(305,140,779,565)) for k in ("CROSS_FRONT","DEEP_RIGHT","STANCE_FRONT")])
    for tag,variant in (("BASE","v09"),("NEW","v10"))
],(333,268))

