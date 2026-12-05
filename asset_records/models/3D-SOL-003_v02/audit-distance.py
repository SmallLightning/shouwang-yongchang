import numpy as np,hashlib,json,sys,secrets,random,re
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont
repo,work=map(Path,sys.argv[1:3]);f=work/'distance';d=repo/'tasks/TEAM-ASSET-001/B/dora-preview-v01/readability-v01/equipped-v01'
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def img(p):return np.asarray(Image.open(p).convert('RGB')).astype('i2')
m=json.loads((d/'EQUIPPED_READABILITY.json').read_bytes());log=(f/'DORA_STDOUT.txt').read_text('utf-8-sig');t=dict(re.findall(r'\[SLEEVE\] IDLE (\w+) ([\d.]+)',log));assert len(t)==3 and len(set(t.values()))==1
data={'frozen_times':t,'role_pixels':{},'source_pngs':{},'frame_differences':{},'tile_crops':{}}
F=ImageFont.truetype('C:/Windows/Fonts/msyh.ttc',15); board=Image.new('RGB',(456,318),'#eeeae3');pen=ImageDraw.Draw(board)
roles=['3D-SOL-001','3D-SOL-002','3D-SOL-003','3D-ENM-001']; cases=[];tiles={};samplekeys=['EMPTY','ARCHIVE','BASE','NEW','BASE_BARE','NEW_BARE','EMPTY_AGAIN','BASE_AGAIN']
for view in ['FAR15','FAR15_REAR']:
    raw={k:img(f/'frames'/f'{view}_{k}.png') for k in samplekeys}
    assert np.array_equal(raw['EMPTY'],raw['EMPTY_AGAIN']) and np.array_equal(raw['BASE'],raw['BASE_AGAIN'])
    data['source_pngs'].update({f'{view}_{k}':sha(f/'frames'/f'{view}_{k}.png') for k in raw})
    def diff(l,r):return np.abs(l-r).max(2)
    base=raw['EMPTY'];mk=diff(raw['BASE_BARE'],base)>=16;xs=np.flatnonzero(mk.any(axis=0));sp=np.split(xs,np.flatnonzero(np.diff(xs)>5)+1);assert len(sp)==4
    div=[0,*[(int(l[-1])+int(r[0]))//2 for l,r in zip(sp,sp[1:])],base.shape[1]];sec=dict(zip(m['measurements'][view]['order'],zip(div[:-1],div[1:])))
    xs0,xs1=sec[roles[2]];metrics={}
    for key,l,r in [('new_from_base','NEW','BASE'),('base_from_archive','BASE','ARCHIVE'),('new_from_base_bare','NEW_BARE','BASE_BARE')]:
        dist=diff(raw[l],raw[r]);assert not dist[:,:xs0].any() and not dist[:,xs1:].any()
        metrics[key]={'pixels_any':int((dist>0).sum()),'pixels_ge16':int((dist>=16).sum()),'max_channel_delta':int(dist.max())}
    old=img(d/'frames'/f'{view}_GEAR.png');metrics['archive_from_historical_gear_pixels_any']=int((diff(raw['ARCHIVE'],old)>0).sum())
    data['frame_differences'][view]=metrics
    for mode in ['BASE','NEW']:
        cases.append((view,mode))
        for role in roles:
            l,r=sec[role]; mask=diff(raw[mode],base)>=16; yy,xx=np.where(mask[:,l:r]);xx=xx+l
            # Put variants on the old actor centroid, retaining the exact same crop.
            by,bx=np.where((diff(raw['BASE'],base)>=16)[:,l:r]);bx+=l
            cx=(int(bx.min())+int(bx.max())+1)//2;cy=(int(by.min())+int(by.max())+1)//2
            wide=role=='3D-SOL-002';half=28;crop=raw[mode][cy-half:cy+half,cx-half:cx+half,:]
            assert np.sum(mask[cy-half:cy+half,cx-half:cx+half])==len(xx)
            tiles[(view,mode,role)]=Image.fromarray(crop.astype('u1'))
            k=f'{view}_{mode}_{role}';data['role_pixels'][k]={'w_h':[int(xx.max()-xx.min()+1),int(yy.max()-yy.min()+1)],'count':len(xx)};data['tile_crops'][k]=[cx-half,cy-half,cx+half,cy+half]
key_file=f/"BLIND_KEY_PRIVATE.json";seed=int(json.loads(key_file.read_bytes())["seed"]) if key_file.exists() else secrets.randbits(64);rng=random.Random(seed);rng.shuffle(cases);key={}
for i,(view,mode) in enumerate(cases):
  order=roles[:];rng.shuffle(order);row='ABCD'[i];key[row]={'condition':mode,'view':view,'order':order};pen.text((10,48+i*68),row,font=F,fill='#333333')
  for j,role in enumerate(order):
    xy=(51+101*j,25+i*68);tile=tiles[(view,mode,role)];board.paste(tile,xy);assert np.array_equal(np.asarray(tile),np.asarray(board.crop((*xy,xy[0]+56,xy[1]+56))))
for j in range(4):pen.text((70+j*101,4),str(j+1),font=F,fill='#333333')
board.save(f/'BLIND_NATIVE_PIXELS.png');(f/'BLIND_KEY_PRIVATE.json').write_text(json.dumps({'seed':str(seed),'key':key,'board_sha256':sha(f/'BLIND_NATIVE_PIXELS.png')},indent=2)+'\n',encoding='utf8')
(f/'DISTANCE_RESULTS.json').write_text(json.dumps(data,indent=2)+'\n',encoding='utf8')
print(json.dumps(data['frame_differences'],indent=2));print('BLIND_NATIVE_PIXELS.png',sha(f/'BLIND_NATIVE_PIXELS.png'))

