import sys,json,re,hashlib
from pathlib import Path
import numpy as np
from PIL import Image,ImageDraw,ImageFont
out,ref=map(Path,sys.argv[1:3]);frames=out/'frames';H=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
rx=r'\[WAIST\] FRAME (\w+) (\w+) ([\d.]+) 1080x720';shots=re.findall(rx,(out/'DORA_STDOUT.txt').read_text(encoding='utf-8-sig'));assert len(shots)==len(list(frames.glob('*.png')))==176
info={};groups={};modes=['OLD_BODY_ID','OLD_ALONE','BODY_ID','ALONE','BASE','EDGE','SASH','FINAL']
for tag,clip,t in shots:
 mode=next(k for k in modes if tag.endswith('_'+k));s=tag[:-1-len(mode)];p=frames/(tag+'.png');assert Image.open(p).size==(1080,720);info[tag]=dict(clip=clip,t=float(t),sha256=H(p));groups.setdefault(s,{})[mode]=float(t)
def read(s,k):return np.asarray(Image.open(frames/(s+'_'+k+'.png')).convert('RGB')).astype(int)
def fg(s,m):
 a=read(s,m);return (a[:,:,0]>130)&(a[:,:,2]>130)&(a[:,:,0]-a[:,:,1]>55)&(a[:,:,2]-a[:,:,1]>55)
def rect(z):
 y,x=np.where(z);return None if not len(x) else [int(x.min()),int(y.min()),int(x.max()+1),int(y.max()+1)]
res={}
for s,gm in groups.items():
 assert set(gm)==set(modes) and max(gm.values())-min(gm.values())<.000002
 rr={}
 for label,body,al,real in [('old','OLD_BODY_ID','OLD_ALONE','BASE'),('new','BODY_ID','ALONE','FINAL')]:
  visible=fg(s,body);alone=fg(s,al);assert alone.any()
  outlier=int((visible&~alone).sum());assert outlier<=max(10,int(visible.sum()*.004)),(s,label,outlier)
  assert not fg(s,real).any()
  y,x=np.where(visible);rr[label]=dict(visible_px=int(visible.sum()),alone_px=int(alone.sum()),visible_fraction=round(float((visible&alone).sum()/alone.sum()),5),visible_rect=rect(visible),solo_rect=rect(alone),centroid=[round(float(x.mean()),2),round(float(y.mean()),2)] if len(x) else None,outside_isolated=outlier)
 rr['color_change_pixels']={};base=read(s,'BASE');e=read(s,'EDGE');sh=read(s,'SASH');f=read(s,'FINAL')
 for l,a,b in [('base_edge',base,e),('base_sash',base,sh),('sash_final',sh,f),('base_final',base,f)]:
  d=abs(a-b).max(2);rr['color_change_pixels'][l]={'delta16':int((d>=16).sum()),'bounds':rect(d>=16)}
 res[s]=rr
(out/'CAMERA_EVIDENCE.json').write_text(json.dumps({'source_png_sha256':H(ref),'frames':info,'views':res,'notes':'colored FULL and isolated use the exact long-tail triangles and the same skin. Visible coverage is camera-specific and includes intentional occlusion by knot or hand. Natural frames are unmodified.'},indent=1),encoding='utf8')
ft='C:/Windows/Fonts/msyh.ttc'
def text(d,x,y,s,z,fill='#263a34'):d.text((x,y),s,font=ImageFont.truetype(ft,z),fill=fill)
def tile(board,im,box,xy,w,h):
 t=im.convert('RGB').crop(box);s=min(w/t.width,h/t.height);t=t.resize((round(t.width*s),round(t.height*s)),Image.Resampling.NEAREST);board.paste(t,(xy[0]+(w-t.width)//2,xy[1]+(h-t.height)//2))
def get(s,m):return Image.open(frames/(s+'_'+m+'.png'))
r=Image.open(ref);bd=Image.new('RGB',(1320,792),'#f1ede4');p=ImageDraw.Draw(bd)
text(p,24,12,'刀盾兵腰带与侧腰返修  |  设计候选和 Dora 同帧实拍',28)
text(p,26,60,'原稿在左。三种模型使用同一站姿、镜头和光照。斜侧栏比较布结、浅色内摆和长带尾的前后位置。',17)
for i,h in enumerate(['设计候选','v03','只改布结与垂带','v04 合并候选']):text(p,22+i*325,105,h,20)
refboxes=[(121,210,375,385),(1400,209,1640,392)]
for j,(s,tag) in enumerate([('STAND_F','正面'),('STAND_Q','斜侧')]):
 y=146+j*277
 tile(bd,r,refboxes[j],(12,y),313,259)
 for i,m in enumerate(['BASE','SASH','FINAL']):
  tile(bd,get(s,m),(345,308,727,610) if j==0 else (368,300,710,583),(338+i*325,y),310,259)
text(p,22,711,'实拍与原图的透视和照明不同。角色图集沿用 v03，主身的肤色、褐衣和布边仍明显比原稿平。',17)
text(p,22,751,'全部对照保留九段原动作。远景辨识与整人验收另列。',15);bd.save(out/'WAIST_COMPARISON.png')
bd=Image.new('RGB',(1435,663),'#f1ede4');p=ImageDraw.Draw(bd);text(p,20,9,'长带受遮挡的程度  |  实际姿势与几何显色检查',25)
text(p,20,50,'上排为自然材质，下排只给长带标色。百分比为同一视角下仍可见的长带面积，相对单独绘制该带；被手遮住也会降低。',16)
for i,(s,l) in enumerate([('STAND_F','站立 · 正面'),('STAND_Q','站立 · 斜侧'),('WALK_A_Q','行走 · 斜侧'),('BEND_Q','深屈 · 斜侧'),('ARM_ENTER_Q','交臂起手 · 斜侧')]):
 x=12+i*285;text(p,x+3,88,l,17);box=(367,304,711,590) if s=='STAND_F' else (370,279,717,584)
 for j,m in enumerate(['FINAL','BODY_ID']):tile(bd,get(s,m),box,(x,123+j*240),276,226)
 text(p,x+3,606,'显露 '+format(res[s]['new']['visible_fraction'],'.1%'),17)
bd.save(out/'SASH_VISIBILITY.png')
bd=Image.new('RGB',(1260,714),'#f1ede4');p=ImageDraw.Draw(bd);text(p,17,10,'保留公共交臂动作  |  局部修形与动作原帧',26)
text(p,17,55,'第一排 v03，第二排合并候选。新旧角色在每一列严格共用时刻，起手、回落和胸前姿势分别观察。',16)
for i,(s,l) in enumerate([('ARM_ENTER_Q','起手 · 斜侧'),('ARM_ENTER_S','起手 · 侧面'),('ARM_HELD_F','中段 · 正面'),('ARM_EXIT_Q','回落 · 斜侧')]):
 x=13+312*i;text(p,x,93,l+' %.3f s'%next(iter(groups[s].values())),16)
 for j,m in enumerate(['BASE','FINAL']):tile(bd,get(s,m),(345,178,736,521) if s!='ARM_HELD_F' else (330,100,749,461),(x,128+j*270),301,258)
bd.save(out/'CROSSARMS_COMPARISON.png')
for s in ['STAND_F','STAND_Q','STAND_QR','WALK_A_Q','WALK_B_Q','BEND_Q','ARM_ENTER_Q','ARM_HELD_Q']:
 print(s,[(c,res[s][c]['visible_fraction'],res[s][c]['visible_rect']) for c in ('old','new')])