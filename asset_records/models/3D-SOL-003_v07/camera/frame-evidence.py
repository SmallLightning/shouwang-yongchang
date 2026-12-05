from pathlib import Path
from PIL import Image,ImageDraw,ImageFont
import numpy as np
import hashlib,re,json,sys
root,cam,bb,ref=map(Path,sys.argv[1:]);out=root/'evidence';out.mkdir(exist_ok=True)
get=lambda n,k:Image.open(cam/'frames'/f'{n}_{k}.png').convert('RGB')
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
actual={}
for n,clip,t in re.findall(r'\[ACTION\] FRAME (\w+) (\w+) ([\d.]+) 1080x720',(cam/'DORA_STDOUT.txt').read_text(encoding='utf-8-sig')):
 f=cam/'frames'/(n+'.png');assert Image.open(f).size==(1080,720);actual[n]=dict(clip=clip,t=float(t),sha256=sha(f))
assert len(actual)==56
for n,row in actual.items():
 if n.endswith('_NEW'):assert row['t']==actual[n[:-4]+'_BASE']['t']
old,new=[json.loads((bb/(n+'_POSED_SHOTS.json')).read_bytes()) for n in ('BASE','NEW')]
assert old['shots']==new['shots'] and len(new['shots'])==5 and old['version']==new['version']=='5.2.2' and old['t']==new['t']
def mask(im,y):
 rgb=np.asarray(im)[y,365:710,:].astype(int);r,g,b=rgb.T;return (r>=154)&(r-g>=20)&(r-b>=45)
data={}
for k in ('BASE','NEW'):
 im=get('IDLE_FRONT',k);d={}
 for n,y in [('cheek',491),('jaw',554)]:
  x=np.flatnonzero(mask(im,y))+365
  d[n]=dict(y=y,x_left=int(x[0]),x_right=int(x[-1]),span=int(x[-1]-x[0]+1))
 d['jaw_over_cheek']=round(d['jaw']['span']/d['cheek']['span'],5);data[k]=d
(out/'FRAME_EVIDENCE.json').write_text(json.dumps(dict(reference_sha256=sha(ref),same_native_camera=True,native_sources=[old['source_sha256'],new['source_sha256']],width_slice=data,frames=actual),indent=2),encoding='utf8')
def text(d,x,y,t,size):d.text((x,y),t,font=ImageFont.truetype('C:/Windows/Fonts/msyh.ttc',size),fill='#273c32')
def fit(canvas,im,rect,x,y,w,h):
 m=im.crop(rect).convert('RGB');scale=min(w/m.width,h/m.height);m=m.resize((round(m.width*scale),round(m.height*scale)),Image.Resampling.LANCZOS);canvas.paste(m,(x+(w-m.width)//2,y+(h-m.height)//2))
r=Image.open(ref);paper=Image.new('RGB',(1195,921),'#f3eee4');d=ImageDraw.Draw(paper)
text(d,18,12,'刀盾兵脸型、眉眼和耳廓',30)
text(d,18,60,'上排为设计板，下面两排为同次 Dora 实拍。人物使用同一站姿、机位和照明。',18)
for i,(nm,k,bx) in enumerate([('正面','IDLE_FRONT',(133,29,427,402)),('左侧','IDLE_SIDE',(558,27,893,410)),('右侧','IDLE_OTHERSIDE',(895,27,1221,412))]):
 x=81+i*367;text(d,x+8,100,nm,20)
 fit(paper,r,bx,x,140,345,224)
 for j,v in enumerate(['BASE','NEW']):fit(paper,get(k,v),(360,160,737,637),x,382+j*247,345,228)
for y,t in [(245,'设计'),(485,'v06'),(731,'v07')]:text(d,17,y,t,20)
text(d,20,873,'下颌收窄，眉外侧抬起，虹膜与上睑分层。侧颊接缝、耳背与深度仍有差距。',17)
paper.save(out/'FACE_COMPARISON.png')
paper=Image.new('RGB',(1310,722),'#f3eee4');d=ImageDraw.Draw(paper)
text(d,17,14,'脸部在固定动作时点的表现',28);text(d,17,61,'上排 v06，下排 v07。使用原来的待机、转头、行走和抬手动作。',18)
for i,(n,t) in enumerate([('IDLE_THREEQ','待机斜侧'),('TURN_OTHERQ','转头斜侧'),('WALK_FRONT','行走正面'),('RAISE_OTHERQ','抬手斜侧')]):
 x=13+324*i;text(d,x,104,t+'  %.3f s'%actual[n+'_BASE']['t'],16)
 for j,k in enumerate(('BASE','NEW')):fit(paper,get(n,k),(352,168,734,633),x,135+275*j,315,256)
paper.save(out/'MOTION_COMPARISON.png')
print(data)
