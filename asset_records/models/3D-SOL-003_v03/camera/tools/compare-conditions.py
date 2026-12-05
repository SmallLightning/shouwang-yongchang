"""Compare real Dora captures within one run. Only the shield-bearing actor may change."""
import hashlib,itertools,json,re,random,secrets,sys
from pathlib import Path
from PIL import Image,ImageDraw,ImageFont
import numpy as np
repo,job=map(Path,sys.argv[1:]);frames=job/'frames';out=job
modes=['BASE','POSE','CLOTH','BOTH']; allmodes=modes+['PANTS','PANTSPOSE']; near=['FRONT','THREEQ','SIDE','REAR','HIGH']; far=['FAR15','FAR15_REAR']
roles=['archer','spearman','guard','enemy']
order={'FAR15':[2,0,3,1],'FAR15_REAR':[1,3,0,2]}
sha=lambda path:hashlib.sha256(path.read_bytes()).hexdigest()
diff=lambda a,b:np.abs(a.astype('i2')-b.astype('i2')).max(2)
def bbox(mask):
 y,x=np.where(mask)
 if not len(x):return []
 return list(map(int,[x.min(),y.min(),x.max()+1,y.max()+1]))
def spans(mask,minsize=1):
 x=np.flatnonzero(mask)
 return [[int(chunk[0]),int(chunk[-1])+1] for chunk in np.split(x,np.flatnonzero(np.diff(x)>1)+1) if len(chunk)>=minsize]
def get(view,mode):
 return np.array(Image.open(frames/f'{view}_{mode}.png').convert('RGB'))
def stats(mask):
 b=bbox(mask);return {'bbox_xyxy_exclusive':b,'width_height':[b[2]-b[0],b[3]-b[1]],'pixels':int(mask.sum())}
comparisons=[('BASE','POSE'),('BASE','CLOTH'),('POSE','BOTH'),('CLOTH','BOTH'),('BASE','BOTH'),('BASE','PANTS'),('POSE','PANTSPOSE'),('PANTS','CLOTH'),('PANTSPOSE','BOTH'),('PANTS','PANTSPOSE')]
log=(job/'DORA_STDOUT.txt').read_text('utf-8-sig')
poses=dict((k,float(t)) for k,t in re.findall(r'\[STANCE\] FROZEN (\w+) ([\d.]+)',log))
items=re.findall(r'\[STANCE\] SHOT (\w+) ([\d.]+) (\d+)x(\d+)',log)
assert set(poses)=={"BASE","POSE","CLOTH","BOTH","PANTS","PANTSPOSE","LEGACY"} and max(poses.values())-min(poses.values())<.0001 and len(items)==77
assert set(p.stem for p in frames.glob('*.png'))=={z[0] for z in items}
data={'same_run_elapsed_seconds':poses,'renderer':re.search(r'\[STANCE\] ENGINE (\S+)',log)[1],'frames':{},'conditions':{},'pair_differences':{},'front_lower_body':{},'scene_inputs_sha256':sha(job/'STAGE_INPUTS.json')}
for n,t,w,h in items:
 p=frames/(n+'.png');assert Image.open(p).size==(1080,720) and (int(w),int(h))==(1080,720)
 data['frames'][n]={'sha256':sha(p),'runtime_capture_s':float(t)}
tiles={}
for view in near+far:
 empty=get(view,'EMPTY');base=get(view,'BASE');assert np.array_equal(base,get(view,'BASE_AGAIN')),view
 assert np.array_equal(base,get(view,'LEGACY')),('adding pose changed Idle',view)
 isfar=view in far
 raw={k:get(view,k) for k in allmodes}
 if isfar:
  assert np.array_equal(empty,get(view,'EMPTY_AGAIN'))
  ma=diff(get(view,'BASE_BARE'),empty)>=16
  x=np.flatnonzero(ma.any(0));sections=[c for c in np.split(x,np.flatnonzero(np.diff(x)>5)+1) if len(c)]
  assert len(sections)==4,view
  div=[0,*[(int(a[-1])+int(b[0])+1)//2 for a,b in zip(sections,sections[1:])],1080]
  ranges={roles[r]:(a,b) for r,a,b in zip(order[view],div,div[1:])}
 else:ranges={'guard':(0,1080)}
 for suffix in (['','_BARE'] if isfar else ['']):
  dd={k:(raw[k] if not suffix else get(view,k+suffix)) for k in allmodes}
  under=diff(dd['BASE'],empty)>=16
  for k,a in dd.items():
   vis=diff(a,empty)>=16
   for role,(l,r) in ranges.items():
    selected=np.zeros_like(vis);selected[:,l:r]=vis[:,l:r];s=stats(selected)
    if isfar and not suffix:
     oldbbox=bbox(under[:,l:r]);cx=l+(oldbbox[0]+oldbbox[2])//2;cy=(oldbbox[1]+oldbbox[3])//2
     bx=(cx-28,cy-28,cx+28,cy+28);tile=a[bx[1]:bx[3],bx[0]:bx[2]]
     assert int(vis[bx[1]:bx[3],bx[0]:bx[2]].sum())==int(selected.sum())
     s['crop_xyxy']=bx;tiles[(view,k,role)]=Image.fromarray(tile)
    data['conditions'][f'{view}_{k}{suffix}_{role}']=s
   if view=='FRONT':
    box=bbox(vis);top,bottom=box[1],box[3]-1
    rows={}
    for name,frac in [('thigh',.74),('shoe',.96)]:
     y=round(top+frac*(bottom-top));intervals=spans(vis[y],3);assert intervals
     rows[name]={'y':y,'spans':intervals,'full_width':intervals[-1][1]-intervals[0][0],
       'relative_total_span':(intervals[-1][1]-intervals[0][0])/(bottom-top+1),
       'interval_widths':[r-l for l,r in intervals],
       'gap_between_legs':(intervals[1][0]-intervals[0][1] if len(intervals)==2 else None)}
    data['front_lower_body'][k]={'body_height':bottom-top+1,'top':top,'bottom':bottom,'rows':rows}
  l,r=ranges['guard']
  for a,b in comparisons:
   delta=diff(dd[a],dd[b]);assert not delta[:,:l].any() and not delta[:,r:].any()
   data['pair_differences'][f'{view}{suffix}_{a}_to_{b}']={'different':int((delta>0).sum()),'delta_ge16':int((delta>=16).sum()),'bounds':bbox(delta>0)}
def w(d,xy,s,sz=17,b=False):
 d.text(xy,s,font=ImageFont.truetype('C:/Windows/Fonts/'+('msyhbd.ttc' if b else 'msyh.ttc'),sz),fill='#283f38')
ref=repo/'asset_records/models/3D-SOL-003_v01/REFERENCE_MAIN_DRAFT_v01.png'
def fit(im,box,dims):
 a=im.crop(box);f=min(dims[0]/a.width,dims[1]/a.height);return a.resize((round(a.width*f),round(a.height*f)),Image.Resampling.LANCZOS)
def center(board,x,y,width,height,t):
 board.paste(t,(x+(width-t.width)//2,y+(height-t.height)//2))
board=Image.new('RGB',(1320,842),'#f2eee6');pen=ImageDraw.Draw(board)
w(pen,(25,15),'刀盾兵的宽站姿与衣裤轮廓',32,True)
w(pen,(26,65),'左列为设计候选。其余四列均为本轮 Dora 实拍，固定镜头、照明和动作时点。',17)
headers=['设计候选','v02 原版','只改站姿','只改衣裤与鞋','站姿＋衣裤与鞋']
pos=[18,276,534,792,1050]; width=248
for i,h in enumerate(headers):w(pen,(pos[i]+12,106),h,21,True)
for i,k in enumerate(['REF',*modes]):
 x=pos[i];im=Image.open(ref if i==0 else frames/f'FRONT_{k}.png').convert('RGB')
 img=fit(im,((108,14,383,504) if i==0 else (366,57,714,651)),(width,371));center(board,x,143,width,371,img)
 src=Image.open(ref if i==0 else frames/f'THREEQ_{k}.png').convert('RGB')
 img=fit(src,((1414,244,1633,499) if i==0 else (427,358,648,650)),(width,224));center(board,x,555,width,224,img)
 if i:
  ms=data['front_lower_body'][k]['rows'];w(pen,(x+7,787),f'腿部总跨 {ms["thigh"]["relative_total_span"]:.1%}　鞋 {ms["shoe"]["relative_total_span"]:.1%}',14)
 else:w(pen,(x+9,787),'腿部总跨约 36.8%　鞋约 40.5%',14)
w(pen,(25,517),'斜侧下身细节',19,True);w(pen,(26,817),'百分比取正面人物身高的 74% 和 96% 两行，用于比较画面轮廓。设计稿与实机的投影略有不同。',14)
board.save(out/'LOWER_BODY_COMPARISON.png',optimize=True)
bd=Image.new('RGB',(1250,487),'#f2eee6');pd=ImageDraw.Draw(bd)
w(pd,(26,15),'指挥远景里的下身轮廓',29,True);w(pd,(27,63),'每格保留原尺寸，右侧是同一片图的 3 倍最近邻放大。最后一列的敌兵保持原样。',17)
for j,h in enumerate(headers[1:]+['基础敌兵']):w(pd,(153+218*j,106),h,18,True)
for n,view in enumerate(far):
 y=152+n*153;w(pd,(24,y+40),['前斜','相反侧'][n],17,True)
 for j,(k,role) in enumerate([(k,'guard') for k in modes]+[('BASE','enemy')]):
  tile=tiles[view,k,role].crop((9,8,47,48));x=150+218*j;bd.paste(tile,(x,y+35));bd.paste(tile.resize((114,120),Image.Resampling.NEAREST),(x+49,y))
bd.save(out/'FAR_COMPARISON.png',optimize=True)
# Mask labels, randomize both the condition per row and four actors per row.
# Include base and both only. Using every factorial cell would repeatedly expose the same actors before scoring.
case=[(v,k) for v in far for k in ('BASE','BOTH')]
keyfile=out/'BLIND_KEY.json';seed=int(json.loads(keyfile.read_bytes())['seed']) if keyfile.exists() else secrets.randbits(64)
rand=random.Random(seed);rand.shuffle(case);key={}
blind=Image.new('RGB',(450,322),'#efede7');p=ImageDraw.Draw(blind)
for j in range(4):w(p,(69+j*102,2),str(j+1),15)
for i,(v,k) in enumerate(case):
 sh=roles[:];rand.shuffle(sh);row='ABCD'[i];key[row]={'camera':v,'condition':k,'roles':sh}
 y=29+i*69;w(p,(12,y+17),row,16)
 for j,role in enumerate(sh):
  x=51+j*102;tile=tiles[v,k,role];blind.paste(tile,(x,y))
  assert np.array_equal(np.asarray(tile),np.asarray(blind.crop((x,y,x+56,y+56))))
blind.save(out/'BLIND_NATIVE.png')
keyfile.write_text(json.dumps({'seed':str(seed),'key':key,'image_sha256':sha(out/'BLIND_NATIVE.png')},indent=2)+'\n',encoding='utf8')
data['reference_input_sha256']=sha(ref)
(out/'CAPTURE_EVIDENCE.json').write_text(json.dumps(data,indent=2)+'\n',encoding='utf8')
print({k:dict((key,(round(v['relative_total_span'],3),v['gap_between_legs'])) for key,v in z['rows'].items()) for k,z in data['front_lower_body'].items()})

