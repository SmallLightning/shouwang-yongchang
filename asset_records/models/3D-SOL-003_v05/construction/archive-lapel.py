from pathlib import Path
import sys,json,hashlib,re,shutil
from PIL import Image,ImageDraw,ImageFont
repo,work=map(Path,sys.argv[1:]);models=repo/'asset_records/models';v4=models/'3D-SOL-003_v04';dst=models/'3D-SOL-003_v05';take=work/'dora-snug';fit=work/'lapel-snug'
assert dst.resolve().drive.upper()=='D:' and not dst.exists()
dst.mkdir()
def cp(src,rel):
 p=dst/rel;p.parent.mkdir(parents=True,exist_ok=True);shutil.copyfile(src,p)
def folder(src,rel):
 for p in src.rglob('*'):
  if p.is_file():cp(p,Path(rel)/p.relative_to(src))
folder(fit/'assembly','assembly');folder(fit/'modules','modules');folder(take/'frames','camera/frames')
for n in ['character.glb','EXPORT.json']:cp(fit/'native'/n,'native/'+n)
for n in ['DORA_STDOUT.txt','ACTION_INPUTS.json','action-template.lua','prepare-action.py','run-action.ps1']:cp(take/n,'camera/'+n)
cp(fit/'PLAN.json','construction/PLAN.json');cp(work/'build-snug.py','construction/build-lapel.py');cp(work/'SNUG_STRUCTURE.json','checks/STRUCTURE.json');cp(work/'SNUG_UPPER.json','checks/UPPER.json')
s1=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
log=(take/'DORA_STDOUT.txt').read_text(encoding='utf-8-sig')
items={key:{'clip':clip,'t':float(t),'sha256':s1(take/'frames'/(key+'.png'))} for key,clip,t in re.findall(r'\[ACTION\] FRAME (\w+) (\w+) ([\d.]+) 1080x720',log)}
assert len(items)==24
for n,a in items.items():
 if n.endswith('_NEW'):assert a['t']==items[n[:-4]+'_BASE']['t']
ref=models/'3D-SOL-003_v01/REFERENCE_MAIN_DRAFT_v01.png'
(dst/'camera/EVIDENCE.json').write_text(json.dumps(dict(reference=s1(ref),frames=items),indent=2),encoding='utf8')
a,b=[json.loads(p.read_bytes()) for p in (v4/'checks/standard/nine_EXTRA.json',work/'SNUG_UPPER.json')]
assert s1(dst/'assembly/character.glb')==b['packed_sha256']
res={}
def pos(x):
 return {v for l,r in x['volume_overlap'] for v in range(l,r+1)} if x else set()
for clip,t in b['actions'].items():
 old=a['actions'][clip]
 new_lapel_hits={n:sorted(pos(z)-pos(old.get(n))) for n,z in t.items() if any(s in n for s in ('collar','lapel')) and pos(z)-pos(old.get(n))}
 other_diff=[n for n in t.keys()|old.keys() if not any(s in n for s in ('collar','lapel')) and t.get(n)!=old.get(n)]
 res[clip]=dict(new_lapel_contact_samples=new_lapel_hits,unrelated_pairs_differ=other_diff)
assert all(not (r['new_lapel_contact_samples'] or r['unrelated_pairs_differ']) for r in res.values()),res
(dst/'checks/UPPER_COMPARISON.json').write_text(json.dumps(dict(v04=a['packed_sha256'],v05=b['packed_sha256'],samples=b['sample_count'],results=res),indent=2),encoding='utf8')
report=Image.new('RGB',(1090,704),'#f2eee6');draw=ImageDraw.Draw(report);font='C:/Windows/Fonts/msyh.ttc'
def text(x,y,s,z):draw.text((x,y),s,font=ImageFont.truetype(font,z),fill='#273d34')
def add(im,crop,x,y):
 im=im.convert('RGB').crop(crop);im.thumbnail((339,250),Image.Resampling.LANCZOS);report.paste(im,(x+(339-im.width)//2,y))
text(15,12,'刀盾兵斜襟  |  项目设计与同机位实拍',28)
text(15,62,'设计原图在左，中央为 v04，右侧是重新搭接斜襟的模型。',17)
ref=Image.open(ref)
for i,view in enumerate(['FRONT','THREEQ']):
 y=114+288*i; text(15,y-23,'正面' if i==0 else '斜侧',17)
 add(ref,((124,137,374,283) if i==0 else (1408,135,1624,282)),10,y)
 for j,k in enumerate(['BASE','NEW']):
  p=take/'frames'/f'STAND_{view}_{k}.png';add(Image.open(p),((371,285,706,505) if i==0 else (376,277,694,496)),371+355*j,y)
text(15,668,'目视结论　斜襟方向和长度更接近设计，末端仍较直，褐衣与绑带细节待改。',17)
report.save(dst/'LAPEL_COMPARISON.png')
print(dst)
