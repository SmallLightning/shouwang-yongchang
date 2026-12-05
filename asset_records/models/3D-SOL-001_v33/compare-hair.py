"""Compose a side-by-side comparison from existing project art and uncropped Dora captures."""
from pathlib import Path
import json,sys,hashlib
from PIL import Image,ImageFont,ImageDraw
import numpy as np
ref,work=map(Path,sys.argv[1:]); board=Image.new("RGB",(1192,1100),"#f1ebe2"); d=ImageDraw.Draw(board)
def put(x,y,s,sz,color="#28362e"):
 d.text((x,y),s,font=ImageFont.truetype("C:/Windows/Fonts/msyh.ttc",sz),fill=color)
def panel(path,rect,b):
 im=Image.open(path).convert('RGB').crop(rect); x,y,w,h=b; sc=min(w/im.width,h/im.height)
 im=im.resize((round(sc*im.width),round(sc*im.height)),Image.Resampling.LANCZOS)
 board.paste(im,(x+(w-im.width)//2,y+(h-im.height)//2))
put(22,14,"弓手的中分、鬓发与后束",32)
put(24,63,"左列为项目头发设计候选。中、右列均取自同一机位及同一动作时点的 Dora 原帧。",18)
put(28,112,"项目设计稿",21);put(416,112,"v32 实机",21);put(802,112,"v33 实机",21)
views=[('HEAD_FRONT','正面',(54,24,411,406),(414,82,876,635)),('HEAD_LEFT','侧面',(927,28,1293,410),(356,83,863,648)),('HEAD_REAR','后面',(1379,26,1713,422),(401,83,872,718)),('HEAD_HIGH','俯看',(137,527,485,858),(389,107,852,553))]
for i,(key,title,rbox,fbox) in enumerate(views):
 y=151+i*232; put(25,y+2,title,16,"#675c50");y+=22
 panel(ref,rbox,(28,y,347,202))
 for x,tag in ((412,"OLD"),(798,"NEW")):panel(work/"frames"/f"{key}_{tag}.png",fbox,(x,y,350,202))
board.save(work/'HAIR_COMPARISON.png',optimize=True)
# Measure skin-coloured pixels only in the three selected root holes from the rejected draft
# in the fixed 1280x720 frontal shot. Count face-like warm hues while excluding hair and background.
rois={'center':(626,206,655,232),'viewer_left':(459,207,477,220),'viewer_right':(808,207,823,221)}
tried=work/'FIRST_FRONT.png'
assert tried.exists()
out={'meaning':'Only the three specified regions of one front camera; counts do not measure full similarity.','rois_xyxy_halfopen':rois,'images':{}}
for tag,path in [('v32',work/'frames'/'HEAD_FRONT_OLD.png'),('first_v33',tried),('final_v33',work/'frames'/'HEAD_FRONT_NEW.png')]:
 im=Image.open(path).convert('RGB');assert im.size==(1280,720)
 measures={}
 for k,r in rois.items():
  a=np.asarray(im.crop(r)).astype(int);red,g,b=a.transpose(2,0,1)
  skin=(red>150)&(red-g>35)&(g-b>15)
  measures[k]=int(skin.sum())
 out['images'][tag]={'sha256':hashlib.sha256(path.read_bytes()).hexdigest(),'skinlike_pixels':measures}
(work/'HAIRLINE_ROIS.json').write_text(json.dumps(out,indent=2)+'\n',encoding='utf-8')

