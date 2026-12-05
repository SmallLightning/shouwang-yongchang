from pathlib import Path
from PIL import Image,ImageDraw,ImageFont
import json,sys
p,ref,out=map(Path,sys.argv[1:])
font=lambda n:ImageFont.truetype("C:/Windows/Fonts/msyh.ttc",n)
im=Image.new("RGB",(1140,839),"#eee9df")
d=ImageDraw.Draw(im)
d.text((25,18),"短袄的浅麻腰结",font=font(28),fill="#282c29")
d.text((26,65),"参考为正面设计稿。两版 Dora 在相同机位、相同动作时点实拍。",font=font(16),fill="#50574f")
for x,s in ((26,"项目正面参考"),(392,"v23 · 旧腰结"),(758,"v24 · 折角腰结")):
 d.text((x,105),s,font=font(18),fill="#282c29")
with Image.open(ref) as image:
 q=image.crop((109,216,280,371))
 q.thumbnail((323,266),Image.Resampling.LANCZOS)
 q=q.resize((q.width*2,q.height*2), Image.Resampling.LANCZOS)
 q.thumbnail((352,202), Image.Resampling.LANCZOS)
 im.paste(q,(26,139))
clock=json.loads((p/'FOLLOW_CAPTURES.json').read_bytes())['same_pose']
for i,(k,name,box) in enumerate((("IDLE_FRONT","站姿正面",(522,305,758,465)),
 ("BEND_FRONT","单膝正面",(520,310,758,493)),
 ("DEEP_R","深屈右侧",(471,273,767,451)))):
 y=140+i*220
 dt=clock[k]['pose']['t']
 if i!=0:
  d.text((26,y+12),name,font=font(21),fill="#282c29")
  d.text((27,y+45),f"{dt:.3f}s",font=font(16),fill="#555a53")
 for x,v in ((392,"OLD"),(758,"NEW")):
  with Image.open(p/'frames'/f"{k}_{v}.png") as frame:
   scale=frame.width/1280
   crop=frame.crop(tuple(round(a*scale) for a in box))
   kscale=min(337/crop.width,201/crop.height)
   crop=crop.resize((round(crop.width*kscale),round(crop.height*kscale)),Image.Resampling.LANCZOS)
   im.paste(crop,(x,y))
im.save(out/"KNOT_COMPARISON.png",optimize=True)

