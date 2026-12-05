"""Lay out native screenshots and the source reference without editing their pixels."""
from pathlib import Path
import sys

from PIL import Image,ImageDraw,ImageFont

def board(repo,frame_root,out):
    paper="#f5efe5"
    ink="#28251f"
    canvas=Image.new("RGB",(1392,866),paper)
    font=lambda n:ImageFont.truetype("C:/Windows/Fonts/msyh.ttc",n)
    d=ImageDraw.Draw(canvas)
    d.text((23,17),"弓箭手 v03 · 麻带与交领的层次",font=font(35),fill=ink)
    d.text((24,68),"前四张为候选稿与同姿实拍。侧面保留颈肩缝隙用于核对。",font=font(20),fill="#544536")
    ref=Image.open(repo/"asset_records/models/3D-SOL-001_v01/REFERENCE_MAIN_DRAFT_v02.png").convert("RGB")
    panels=(
        ("候选稿 · 胸部",ref,(184,117,342,299)),
        ("v02b · 原交领与麻带","FRONT_STOCK",(589,204,711,416)),
        ("只调交领色","FRONT_TONE",(589,204,711,416)),
        ("调色、收短交领、收肩桥","FRONT_FIT",(589,204,711,416)),
        ("v02b · 侧面","SIDE_STOCK",(565,176,779,432)),
        ("v03 · 侧面","SIDE_FIT",(565,176,779,432)),
        ("v03 · 屈臂","CROSS_FIT",(524,141,755,443)),
        ("v03 · 后斜","REAR_FIT",(501,122,752,434)),
    )
    for i,(title,source,box) in enumerate(panels):
        x=24+345*(i%4)
        y=114+365*(i//4)
        d.text((x,y),title,font=font(23),fill=ink)
        image=source if isinstance(source,Image.Image) else Image.open(frame_root/(source+".png")).convert("RGB")
        crop=image.crop(box)
        crop.thumbnail((324,301),Image.Resampling.LANCZOS)
        if crop.height<301:
            crop=crop.resize((round(crop.width*301/crop.height),301),Image.Resampling.LANCZOS)
        canvas.paste(crop,(x+(324-crop.width)//2,y+35))
    canvas.save(out)

if __name__=="__main__":
    board(*map(Path,sys.argv[1:]))
