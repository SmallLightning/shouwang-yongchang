import sys
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont
root,output=map(Path,sys.argv[1:])
sheet=Image.new("RGB",(840,542),"#f6f1e8")
draw=ImageDraw.Draw(sheet)
font=ImageFont.truetype("C:/Windows/Fonts/msyh.ttc",17)
for i,(frame,phase) in enumerate((("LEAD","进入 · 0.268 s"),("HOLD","停留 · 0.500 s"),("RETURN","退出 · 0.767 s"))):
    x=12+i*276
    draw.text((x+3,10),phase,font=font,fill="#33291f")
    for row,version in enumerate(("V22","V23")):
        y=46+243*row
        draw.text((x+3,y-15),version,font=font,fill="#33291f")
        with Image.open(root/f"{frame}_{version}.png") as file:
            image=file.convert("RGB").crop((95,130,526,449))
        image.thumbnail((253,226),Image.Resampling.LANCZOS)
        sheet.paste(image,(x+int((253-image.width)/2),y+6))
sheet.save(output,quality=90,optimize=True)
