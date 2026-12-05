from pathlib import Path
import numpy as np,sys,json,random,secrets,re,hashlib
from PIL import Image,ImageDraw,ImageFont
job=Path(sys.argv[1]);frames=job/'frames';get=lambda n:np.array(Image.open(frames/(n+'.png')).convert('RGB'));tiles={};m={}
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
def delta(a,b):return abs(a.astype(int)-b.astype(int)).max(2)
names=['archer','spearman','guard','enemy'];order={'FAR15':[2,0,3,1],'FAR15_REAR':[1,3,0,2]};metrics={}
log=(job/'DORA_STDOUT.txt').read_text(encoding='utf-8-sig')
assert '[STANCE] DONE 14' in log and len(list(frames.glob('*.png')))==14
t=[float(v) for v in re.findall(r'\[STANCE\] FROZEN \w+ ([\d.]+)',log)];assert len(t)==7 and max(t)-min(t)<.0001
for view,slots in order.items():
 empty=get(view+'_EMPTY');assert np.array_equal(empty,get(view+'_EMPTY_AGAIN'));assert np.array_equal(get(view+'_BASE'),get(view+'_BASE_AGAIN'));metrics[view]={}
 for suff in ['','_BARE']:
  a=get(view+'_BASE'+suff);b=get(view+'_BOTH'+suff);fg=delta(a,empty)>=16
  cols=np.where(fg.any(0))[0];blocks=np.split(cols,np.where(np.diff(cols)>12)[0]+1);assert len(blocks)==4
  cut=[0]+[(int(e[-1])+int(f[0])+1)//2 for e,f in zip(blocks,blocks[1:])]+[1080]
  for i,role in enumerate([names[j] for j in slots]):
   l,r=cut[i:i+2];dh=delta(a,b)[:,l:r];y,x=np.where(fg[:,l:r]);cx=l+(int(x.min())+int(x.max())+1)//2;cy=(int(y.min())+int(y.max())+1)//2
   metric=dict(changed=int((dh>0).sum()),changed_ge16=int((dh>=16).sum()),v06_height=int(np.ptp(y)+1));metrics[view][role+suff]=metric
   if role!='guard':assert metric['changed']==0
   for img,k in [(a,'v06'),(b,'v07')]:
    if not suff:tiles[view,k,role]=Image.fromarray(img[cy-28:cy+28,cx-28:cx+28])
cases=[(v,k) for v in order for k in ['v06','v07']];keypath=job/'KEY.json';seed=int(json.loads(keypath.read_bytes())['seed']) if keypath.exists() else secrets.randbits(64);rng=random.Random(seed);rng.shuffle(cases)
# A Latin-square distribution prevents either revision from appearing twice in the same cell for any role.
perm=names[:];rng.shuffle(perm);rot=list(range(4));rng.shuffle(rot);cl=list(range(4));rng.shuffle(cl);bd=Image.new('RGB',(450,322),'#efede7');d=ImageDraw.Draw(bd);font=ImageFont.truetype('C:/Windows/Fonts/msyh.ttc',15);key={}
for j in range(4):d.text((69+j*102,2),str(j+1),fill='#283f38',font=font)
for i,(v,k) in enumerate(cases):
 row='ABCD'[i];chosen=[perm[(cl[j]+rot[i])%4] for j in range(4)];key[row]=dict(camera=v,version=k,roles=chosen);y=29+i*69;d.text((12,y+17),row,fill='#283f38',font=font)
 for j,role in enumerate(chosen):bd.paste(tiles[v,k,role],(51+102*j,y))
bd.save(job/'BLIND_NATIVE.png');keypath.write_text(json.dumps(dict(seed=str(seed),rows=key,sha256=sha(job/'BLIND_NATIVE.png')),indent=2),encoding='utf8')
(job/'FAR_EVIDENCE.json').write_text(json.dumps(dict(t=t[0],inputs=sha(job/'STAGE_INPUTS.json'),frames={p.name:sha(p) for p in frames.glob('*.png')},measurements=metrics),indent=2),encoding='utf8');print(metrics)
