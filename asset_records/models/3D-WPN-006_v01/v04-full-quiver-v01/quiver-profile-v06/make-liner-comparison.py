from pathlib import Path
import sys
from PIL import Image,ImageFont,ImageDraw
old,new,output=map(Path,sys.argv[1:])
canvas=Image.new("RGB",(1080,445),"#f5eee5")
d=ImageDraw.Draw(canvas)
font=lambda n:ImageFont.truetype("C:/Windows/Fonts/msyh.ttc",n)
d.text((23,15),"同一高俯机位 · 左内壁的遮带内衬",font=font(30),fill="#2e241d")
for i,(path,label) in enumerate(((old,"试做时露出的浅色固定带"),(new,"最终版内衬"))):
    x=18+i*530
    d.text((x+6,68),label,font=font(23),fill="#403128")
    im=Image.open(path).convert("RGB").crop((480,186,789,399))
    im=im.resize((500,344),Image.Resampling.LANCZOS)
    canvas.paste(im,(x,100))
canvas.save(output)
