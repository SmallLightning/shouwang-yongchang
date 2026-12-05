from pathlib import Path
import sys,hashlib,re,json
import numpy as np
from PIL import Image,ImageDraw,ImageFont
w,ref=map(Path,sys.argv[1:3]);out=w/'evidence-verified';out.mkdir(exist_ok=True)
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
def grab(job,k,s):return Image.open(w/('verified-'+job)/'frames'/f'{k}_{s}.png').convert('RGB')
jobs={}
for o in ('blue-right','brown-right','blue-side'):
 d=w/('verified-'+o); frames={}
 for tag,clip,t in re.findall(r'\[ACTION\] FRAME (\w+) (\w+) ([\d.]+) 1080x720',(d/'DORA_STDOUT.txt').read_text(encoding='utf-8-sig')):
  p=d/'frames'/(tag+'.png');assert Image.open(p).size==(1080,720);frames[tag]=dict(clip=clip,t=float(t),sha=sha(p))
 assert len(frames)==108
 measures={}
 for k,v in frames.items():
  if not k.endswith('_NEW'):continue
  n=k[:-4];assert v['t']==frames[n+'_BASE']['t']
  a,b=(np.asarray(grab(o,n,s)).astype(int) for s in ('BASE','NEW'));diff=abs(a-b).max(2);yy,xx=np.where(diff)
  measures[n]=dict(pixels=len(xx),ge16=int((diff>=16).sum()),bounds=([int(xx.min()),int(yy.min()),int(xx.max()+1),int(yy.max()+1)] if len(xx) else None))
  if n.endswith('_FAR') or n.endswith('_FARREAR'):
   crop=a[326:380,514:566];c,cnt=np.unique(crop.reshape(-1,3),axis=0,return_counts=True)
   y,x=np.where(abs(crop-c[cnt.argmax()]).max(2)>=16)
   if len(y):measures[n]['character_height_px']=int(np.ptp(y)+1)
 jobs[o]=dict(frames=frames,metrics=measures)
native=[json.loads((w/'verified-native'/(k+'_POSED_SHOTS.json')).read_bytes()) for k in ('BASE','NEW')]
assert native[0]['shots']==native[1]['shots'] and len(native[0]['shots'])==5 and native[0]['clip']==native[1]['clip']=='Idle'
(out/'CAMERA.json').write_text(json.dumps(dict(source_ref=sha(ref),native_sources=[a['source_sha256'] for a in native],native_cameras_equal=True,shots=jobs),indent=2),encoding='utf8')
def text(d,x,y,s,size):d.text((x,y),s,font=ImageFont.truetype('C:/Windows/Fonts/msyh.ttc',size),fill='#233931')
def tile(dst,im,box,x,y,a,b):
 im=im.convert('RGB').crop(box);f=min(a/im.width,b/im.height);im=im.resize((round(im.width*f),round(im.height*f)),Image.Resampling.LANCZOS);dst.paste(im,(x+(a-im.width)//2,y+(b-im.height)//2))
ref=Image.open(ref);b=Image.new('RGB',(1232,849),'#f3eee5');d=ImageDraw.Draw(b)
text(d,19,10,'小队队长窄肩条  |  装上、拆下与两种袖形',27)
text(d,19,59,'设计局部在左。中间两列用同一长枪兵的相同待机时点，右列测试另一种袖形。',17)
for i,t in enumerate(['设计局部','取下 · 留缝条','长枪兵 · 装上','刀盾兵 · 装上']):text(d,24+i*307,103,t,19)
tile(b,ref,(1109,176,1458,536),8,146,296,304)
tile(b,ref,(1475,176,1852,545),8,465,296,304)
for j,(job,state) in enumerate([('blue-right','BASE'),('blue-right','NEW'),('brown-right','NEW')]):
 for row,view in enumerate(('IDLE_THREEQ','IDLE_HIGH')):
  tile(b,grab(job,view,state),(330,297,624,542) if row==0 else (348,310,661,529),311+307*j,146+319*row,296,304)
text(d,20,801,'褐衣上的色差更清楚。蓝衣上的条带主要靠暖褐收边辨认。实拍为候选体型，正式佩戴侧待定。',16)
b.save(out/'SHOULDER_COMPARISON.png')
b=Image.new('RGB',(1275,647),'#f3eee5');d=ImageDraw.Draw(b)
text(d,17,9,'佩戴侧与动作取景',27)
text(d,17,57,'上排为长枪兵右肩，下排为长枪兵左肩。抬臂远端和背侧会遮住部分肩条。',17)
for i,(t,k) in enumerate([('待机 · 斜俯','IDLE_HIGH'),('走路 · 斜俯','WALK_HIGH'),('抬臂 · 斜俯','RAISE_HIGH'),('交臂 · 后斜','CROSS_REARHIGH')]):
 x=13+314*i;text(d,x+5,98,t,17)
 for j,s in enumerate(('BASE','NEW')):tile(b,grab('blue-side',k,s),(337,180,718,563),x,132+248*j,306,226)
b.save(out/'ACTION_COMPARISON.png')
b=Image.new('RGB',(1125,553),'#f3eee5');d=ImageDraw.Draw(b)
text(d,19,12,'原尺寸指挥镜头  |  肩条对照',26);text(d,19,59,'每组先给原尺寸，再放大同一裁框。颜色统计只反映屏幕上的局部变化。',17)
for j,h in enumerate(['长枪兵 · 拆下','长枪兵 · 装上','刀盾兵 · 拆下','刀盾兵 · 装上']):text(d,134+242*j,108,h,17)
for i,(k,t) in enumerate([('IDLE_FAR','前斜'),('IDLE_FARREAR','后斜')]):
 y=150+196*i;text(d,18,y+40,t,18)
 for j,(job,st) in enumerate([('blue-right','BASE'),('blue-right','NEW'),('brown-right','BASE'),('brown-right','NEW')]):
  p=grab(job,k,st).crop((517,327,563,379));x=122+242*j
  b.paste(p,(x,y+52));b.paste(p.resize((138,156),Image.Resampling.NEAREST),(x+56,y))
  z=jobs[job]['metrics'][k];text(d,x,y+163,f'变化 ≥16：{z["ge16"]} px' if st=='NEW' else '拆下时的缝条',16)
b.save(out/'DISTANCE_COMPARISON.png')
for k in ('blue-right','brown-right'):
 x=jobs[k]['metrics'];print(k,{m:x[m] for m in ['IDLE_HIGH','IDLE_REARHIGH','IDLE_FAR','IDLE_FARREAR','WALK_FAR','RAISE_HIGH']})
