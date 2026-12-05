from pathlib import Path
from PIL import Image,ImageDraw,ImageFont
import json,sys
root,out=map(Path,sys.argv[1:])
data=json.loads((root/"STATE_RECOVERY_RGB.json").read_bytes())["pre_and_post_Phases"]
font=lambda at:ImageFont.truetype("C:/Windows/Fonts/msyh.ttc",at)
canvas=Image.new("RGB",(1170,690),"#eee9df")
d=ImageDraw.Draw(canvas)
d.text((22,16),"从深屈膝切回其他动作的形变归零",font=font(28),fill="#282c27")
d.text((22,59),"同一角色切换前后定格。每行使用相同动作、时点和相机。",font=font(16),fill="#555a52")
for x,l in ((191,"切换前"),(519,"切换后 · 未归零"),(847,"切换后 · 显式归零")):
 d.text((x,96),l,font=font(19),fill="#282c27")
rows=(("IDLE","站姿"),("WALK","步行"),("BEND","普通单膝"))
for i,(n,label) in enumerate(rows):
 y=131+i*184
 a=data["AFTER_"+n]
 assert a["seconds"][0]==a["seconds"][1]
 d.text((22,y+17),label,font=font(20),fill="#282c27")
 d.text((22,y+49),f'{a["seconds"][0]:.3f} s',font=font(15),fill="#555a52")
 for x,k in ((191,f"PRE_{n}_NEW"),(519,f"AFTER_{n}_OLD"),(847,f"AFTER_{n}_NEW")):
  with Image.open(root/"frames"/(k+".png")) as img:
   scale=img.width/1280
   tile=img.crop(tuple(round(v*scale) for v in (447,297,813,459)))
   tile.thumbnail((309,151),Image.Resampling.LANCZOS)
   canvas.paste(tile,(x,y))
 d.text((519,y+151),f'差 {a["unreset"]["count"]:,} 像素',font=font(15),fill="#555a52")
 d.text((847,y+151),'差 0 像素',font=font(15),fill="#555a52")
canvas.save(out/"STATE_RECOVERY_COMPARE.png",optimize=True)

