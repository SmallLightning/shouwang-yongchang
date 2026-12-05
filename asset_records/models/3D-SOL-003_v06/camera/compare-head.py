import sys,json,re,hashlib
from pathlib import Path
from PIL import Image,ImageDraw,ImageFont
import numpy as np
cam,native,dist,ref,o=map(Path,sys.argv[1:]);o.mkdir(exist_ok=True)
H=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
log=(cam/'DORA_STDOUT.txt').read_text(encoding='utf-8-sig')
shots={}
for n,clip,t in re.findall(r'\[ACTION\] FRAME (\w+) (\w+) ([\d.]+) 1080x720',log):
 p=cam/'frames'/(n+'.png');assert Image.open(p).size==(1080,720);shots[n]={'clip':clip,'seconds':float(t),'sha256':H(p)}
assert len(shots)==56
for key,row in shots.items():
 if key.endswith('_BASE'):assert shots[key[:-4]+'NEW']['seconds']==row['seconds']
old,new=[json.loads((native/(k+'_POSED_SHOTS.json')).read_bytes()) for k in ('BASE','NEW')]
assert old['version']==new['version']=='5.2.2' and old['clip']==new['clip']=='ModerateIdleDraft'
assert old['shots']==new['shots'] and len(new['shots'])==5
def get(n,k):return Image.open(cam/'frames'/(n+'_'+k+'.png')).convert('RGB')
def rgb(n,k,box):return np.asarray(get(n,k).crop(box)).astype(int)
def mask(a,kind):
 r,g,b=np.moveaxis(a,2,0)
 if kind=='skin_front':return (r>155)&(r-g>28)&(g-b>12)
 if kind=='dark_hair':return (r<68)&(g<58)&(b<54)
 return (r>=50)&(g>=45)&(b>=30)&(r-g<30)&(g-b<28)
regions={}
for k,mode,box in [('IDLE_FRONT','skin_front',(399,298,679,316)),('IDLE_REAR','dark_hair',(413,439,666,538))]:
 b,n=(mask(rgb(k,rev,box),mode) for rev in ('BASE','NEW'));regions[mode]={'frame':k,'box':box,'old_px':int(b.sum()),'new_px':int(n.sum())}
eyebox=[(433,388,512,444),(569,388,648,444)]
for i,b in enumerate(eyebox):
 a,n=(rgb('IDLE_FRONT',k,b) for k in ('BASE','NEW'));regions['eye_strip_'+str(i)]={'box':b,'different_pixels':int(np.any(a!=n,axis=2).sum())}
(o/'CAMERA.json').write_text(json.dumps(dict(ref=H(ref),native_sources=[old['source_sha256'],new['source_sha256']],native_pose=old['t'],same_native_camera=True,regions=regions,frames=shots),indent=2),encoding='utf-8')
board=Image.new('RGB',(1375,937),'#f4efe7');d=ImageDraw.Draw(board);font='C:/Windows/Fonts/msyh.ttc'
def text(d,x,y,s,z):d.text((x,y),s,font=ImageFont.truetype(font,z),fill='#273c36')
def tile(canvas,image,box,x,y,w,h):
 im=image.crop(box).convert('RGB');scale=min(w/im.width,h/im.height);im=im.resize((round(im.width*scale),round(im.height*scale)),Image.Resampling.LANCZOS);canvas.paste(im,(x+(w-im.width)//2,y+(h-im.height)//2))
text(d,19,14,'刀盾兵发髻、鬓发与后带',32);text(d,20,62,'上排为项目头部设计板。下两排来自同一次 Dora 运行，固定灯光、镜头和待机时刻。',18)
for i,title in enumerate(['正面','左侧','右侧','背面']):
 x=82+i*319;text(d,x+7,112,title,19)
 if i==0:box=(103,24,454,342)
 elif i==1:box=(551,22,862,337)
 elif i==2:box=(902,19,1222,336)
 else:box=(1326,26,1660,348)
 tile(board,Image.open(ref),box,x,144,300,235)
 for j,rev in enumerate(['BASE','NEW']):
  k=['IDLE_FRONT','IDLE_SIDE','IDLE_OTHERSIDE','IDLE_REAR'][i]
  tile(board,get(k,rev),(354,135,725,618),x,398+j*255,300,235)
for y,h in [(253,'设计'),(506,'v05'),(761,'v06')]:text(d,15,y,h,19)
text(d,20,901,'发髻后移，鬓发分为两束，背带布结和双尾更分明。脸形、眉眼及发片的方阶仍与参考有明显差别。',16);board.save(o/'HAIR_COMPARISON.png')
board=Image.new('RGB',(1320,710),'#f4efe7');d=ImageDraw.Draw(board)
text(d,18,13,'实体发块随头部动作的实拍对照',26);text(d,18,62,'上排 v05，下排 v06。每列旧、新都停在同一时刻。',17)
for i,(k,t) in enumerate([('IDLE_HIGH','高位待机'),('TURN_THREEQ','转头近景'),('WALK_OTHERQ','行走近景'),('RAISE_SIDE','抬臂侧视')]):
 x=16+i*325;text(d,x,104,t+'  '+format(shots[k+'_BASE']['seconds'],'.3f')+' s',17)
 for j,kd in enumerate(('BASE','NEW')):tile(board,get(k,kd),(303,103,764,661),x,133+j*275,310,260)
board.save(o/'MOTION_COMPARISON.png')
# Use unchanged prior cast and compare raw pixel crops plus nearest-neighbor enlargements.
board=Image.new('RGB',(1055,426),'#f4efe7');d=ImageDraw.Draw(board)
text(d,16,13,'指挥镜头里的发髻变化',26);text(d,16,57,'同一图格左侧原尺寸，右侧放大三倍。基础敌兵沿用原件。',16)
for j,t in enumerate(['v05 刀盾兵','v06 刀盾兵','基础敌兵']):text(d,186+274*j,98,t,18)
for i,(view,side,slots) in enumerate([('FAR15','前斜',[0,2]),('FAR15_REAR','后斜',[3,1])]):
 y=134+i*140;text(d,15,y+37,side,18)
 F=lambda key:np.array(Image.open(dist/'frames'/f'{view}_{key}.png').convert('RGB'))
 a,b,e=(F(k) for k in ('BASE','BOTH','EMPTY'))
 mask0=abs(a.astype(int)-e.astype(int)).max(2)>=16;x=np.where(mask0.any(0))[0];blocks=np.split(x,np.where(np.diff(x)>12)[0]+1)
 for j,(idx,z) in enumerate([(slots[0],a),(slots[0],b),(slots[1],a)]):
  c=blocks[idx];yy,xx=np.where(mask0[:,c[0]:c[-1]+1]);cx=int((xx.min()+xx.max())*.5)+c[0];cy=int((yy.min()+yy.max())*.5)
  img=Image.fromarray(z[cy-22:cy+22,cx-22:cx+22]);u=173+274*j
  board.paste(img,(u,y+43));board.paste(img.resize((132,132),Image.Resampling.NEAREST),(u+55,y))
board.save(o/'DISTANCE_COMPARISON.png')
print(regions)
