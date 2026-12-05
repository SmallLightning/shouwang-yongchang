from pathlib import Path
import json,sys
import numpy as np
from PIL import Image,ImageDraw,ImageFont
old,new,ref,out=map(Path,sys.argv[1:5])
bd=Image.new('RGB',(1170,640),'#f2eee6');d=ImageDraw.Draw(bd);font='C:/Windows/Fonts/msyh.ttc'
def label(x,y,t,size):d.text((x,y),t,font=ImageFont.truetype(font,size),fill='#233a33')
def place(im,bx,by,w,h):
 im=im.convert('RGB');s=min(w/im.width,h/im.height);im=im.resize((round(im.width*s),round(im.height*s)),Image.Resampling.NEAREST);bd.paste(im,(round(bx+(w-im.width)/2),round(by+(h-im.height)/2)))
label(20,12,'衣摆复核  |  同一站姿下，裤面是否遮住内摆？',27)
for j,t in enumerate(['设计候选 · 主视 / 部位图','返修前 · 衣摆被遮','本轮版本 · 同机位截帧']):label(20+386*j,65,t,20)
r=Image.open(ref)
place(r.crop((126,240,366,497)),16,102,350,217);place(r.crop((1412,245,1635,500)),16,336,350,217)
log={}
for i,(view,roi,crop) in enumerate([('FRONT',(486,455,594,470),(423,371,658,528)),('THREEQ',(505,443,594,463),(428,370,645,539))]):
 for j,p in enumerate([old,new]):
  im=Image.open(p/'frames'/(view+'_BOTH.png')).convert('RGB');place(im.crop(crop),395+386*j,102+234*i,350,217)
  a=np.asarray(im.crop(roi)).astype(float);rr,gg,bb=a[:,:,0],a[:,:,1],a[:,:,2]
  sel=(rr>=173)&(gg>=150)&((rr-bb)>=28)&((rr-gg)>=6)&((rr-gg)<=43)
  log[view+('_BEFORE' if j==0 else '_AFTER')]=dict(box=list(roi),pixels=int(sel.sum()),horizontal_columns=int(np.any(sel,axis=0).sum()))
label(18,569,'左列是候选设计局部；中、右列分别来自两次 Dora 试景。上为正面，下为斜侧。',17)
label(18,603,'判读范围为外褂、浅内摆和裤腿的前后关系。面积数据是局部浅布颜色代理，亦可能包含腰带端。',15)
bd.save(out/'HEM_COMPARISON.png');(out/'HEM_PIXELS.json').write_text(json.dumps(log,indent=2),encoding='utf8')
