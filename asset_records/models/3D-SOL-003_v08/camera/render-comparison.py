from pathlib import Path
import sys,hashlib,json,re
import numpy as np
from PIL import Image,ImageFont,ImageDraw
cam,native,ref,out=map(Path,sys.argv[1:]);out.mkdir(exist_ok=True)
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
capt={}
for key,clip,t in re.findall(r'\[ACTION\] FRAME (\w+) (\w+) ([\d.]+) 1080x720',(cam/'DORA_STDOUT.txt').read_text(encoding='utf-8-sig')):
 p=cam/'frames'/(key+'.png');assert Image.open(p).size==(1080,720);capt[key]=dict(clip=clip,t=float(t),sha256=sha(p))
assert len(capt)==84
for k,v in capt.items():
 if k.endswith('_NEW'):assert capt[k[:-4]+'_BASE']['t']==v['t']
a,b=[json.loads((native/(n+'_POSED_SHOTS.json')).read_bytes()) for n in ('BASE','NEW')]
assert a['shots']==b['shots'] and len(a['shots'])==5 and a['version']==b['version']=='5.2.2'
get=lambda k,n:Image.open(cam/'frames'/f'{k}_{n}.png').convert('RGB')
rois={}
for name,k,rect in [('front_chest','IDLE_FRONT',(454,257,622,453)),('left_band','IDLE_FRONT',(369,392,455,462)),('back_body','IDLE_REAR',(452,288,629,473)),('front_head_control','IDLE_FRONT',(418,0,660,232))]:
 l,r=(np.asarray(get(k,v).crop(rect)).astype(int) for v in ('BASE','NEW'));mag=abs(l-r).max(2);rois[name]=dict(frame=k,xyxy=rect,different=int((mag>0).sum()),delta_ge16=int((mag>=16).sum()))
assert rois['front_head_control']['different']==0
(out/'CAMERA_EVIDENCE.json').write_text(json.dumps(dict(shots=capt,ref_sha=sha(ref),blockbench_camera_same=True,blockbench_sources=[a['source_sha256'],b['source_sha256']],roi=rois),indent=2),encoding='utf8')
def txt(p,x,y,s,sz=18):p.text((x,y),s,font=ImageFont.truetype('C:/Windows/Fonts/msyh.ttc',sz),fill='#263931')
def tile(b,img,box,x,y,w,h):
 a=img.crop(box).convert('RGB');z=min(w/a.width,h/a.height);a=a.resize((round(a.width*z),round(a.height*z)),Image.Resampling.LANCZOS);b.paste(a,(x+(w-a.width)//2,y+(h-a.height)//2))
r=Image.open(ref);bd=Image.new('RGB',(1170,950),'#f4efe8');p=ImageDraw.Draw(bd)
txt(p,19,11,'刀盾兵短褂和绑袖',30);txt(p,19,57,'上排为设计局部。下两排是 Dora 同次实拍，使用相同待机时点、相机与光照。',19)
items=[('交领与胸侧','IDLE_THREEQ',(32,548,319,818),(369,274,693,476)),('绑袖布层','IDLE_FRONT',(609,548,871,818),(371,376,456,505)),('后肩和腰褶','IDLE_REAR',(1155,548,1454,818),(360,280,715,501))]
for i,(n,k,a,b) in enumerate(items):
 x=86+i*356;txt(p,x+23,111,n,19);tile(bd,r,a,x,145,327,220)
 for j,u in enumerate(('BASE','NEW')):tile(bd,get(k,u),b,x,397+j*240,327,220)
for j,n in enumerate(('设计','v07','v08')):txt(p,17,224+j*242,n,20)
txt(p,19,898,'布层和绑带分段已可见。侧面护袖仍偏方，后褂的体积及暗部层次与设计有差别。',16);bd.save(out/'COAT_COMPARISON.png')
bd=Image.new('RGB',(1282,685),'#f4efe8');p=ImageDraw.Draw(bd)
txt(p,18,9,'动作对照',27);txt(p,18,49,'上排 v07，下排 v08。同一动作内，新旧均取相同的时点。',17)
for i,(k,n) in enumerate([('WALK_THREEQ','行走'),('RAISE_OTHERQ','抬臂'),('ARM_ENTER_THREEQ','交臂起手'),('CROSS_THREEQ','交臂中段')]):
 x=11+i*319;txt(p,x+4,89,n+' %.3f s'%capt[k+'_BASE']['t'],16)
 for j,a in enumerate(('BASE','NEW')):tile(bd,get(k,a),(305,237,770,620),x,121+j*270,310,251)
bd.save(out/'MOTION_COMPARISON.png')
print(rois)
