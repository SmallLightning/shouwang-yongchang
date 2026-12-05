from pathlib import Path
import json
import sys
from PIL import Image, ImageDraw, ImageFont

v13, v14 = map(Path,sys.argv[1:])
actual = json.loads((v14/"FOLLOW_CAPTURES.json").read_bytes())["same_pose"]
font=lambda size: ImageFont.truetype("C:/Windows/Fonts/msyh.ttc",size)
cols=[(v14,"OLD","v12 · 原摆片"),(v13,"NEW","v13 · 修正前摆"),(v14,"NEW","v14 · 回撤前摆修正")]
image=Image.new("RGB",(1170,605),"#eee8df")
draw=ImageDraw.Draw(image)
draw.text((24,20),"深屈膝回撤复验 / 对照腰带、摆片与垂带",fill="#242827",font=font(29))
draw.text((25,66),"同一 Dora 摄像机。三版实拍，局部等比例裁切。",fill="#4f5552",font=font(17))
for i,(_,_,label) in enumerate(cols):
    draw.text((26+380*i,105),label,fill="#242827",font=font(19))
for j,(stem,title) in enumerate([("DEEP_FRONT","正面"),("DEEP_R","右侧")]):
    y=145+224*j
    draw.text((25,y),f"{title} · DeepBend {actual[stem]['pose']['t']:.3f} s",fill="#242827",font=font(17))
    for i,(root,tag,_) in enumerate(cols):
        with Image.open(root/"frames"/f"{stem}_{tag}.png") as snap:
            k=snap.width/1280
            tile=snap.crop(tuple(round(v*k) for v in (455,275,823,464)))
            tile.thumbnail((356,188),Image.Resampling.LANCZOS)
            image.paste(tile,(26+380*i,y+27))
image.save(v14/"DEEP_ROLLBACK_COMPARE.png",optimize=True)

