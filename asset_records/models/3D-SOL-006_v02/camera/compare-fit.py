import sys,json,hashlib,re
from pathlib import Path
from PIL import Image,ImageFont,ImageDraw
import numpy as np
w,ref=map(Path,sys.argv[1:]);out=w/'evidence';out.mkdir(exist_ok=True)
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
l=w/'verified-left';r=w/'verified-sides';native=w/'native-verified'
def capture(c):
 rows={}
 for n,clip,t in re.findall(r'\[ACTION\] FRAME (\w+) (\w+) ([\d.]+) 1080x720',(c/'DORA_STDOUT.txt').read_text(encoding='utf-8-sig')):
  p=c/'frames'/(n+'.png');assert Image.open(p).size==(1080,720);rows[n]=dict(clip=clip,t=float(t),sha=sha(p))
 assert len(rows)==84
 for k,z in rows.items():
  if k.endswith('_NEW'):assert z['t']==rows[k[:-4]+'_BASE']['t']
 return rows
left,sides=capture(l),capture(r)
get=lambda c,n,s:Image.open(c/'frames'/f'{n}_{s}.png').convert('RGB')
native_metadata=[json.loads((native/(t+'_POSED_SHOTS.json')).read_bytes()) for t in ('BASE','NEW')]
assert native_metadata[0]['shots']==native_metadata[1]['shots'] and native_metadata[0]['clip']==native_metadata[1]['clip']=='SupportArmDraft'
deltas={}
for k in ('IDLE_FRONT','SUPPORTED_THREEQ','SUPPORTED_HIGH','CAREWALK_A_HIGH','CAREWALK_B_FRONT','RAISE_OTHERQ','WALK_FRONT'):
 a,b=[np.asarray(get(l,k,s)).astype(int) for s in ('BASE','NEW')];diff=abs(b-a).max(2);y,x=np.where(diff>0);assert len(x)>0
 deltas[k]=dict(pixels=len(x),delta_ge16=int((diff>=16).sum()),rect=[int(x.min()),int(y.min()),int(x.max()+1),int(y.max()+1)])
(out/'CAPTURE.json').write_text(json.dumps(dict(left_control=left,mirror=sides,same_native_camera=True,native_sources=[o['source_sha256'] for o in native_metadata],pixel_difference_left=deltas,reference_sha256=sha(ref)),indent=2),encoding='utf8')
bd=Image.new('RGB',(1240,799),'#f4eee5');p=ImageDraw.Draw(bd)
def txt(x,y,s,sz):
 p.text((x,y),s,font=ImageFont.truetype('C:/Windows/Fonts/msyh.ttc',sz),fill='#2a3c35')
def fit(img,box,x,y,w,h):
 a=img.crop(box);f=min(w/a.width,h/a.height);a=a.resize((round(a.width*f),round(a.height*f)),Image.Resampling.LANCZOS);bd.paste(a,(x+(w-a.width)//2,y+(h-a.height)//2))
txt(19,10,'3D-SOL-006 短臂布整身试装',30)
txt(19,58,'左列为原设计袖样，右三列为 Dora 实拍。两侧佩戴均用同一原角色候选试装。',18)
for i,t in enumerate(('设计局部','同姿空袖','左侧佩戴','右侧佩戴')):
 txt(25+306*i,111,t,20)
img=Image.open(ref).convert('RGB')
fit(img,(647,163,1090,673),8,154,294,256)
fit(img,(1144,162,1605,657),8,460,294,252)
for i,(c,k) in enumerate(((l,'BASE'),(r,'NEW'),(r,'BASE'))):
 x=311+306*i
 fit(get(c,'SUPPORTED_THREEQ',k),(367,246,708,520),x,154,292,252)
 fit(get(c,'CAREWALK_A_HIGH',k),(350,234,720,597),x,453,292,260)
txt(22,730,'上排扶臂待机，下排慢走途中。袖口和肘部可见，项目正式适配角色与佩戴侧待核。',17)
bd.save(out/'FULL_FIT_COMPARISON.png')
bd=Image.new('RGB',(1254,608),'#f4eee5');p=ImageDraw.Draw(bd)
txt(17,8,'当前姿态与慢走取样',28)
txt(18,52,'前三列用左侧候选，最后一列为右侧候选。所有截图使用同一 R1 体型。',17)
for i,(c,k,s,t) in enumerate([(r,'SUPPORTED_FRONT','NEW','正面扶臂'),(r,'SUPPORTED_HIGH','NEW','高位斜俯'),(r,'CAREWALK_B_FRONT','NEW','慢走相位二'),(r,'SUPPORTED_FRONT','BASE','右侧对照')]):
 x=12+i*310;txt(x+7,101,t,18)
 crop=(401,51,687,696) if 'FRONT' in k else (369,25,729,720)
 fit(get(c,k,s),crop,x,137,300,443)
bd.save(out/'POSTURE_COMPARISON.png')
print(deltas)
