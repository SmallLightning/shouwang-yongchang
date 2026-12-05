import base64
import io
import sys
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

asset,before,after,tooling,out=map(Path,sys.argv[1:])
sys.path.insert(0,str(tooling))
from export import call

board=Image.open(asset/"REFERENCE_MAIN_DRAFT_v01.png").convert("RGB")
groups=(("正面","north",(171,84,379,291)),
        ("左侧","west",(508,85,653,291)),
        ("斜侧","iso_ne",(1416,82,1612,291)))
mat=Image.new("RGB",(840,738),"#f6f1e8")
pen=ImageDraw.Draw(mat)
f="C:/Windows/Fonts/msyh.ttc"
pen.text((20,9),"3D-ENM-004 · 肩顶与袖冠过渡",font=ImageFont.truetype(f,23),fill="#382d26")
small=ImageFont.truetype(f,16)
for column,(name,_,_) in enumerate(groups):
    pen.text((18+275*column,51),name,font=small,fill="#382d26")
for row,(label,model) in enumerate((("候选设计稿",None),("Blockbench v23",before),("Blockbench v24",after))):
    y=92+214*row
    pen.text((18,y-23),label,font=small,fill="#382d26")
    if model:
        call("open_file",path=str(model))
    for col,(_,view,rect) in enumerate(groups):
        x=17+275*col
        if model:
            res=call("capture_preview",views=[view],focus=["Chest","Neck"],width=300,height=277,
                margin=1.04,projection="orthographic",view_mode="textured",background="#e9e3da")
            with Image.open(io.BytesIO(base64.b64decode(res["data"]))) as im:
                panel=im.convert("RGB").crop((18,73,285,270))
        else:
            panel=board.crop(rect)
        panel.thumbnail((255,185),Image.Resampling.LANCZOS)
        pen.rectangle((x,y,x+254,y+184),fill="#e9e3da" if model else "#e5dad7")
        mat.paste(panel,(x+(255-panel.width)//2,y+(185-panel.height)//2))
mat.save(out,quality=89,optimize=True)
