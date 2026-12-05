"""Align the published design boards and native Dora photos by displayed figure height."""
from hashlib import sha256
import json
from pathlib import Path
import re
import sys

import numpy as np
from PIL import Image, ImageDraw, ImageFont

VIEWS = (("FRONT","正面"),("LEFT","左侧"),("RIGHT","右侧"),("BACK","背面"),("OBLIQUE","斜侧"))
FIGURES = {
    "SOL001": ("弓箭手",[255,602,899,1215,1512],20,511),
    "SOL002": ("长枪兵",[250,599,896,1209,1515],24,510),
    "SOL003": ("刀盾兵",[250,597,896,1205,1522],22,499),
    "ENM001": ("基础敌方近战兵",[318,626,896,1174,1483],26,481),
}
FONT="C:/Windows/Fonts/msyh.ttc"
INK="#242620"
BACKGROUND="#f4f2ec"
DISPLAY_HEIGHT=337


def at_height(image,height):
    return image.resize((round(height*image.width/image.height),height),Image.Resampling.LANCZOS)


def mask_bounds(shot,empty):
    diff=np.max(np.abs(np.asarray(shot,dtype=np.int16)-np.asarray(empty,dtype=np.int16)),axis=2)
    y,x=np.where(diff>=16)
    return int(x.min()),int(y.min()),int(x.max())+1,int(y.max())+1


def main(refs, captures, out):
    manifest=json.loads((out/"PR20_CAPTURE_INPUTS.json").read_bytes())
    actual=(out/"DORA_PUBLISHED_VIEWS.txt").read_text(encoding="utf-8")
    assert "[B20] DONE jobs=37 Dora=1.10.2.17" in actual and "[error]" not in actual
    frames={name for name in re.findall(r"\[B20\] FRAME (\w+\.png) 1080x720",actual)}
    assert len(frames)==37
    masks={}
    for code,(label,centers,top,bottom) in FIGURES.items():
        info=manifest["actors"][code]
        main_ref,=(f for f in info["references"] if "MAIN" in f)
        p=refs/code/main_ref
        assert sha256(p.read_bytes()).hexdigest()==info["references"][main_ref]
        design=Image.open(p).convert("RGB")
        assert design.size==(1774,887)
        canvas=Image.new("RGB",(1390,910),BACKGROUND)
        draw=ImageDraw.Draw(canvas)
        text=ImageFont.truetype(FONT,18)
        title=ImageFont.truetype(FONT,28)
        draw.text((32,24),label+" · 设计候选与 PR #20 模型实拍",fill=INK,font=title)
        draw.text((32,66),"上排为送审总览，下排为同版 Dora 待机实拍。人物按显示高度对齐。",fill=INK,font=text)
        masks[code]={"id":info["id"],"design":main_ref,"views":{}}
        for idx,(view,zh) in enumerate(VIEWS):
            expected=f"{code}_{view}.png"
            assert expected in frames and f"EMPTY_{view}.png" in frames
            image_path=captures/expected
            shot=Image.open(image_path).convert("RGB")
            empty=Image.open(captures/f"EMPTY_{view}.png").convert("RGB")
            assert shot.size==empty.size==(1080,720)
            x1,y1,x2,y2=mask_bounds(shot,empty)
            assert 400 < y2-y1 < 700 and x2-x1<330 and y1>0 and y2<720, (code,view,x1,y1,x2,y2)
            center=(x1+x2)//2
            half=round(139*(y2-y1)/(bottom-top))
            design_box=(centers[idx]-139,top,centers[idx]+139,bottom)
            model_box=(center-half,y1,center+half,y2)
            assert model_box[0]<=x1 and model_box[2]>=x2
            masks[code]["views"][view]={"design_crop":design_box,"model_crop":model_box,
                                         "original_model_mask":[x1,y1,x2,y2],
                                         "original_model_sha256":sha256(image_path.read_bytes()).hexdigest()}
            column=32+idx*267
            draw.text((column+129,104),zh,fill=INK,font=text,anchor="mt")
            for y,panel in ((136,at_height(design.crop(design_box),DISPLAY_HEIGHT)),
                            (508,at_height(shot.crop(model_box),DISPLAY_HEIGHT))):
                canvas.paste(panel,(column+(258-panel.width)//2,y))
        draw.text((32,869),"对照用于核查形体和分件。设计图与实拍的灯光、姿势和斜侧角度有差异。",fill=INK,font=text)
        canvas.save(out/f"{code}_DESIGN_VS_DORA.jpg",quality=93,subsampling=0)
    views = list(FIGURES)
    board = Image.new("RGB",(1080,778),BACKGROUND)
    draw = ImageDraw.Draw(board)
    text = ImageFont.truetype(FONT,19)
    title = ImageFont.truetype(FONT,28)
    draw.text((26,21),"B 包首轮人物 · 正面对照",fill=INK,font=title)
    draw.text((26,65),"上排为送审图，下排为 PR #20 同版 Dora 实拍。",fill=INK,font=text)
    for index, code in enumerate(views):
        info = masks[code]
        view = info["views"]["FRONT"]
        old = Image.open(refs/code/info["design"]).convert("RGB").crop(view["design_crop"])
        new = Image.open(captures/f"{code}_FRONT.png").convert("RGB").crop(view["model_crop"])
        x=24+259*index
        draw.text((x+122,108),FIGURES[code][0],fill=INK,font=text,anchor="mt")
        for y,source in ((132,old),(446,new)):
            panel=at_height(source,288)
            board.paste(panel,(x+(245-panel.width)//2,y))
    draw.text((26,747),"按显示身高对齐。各角色的侧面、背面、头部和姿态证据见逐项报告。",fill=INK,font=text)
    board.save(out/"FRONT_OVERVIEW.jpg",quality=94,subsampling=0)
    (out/"VIEW_COMPARISON.json").write_text(json.dumps(masks,indent=2)+"\n",encoding="utf-8")


if __name__=="__main__":
    main(*map(Path,sys.argv[1:]))
