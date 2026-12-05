import json,re,sys
from pathlib import Path
from PIL import Image,ImageDraw,ImageFont
import numpy as np

root,logs,out=map(Path,sys.argv[1:])
match=re.search(r"\[PANEL\] PAUSE (\S+)",logs.read_text())
t=float(match.group(1))
assert .494<=t<=.507
font=lambda n: ImageFont.truetype("C:/Windows/Fonts/msyh.ttc",n)
rows=("front","high","right")
variants=("old","baked","morph")
canvas=Image.new("RGB",(1160,677),"#eee8df")
draw=ImageDraw.Draw(canvas)
draw.text((21,13),"右前摆分段调整 / Dora 兼容性试验",fill="#252a28",font=font(26))
draw.text((22,53),f"DeepBend {t:.6f} 秒 · 原网格、预烘焙网格、glTF 动态顶点位移",fill="#505956",font=font(16))
for i,label in enumerate(("原 v15","预烘焙对照","动态试件")):
    draw.text((22+377*i,86),label,fill="#252a28",font=font(18))
result={}
for j,view in enumerate(rows):
    pics={}
    for i,label in enumerate(variants):
        with Image.open(root/f"{view}_{label}.png") as raw:
            raw=raw.convert("RGB")
            pics[label]=np.asarray(raw)
            k=raw.width/1280
            box=(433,280,845,480)
            tile=raw.crop(tuple(round(z*k) for z in box))
            tile.thumbnail((357,180),Image.Resampling.LANCZOS)
            canvas.paste(tile,(22+377*i,119+184*j))
    result[view]={f"{a}_vs_{b}":int(np.any(pics[a]!=pics[b],axis=2).sum())
                  for a,b in (("old","baked"),("old","morph"),("baked","morph"))}
print(result)
out.mkdir(parents=True,exist_ok=True)
canvas.save(out/"PANEL_PROBE_COMPARE.png",optimize=True)
out.joinpath("DORA_PANEL_PIXELS.json").write_text(json.dumps({"actual_pause":t,"changed_pixels":result},indent=2)+"\n",encoding="utf-8")

