from pathlib import Path
import sys
from PIL import Image,ImageDraw,ImageFont

def main(repo,source,out):
    font=lambda n:ImageFont.truetype("C:/Windows/Fonts/msyh.ttc",n)
    paper="#f6f1e7"
    ink="#28251d"
    canvas=Image.new("RGB",(1374,1012),paper)
    d=ImageDraw.Draw(canvas)
    d.text((25,15),"v04 弓箭手 · 腰侧改走原腰带与抬高满囊",font=font(34),fill=ink)
    d.text((25,64),"同一角色、弓和五箭囊。候选设计与本地试装待团队审定。",font=font(20),fill="#514638")
    ref=Image.open(repo/"asset_records/models/3D-SOL-001_v01/REFERENCE_MAIN_DRAFT_v02.png").convert("RGB")
    panels=(("候选设计 · 正面",ref,(148,17,372,516)),
            ("上一轮 · 正面","FRONT_OLD",(446,20,844,705)),
            ("新版 · 正面","FRONT_NEW",(446,20,844,705)),
            ("新版 · 侧面","SIDE_NEW",(446,20,844,705)),
            ("候选设计 · 背面",ref,(1087,16,1318,517)),
            ("新版 · 后斜","REAR_NEW",(446,20,844,705)),
            ("上一轮 · 同相位屈臂","CROSS_A_OLD",(445,127,832,665)),
            ("新版 · 同相位屈臂","CROSS_A_NEW",(445,127,832,665)))
    for i,(label,item,box) in enumerate(panels):
        x=22+337*(i%4)
        y=105+446*(i//4)
        d.text((x+4,y),label,font=font(24),fill=ink)
        if isinstance(item,str):
            item=Image.open(source/(item+".png")).convert("RGB")
        tile=item.crop(box)
        tile=tile.resize((round(tile.width*401/tile.height),401),Image.Resampling.LANCZOS)
        canvas.paste(tile,(x+(317-tile.width)//2,y+35))
    canvas.save(out/"SASH_AND_QUIVER_COMPARE.png")

if __name__=="__main__":
    main(*map(Path,sys.argv[1:]))
