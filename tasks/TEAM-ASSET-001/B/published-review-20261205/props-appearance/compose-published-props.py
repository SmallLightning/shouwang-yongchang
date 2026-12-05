"""Make compact, traceable comparison panels from the reference and real Dora frames."""
from hashlib import sha256
import json
from pathlib import Path
import re
import sys

import numpy as np
from PIL import Image, ImageDraw, ImageFont

ORDER = {"WPN002":"士兵刀", "WPN003":"长枪", "WPN004":"弓", "WPN005":"箭外观代理",
         "WPN006":"箭囊", "WPN007":"盾牌", "WPN008":"头盔与护具", "BAT003":"军旗与队旗"}
VIEWS = {"FRONT":"源轴正视","BACK":"背视","SIDE":"侧视","OBLIQUE":"斜侧","HIGH":"高位斜俯"}
FONT = "C:/Windows/Fonts/msyh.ttc"
BACKGROUND = "#f4f2ec"
INK = "#242620"


def inset(original,width,height):
    scale=min(width/original.width,height/original.height)
    return original.resize((max(1,round(scale*original.width)),max(1,round(scale*original.height))),
                           Image.Resampling.LANCZOS)


def bounds(img, blank):
    mask = np.max(np.abs(np.asarray(img,dtype=np.int16)-blank),axis=2)>=12
    ys,xs=np.where(mask)
    assert len(xs)>300
    box=(int(xs.min()),int(ys.min()),int(xs.max())+1,int(ys.max())+1)
    assert 0<box[0]<box[2]<1080 and 0<box[1]<box[3]<720
    return box


def main(refs,frames,output):
    inputs=json.loads((output/"PR20_PROP_INPUTS.json").read_bytes())
    log=(output/"DORA_PROPS_VIEWS.txt").read_text(encoding="utf-8")
    files=set(re.findall(r"\[PROP20\] FRAME (\w+\.png) 1080x720",log))
    assert len(files)==41 and "[PROP20] DONE views=40 blank=1 Dora=1.10.2.17" in log
    blank=np.asarray(Image.open(frames/"EMPTY.png").convert("RGB"),dtype=np.int16)
    font=ImageFont.truetype(FONT,18)
    title=ImageFont.truetype(FONT,26)
    audit={}
    for key,name in ORDER.items():
        info=inputs["objects"][key]
        ref_name,=(p for p in info["reference_sha256"] if p.startswith("REFERENCE_DRAFT"))
        ref=refs/key/ref_name
        assert sha256(ref.read_bytes()).hexdigest()==info["reference_sha256"][ref_name]
        board=Image.open(ref).convert("RGB")
        audit[key]={"ref":ref_name,"model_sha256":info["glb_sha256"],"views":{}}
        photos={}
        for axis in VIEWS:
            filename=f"{key}_{axis}.png"
            assert filename in files
            path=frames/filename
            photo=Image.open(path).convert("RGB")
            crop=bounds(photo,blank)
            photos[axis]=photo.crop(crop)
            audit[key]["views"][axis]={"name":filename,"sha256":sha256(path.read_bytes()).hexdigest(),
                                        "crop":crop}
        sheet=Image.new("RGB",(1225,856),BACKGROUND)
        d=ImageDraw.Draw(sheet)
        d.text((30,17),f"{name} · PR #20 静态外观核对",fill=INK,font=title)
        d.text((30,57),"送审图",fill=INK,font=font)
        ref_panel=inset(board,1165,499)
        sheet.paste(ref_panel,((1225-ref_panel.width)//2,83))
        d.text((30,592),"同版 Dora 五视图",fill=INK,font=font)
        factor=min(205/max(img.width for img in photos.values()),189/max(img.height for img in photos.values()))
        for idx,(axis,label) in enumerate(VIEWS.items()):
            x=30+237*idx
            d.text((x+109,626),label,fill=INK,font=font,anchor="mt")
            img=photos[axis]
            scaled=img.resize((max(1,round(img.width*factor)),max(1,round(img.height*factor))),
                              Image.Resampling.LANCZOS)
            sheet.paste(scaled,(x+(218-scaled.width)//2,652+(189-scaled.height)//2))
        sheet.save(output/f"{key}_DESIGN_VS_DORA.jpg",quality=93,subsampling=0)
    (output/"PROP_COMPARISON_CROPS.json").write_text(json.dumps(audit,indent=2)+"\n",encoding="utf-8")


if __name__=="__main__":
    main(*map(Path,sys.argv[1:]))
