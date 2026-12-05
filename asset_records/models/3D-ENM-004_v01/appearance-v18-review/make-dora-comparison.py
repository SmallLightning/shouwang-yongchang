from pathlib import Path
import sys
from PIL import Image, ImageDraw, ImageFont

frames, output = map(Path,sys.argv[1:])
table = (("EARLY","0.404945 s"), ("MID","0.500001 s"), ("LATE","0.550001 s"))
canvas = Image.new("RGB",(804,534),"#f4f0e7")
pen = ImageDraw.Draw(canvas)
font = ImageFont.truetype("C:/Windows/Fonts/msyh.ttc",16)
for column,(phase,time) in enumerate(table):
    x = 10+266*column
    pen.text((x+4,8),time,font=font,fill="#3b3024")
    for row,version in enumerate(("V17","V18")):
        y = 41+246*row
        with Image.open(frames/f"{phase}_{version}.png") as image:
            panel = image.convert("RGB").crop((176,174,416,415))
            panel.thumbnail((247,220),Image.Resampling.LANCZOS)
            canvas.paste(panel,(x+(248-panel.width)//2,y+21))
        pen.text((x+4,y),version,font=font,fill="#3b3024")
canvas.save(output,quality=93,optimize=True)
