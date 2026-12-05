from PIL import Image,ImageDraw,ImageFont
from pathlib import Path
import sys,json,hashlib
w=Path(sys.argv[1]);ft='C:/Windows/Fonts/msyh.ttc';a=Image.new('RGB',(1392,679),'#f0eee7');d=ImageDraw.Draw(a)
def write(x,y,t,size=19):d.text((x,y),t,font=ImageFont.truetype(ft,size),fill='#253931')
write(17,9,'3D-SOL-003  |  同模型同机位，公共交臂和本件新增候选',28)
col=[('FRONT',83,'起手正面 · 0.083 s'),('THREEQ',250,'抬臂斜侧 · 0.25 s'),('FRONT',500,'停留正面 · 0.50 s'),('THREEQ',500,'停留斜侧 · 0.50 s'),('SIDE',500,'停留侧面 · 0.50 s')]
docs=[json.loads((w/(s+'_POSED_SHOTS.json')).read_text(encoding='utf-8-sig')) for s in ['BASE','NEW']]
for tag in docs:assert tag['version']=='5.2.2'
for i,(nm,t,cap) in enumerate(col):
 write(32+274*i,61,cap,17)
 for row,typ in enumerate(['BASE','NEW']):
  key=nm+'_'+str(t);p=w/'posed-frames'/(typ+'_'+key+'.png');im=Image.open(p).convert('RGBA')
  t0=docs[0]['shots'][key];t1=docs[1]['shots'][key];assert [t0[k] for k in ['time','eye','target','projection','viewport']]==[t1[k] for k in ['time','eye','target','projection','viewport']]
  b=Image.new('RGB',im.size,'#dedbd2');b.paste(im,mask=im.getchannel('A'));crop=b.crop((137,69,458,400));crop.thumbnail((260,269));x=13+i*274;y=94+row*288;a.paste(crop,(x,y));write(x+3,y+2,'公共' if row==0 else '候选',13)
write(18,651,'原生 Blockbench 5.2.2。同一片段中的三次暂停。两掌已经分置中线两侧，胸前一高一低；袖肩仍存在衣层叠合。',15);a.save(w/'ARM_POSE.png')
