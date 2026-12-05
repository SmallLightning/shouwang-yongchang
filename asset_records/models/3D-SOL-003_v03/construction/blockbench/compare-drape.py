"""Pair actual Blockbench canvas frames at t=.28; measure front-facing linen using its sampled RGB hue."""
import sys,json,hashlib,itertools
from PIL import Image,ImageDraw,ImageFont
from pathlib import Path
import numpy as np
r,w=map(Path,sys.argv[1:3]);refs=r/'asset_records/models/3D-SOL-003_v01/REFERENCE_MAIN_DRAFT_v01.png'
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
brd=Image.new('RGB',(1272,806),'#f1ede5');draw=ImageDraw.Draw(brd)
def font(s):return ImageFont.truetype('C:/Windows/Fonts/msyh.ttc',s)
def txt(x,y,t,s,col='#34443e'):draw.text((x,y),t,font=font(s),fill=col)
def shot(im,box,x,y,ww,hh):
 part=im.crop(box).convert('RGBA');can=Image.new('RGBA',part.size,'#e9e1d4');can.alpha_composite(part);a=min(ww/part.width,hh/part.height);sz=(round(part.width*a),round(part.height*a));part=can.convert('RGB').resize(sz,Image.Resampling.LANCZOS);brd.paste(part,(x+(ww-sz[0])//2,y+(hh-sz[1])//2))
txt(23,11,'刀盾兵　短衣下摆与裤料的遮挡关系',29);txt(24,62,'同一双鞋、同一待机姿势。两列模型都取自 Blockbench 5.2.2 原生画布，动作取样点为 0.28 秒。',17)
for i,n in enumerate(('项目设计稿（候选）','上一版衣摆','本轮衣摆与腰带尾')):txt(28+i*415,108,n,21)
sources={t:json.loads((w/(t+'_POSED_SHOTS.json')).read_bytes()) for t in ['BASE','NEW']}
assert sources['BASE']['shots']==sources['NEW']['shots'] and all(s['clip']=='ModerateIdleDraft' and s['t']==.28 for s in sources.values())
data={'scope':'Native Blockbench 5.2.2, camera, time, outfit-independent stand and original shoes controlled. No Dora or full reference match verdict.','clip':'ModerateIdleDraft','time':.28,'camera_matrices_match_all_four_views':True,'reference_sha256':sha(refs),'sha256':{p.name:sha(p) for p in sorted((w/'posed-frames').glob('*.png'))},'front_linen_rows':{},'sidecheck':{}}
for j,(view,lab,design,box) in enumerate([('FRONT','正面',(135,242,358,389),(410,235,925,535)),('THREEQ','斜侧',(1394,235,1624,390),(448,272,904,558))]):
 y=158+j*305;txt(27,y,lab,17)
 shot(Image.open(refs),design,27,y+32,387,243)
 for i,t in enumerate(('BASE','NEW')):shot(Image.open(w/'posed-frames'/f'{t}_{view}.png'),box,440+i*415,y+32,385,243)
 x0,x1=(490,851) if view=='FRONT' else (500,832)
 for t in ('BASE','NEW'):
  im=np.asarray(Image.open(w/'posed-frames'/f'{t}_{view}.png').convert('RGBA')).astype(float)
  rr,gg,bb,aa=im.transpose(2,0,1);mask=(aa>250)&(rr>75)&(rr<155)&((gg-bb)/(rr+.001)>.137)&((rr-gg)/(rr+.001)<.125)&(rr>gg)&(gg>bb)
  if view=='FRONT':
   for line in (420,425,430):
    idx=np.flatnonzero(mask[line,x0:x1])+x0
    data['front_linen_rows'].setdefault(str(line),{})[t]={'hit_pixels':len(idx),'x_min_max':[int(idx[0]),int(idx[-1])] if len(idx) else None}
  else:
   data['sidecheck'][t]=int(mask[424:486,x0:x1].sum())
data.update(front_sampling_window_inclusive_x=[490,850],sidecheck_rect_xywh=[500,424,332,62],pixel_test={'meaning':'subset of directly illuminated neutral-warm linen pixels; skin/sash are out of sample rows','alpha_min_exclusive':250,'red_exclusive':[75,155],'green_minus_blue_over_red_min_exclusive':.137,'red_minus_green_over_red_max_exclusive':.125,'order':'r>g>b'})
txt(26,768,'前：浅麻下层跨过两条裤腿；斜侧：深色裤料在下摆下方露出。外角、摆缝与布褶仍保留方块转折。',17)
brd.save(w/'CLOTH_COMPARISON.png',optimize=True)
(w/'CAMERA_COMPARISON.json').write_text(json.dumps(data,indent=2)+'\n',encoding='utf8')
print(data['front_linen_rows'],data['sidecheck'])
