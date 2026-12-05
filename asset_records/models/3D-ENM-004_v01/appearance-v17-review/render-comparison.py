
import base64
import io
import sys
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont
asset, base, latest, tools, output = map(Path,sys.argv[1:])
sys.path.insert(0,str(tools))
from export import call

source=Image.open(asset/"REFERENCE_DETAIL_ACCESSORIES_DRAFT_v01.png").convert("RGB")
cols=(("正面","north",(150,680,331,831)),("侧面","west",(369,681,515,832)),
      ("背面","south",(550,684,711,830)))
canvas=Image.new("RGB",(880,878),"#f6f3ed")
draw=ImageDraw.Draw(canvas)
fontfile="C:/Windows/Fonts/msyh.ttc"
title=ImageFont.truetype(fontfile,24)
label=ImageFont.truetype(fontfile,19)
ink="#392d24"
draw.text((23,13),"3D-ENM-004 · 靴头斜切、鞋面斜坡与后跟",font=title,fill=ink)
for i,(name,_,_) in enumerate(cols):
    draw.text((154+i*292,65),name,font=label,fill=ink,anchor="mm")
for row,(layer,model) in enumerate((("设计细分板 v01",None),("Blockbench v16",base),("Blockbench v17",latest))):
    y=109+row*249
    draw.text((22,y-24),layer,font=label,fill=ink)
    if model:
        call("open_file",path=str(model.resolve()))
    for col,(_,view,box) in enumerate(cols):
        x=20+292*col
        base_color="#e9e3da" if model else "#eadfdc"
        draw.rectangle((x,y,x+262,y+228),fill=base_color)
        if model:
            pix=call("capture_preview",views=[view],focus=["ShinL","ShinR","FootL","FootR"],margin=1.18,
                     width=325,height=275,projection="orthographic",view_mode="textured",background=base_color)
            with Image.open(io.BytesIO(base64.b64decode(pix["data"]))) as loaded:
                panel=loaded.convert("RGB")
            panel.paste(base_color,(0,0,80,30))
        else:
            panel=source.crop(box)
        panel.thumbnail((252,221),Image.Resampling.LANCZOS)
        canvas.paste(panel,(x+(262-panel.width)//2,y+(228-panel.height)//2))
canvas.save(output,format="JPEG",quality=85,optimize=True)
