from pathlib import Path
from PIL import Image,ImageDraw,ImageFont
import json,sys
root=Path(sys.argv[1])
info=json.loads((root/"FOLLOW_CAPTURES.json").read_bytes())["same_pose"]
font=lambda n:ImageFont.truetype("C:/Windows/Fonts/msyh.ttc",n)
canvas=Image.new("RGB",(1030,930),"#eee9df")
d=ImageDraw.Draw(canvas)
d.text((24,16),"短垂带在单膝和步行中的随动",font=font(29),fill="#252824")
d.text((24,62),"同机位、同动作时点的 Dora 原帧局部",font=font(16),fill="#555a50")
for x,l in ((181,"v22 · 原动作"),(602,"v23 · 短垂带随动")):
    d.text((x,96),l,font=font(20),fill="#2b302a")
rows=(("BEND_FRONT","单膝 · 正面"),("WALK_FORWARD","步行 · 正面"),("WALK_BACK","步行 · 正面"),("DEEP_R","深屈膝 · 右侧"))
for i,(key,label) in enumerate(rows):
    y=132+194*i
    d.text((25,y+25),label,font=font(19),fill="#2b302a")
    d.text((25,y+56),f'{info[key]["pose"]["t"]:.3f} s',font=font(15),fill="#555a50")
    for x,end in ((181,"OLD"),(602,"NEW")):
        with Image.open(root/"frames"/(key+"_"+end+".png")) as img:
            scale=img.width/1280
            crop=img.crop(tuple(round(v*scale) for v in (420,266,860,484)))
            crop.thumbnail((405,183),Image.Resampling.LANCZOS)
            canvas.paste(crop,(x,y))
canvas.save(root/"SASH_MOTION_COMPARE.png",optimize=True)

