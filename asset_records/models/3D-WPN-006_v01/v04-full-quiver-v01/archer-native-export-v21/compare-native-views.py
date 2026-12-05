"""Show the verified Blockbench endpoints and equivalent in-engine DeepBend frame."""
from pathlib import Path
import sys
from PIL import Image,ImageDraw,ImageFont

root=Path(sys.argv[1])
font=lambda n:ImageFont.truetype("C:/Windows/Fonts/msyh.ttc",n)
canvas=Image.new("RGB",(1120,907),"#ece7df")
draw=ImageDraw.Draw(canvas)
ink="#272c29"
draw.text((24,15),"守望·永昌 / 两个 Blockbench 原生端点与 Dora 动作",font=font(26),fill=ink)
draw.text((24,51),"DeepBend 0.50 秒 · 原生端点在 Blockbench 时间线上分别查看",font=font(16),fill="#505953")
for x,tag,label in ((24,"NEUTRAL","Blockbench · 中性形状端"),(572,"PEAK","Blockbench · 深屈形变端")):
    draw.text((x,88),label,font=font(20),fill=ink)
    with Image.open(root/f"V21_{tag}_BLOCKBENCH_PREVIEW.png") as source:
        k=source.width/2361
        crop=source.crop(tuple(round(v*k) for v in (800,330,1760,1099)))
        crop.thumbnail((520,417),Image.Resampling.LANCZOS)
        canvas.paste(crop,(x,121))
draw.text((24,558),"Dora · v20 旧试件",font=font(20),fill=ink)
draw.text((572,558),"Dora · v21 原生端点组装",font=font(20),fill=ink)
for x,tag in ((24,"OLD"),(572,"NEW")):
    with Image.open(root/"frames"/f"DEEP_R_{tag}.png") as source:
        k=source.width/1280
        crop=source.crop(tuple(round(v*k) for v in (413,250,866,552)))
        crop.thumbnail((520,302),Image.Resampling.LANCZOS)
        canvas.paste(crop,(x,593))
canvas.save(root/"NATIVE_TO_DORA_COMPARE.png",optimize=True)

