"""Fit the layered short jacket and cloth sleeve wraps to the soldier's reference board."""
import copy,json,sys,uuid,shutil,subprocess
from pathlib import Path
repo,out=map(Path,sys.argv[1:3]);mode=sys.argv[3] if len(sys.argv)>3 else 'both';assert mode in ('torso','wraps','both')
assert out.resolve().drive.upper()=='D:' and not (out/'fixture').exists()
r=repo/'asset_records'; std=r/'standards/ASSET-BASE-001-R1'; base=r/'models/3D-SOL-003_v07'; lib=out/'fixture';lib.mkdir(parents=True)
def cp(a,b):shutil.copytree(a,b,dirs_exist_ok=True)
for n in ('tools','templates','modules/body'):cp(std/n,lib/n)
for v in ['01','03','04','05','06','07']:cp(r/f'models/3D-SOL-003_v{v}'/'modules',lib/'modules')
mod=lib/'modules/sol003_outfit/7';cp(lib/'modules/sol003_outfit/6',mod);sys.path.insert(0,str(lib/'tools'));import library as R
meta=R.read(mod/'module.json');meta['version']='7';R.write(mod/'module.json',meta)
d=R.read(mod/'model.bbmodel');src={x['name']:copy.deepcopy(x) for x in d['elements']};now={x['name']:x for x in d['elements']};_,gg,_,owner=R.index(d);updates={}
def part(name,lo,hi,parent,material=None,rot=(0,0,0),pivot=None):
 if name in now: e=now[name]
 else:
  e=copy.deepcopy(src[parent]);e['name']=name;e['uuid']=str(uuid.uuid5(uuid.NAMESPACE_URL,'yongchang/sol003/outfit/7/'+name))
  gg[owner[src[parent]['uuid']]]['children'].append(e['uuid']);d['elements'].append(e);now[name]=e
 e['from']=list(lo);e['to']=list(hi);e['rotation']=list(rot)
 e['origin']=list(pivot or tuple(round((a+b)*.5,7) for a,b in zip(lo,hi)))
 if material:e['faces']=copy.deepcopy(src[material]['faces'])
 updates[name]=e
def symmetric(name,lo,hi,base,mat=None,rot=(0,0,0)):
 for lab,sign in (('L',-1),('R',1)):
  xl,xh=sorted((lo[0]*sign,hi[0]*sign));part(name+' '+lab,(xl,*lo[1:]),(xh,*hi[1:]),base,mat,(rot[0],rot[1]*sign,rot[2]*sign))
if mode in ('torso','both'):
 # Preserve the central volume. Smaller external facets follow the front edge of the lapel and the shoulder.
 part('front low cladding',(-2.94,16.19,-2.014),(2.93,17.42,-1.75),'front low cladding')
 symmetric('lower chest cuff',(.10,17.27,-1.99),(2.54,18.48,-1.62),'waist coat base','waist coat base',(0,0,0))
 symmetric('chest upper folded cloth',(1.87,21.88,-2.077),(2.95,23.02,-1.70),'main chest wrap','upper shoulder drape',(0,0,-9))
 # Keep the pivot of the original trial, and cut only the lateral edge at the sampled sleeve sweep.
 for side,sign in (('L',-1),('R',1)):
  for i,(bottom,top,edge) in enumerate([(18.67,19.704,2.275),(19.70,20.80,2.275),(20.795,21.90,2.65)]):
   left,right=sorted((1.72*sign,edge*sign))
   part('chest side panel course '+str(i+1)+' '+side,(left,bottom,-2.068),(right,top,-1.73),'main chest wrap','waist coat base',(0,0,-4*sign),(2.295*sign,20.285,-1.899))
 symmetric('outer edge of crossover coat',(.22,18.55,-2.095),(1.60,22.45,-1.86),'main chest wrap','main chest wrap',(0,0,-13))
 symmetric('short jacket seam at waist',(.34,17.37,-1.956),(1.86,17.64,-1.72),'waist coat base','rear shoulder break',(0,0,1))
 # Two shallow tiers on the back, then a slightly darker hem over the waist cloth.
 part('rear shoulder break',(-2.78,22.25,1.87),(2.78,23.15,2.10),'rear shoulder break','upper shoulder drape',(0,0,0))
 symmetric('rear shoulder curved panel',(.26,21.59,1.90),(3.13,22.79,2.145),'main chest wrap','upper shoulder drape',(0,0,-5))
 symmetric('rear seam wide fold',(.22,19.58,1.85),(2.97,21.47,2.09),'main chest wrap','main chest wrap',(0,0,4))
 symmetric('rear tapered jacket hem',(.25,18.50,1.76),(2.83,19.60,2.113),'main chest wrap','rear shoulder break',(0,0,4))
 part('rear cloth rise',(-2.91,16.45,1.67),(2.94,18.45,2.02),'rear cloth rise','main chest wrap',(0,0,0))
 symmetric('back waist wrinkle',(.20,16.67,1.88),(2.56,17.13,2.06),'waist coat base','rear shoulder break',(0,0,-4))
if mode in ('wraps','both'):
 # Split thin outer strips out of the original ring. Each new piece stays within the original oriented box.
 for side,sign in (('R',1),('L',-1)):
  for ring in ('linen wrap upper','linen wrap two'):
   nm=ring+' '+side;old=src[nm];lo=old['from'];hi=old['to'];w=hi[0]-lo[0]
   axis=old['rotation'];pivot=old['origin'];dark='linen wrap two '+side;light='linen wrap upper '+side
   part(nm,(lo[0],lo[1],lo[2]+.088),(hi[0],hi[1],hi[2]-.068),nm,None,axis,pivot)
   for face,j0,j1 in [('front',lo[2],lo[2]+.151),('rear',hi[2]-.122,hi[2])]:
    for i in range(5):
     left=lo[0]+w*(i/5);right=lo[0]+w*((i+1)/5)
     margin=.02 if i in (0,4) else .034
     dy=.04 if i in (0,4) else .0
     recess=.022 if i in (0,4,2) else 0
     z0=j0+(recess if face=='front' else 0);z1=j1-(recess if face=='rear' else 0)
     part(nm+' :: '+face+' twist '+str(i+1),(left+margin,lo[1]+dy,z0),(right-margin,hi[1]-.040 if i%2==0 else hi[1]-.013,z1),nm,dark if (i+sign)%3==0 else light,axis,pivot)
R.write(mod/'model.bbmodel',d)
def call(*args):subprocess.run([sys.executable,*map(str,args)],cwd=lib,check=True)
call(lib/'tools/lint.py',mod)
before=R.read(base/'assembly/model.bbmodel');keys=R.read(base/'assembly/packing.json')['inputs'];keys=['sol003_outfit@7' if k=='sol003_outfit@6' else k for k in keys]
call(lib/'tools/build.py','--name',before['name'],'--modules',*keys)
p=lib/'assembled'/before['name'];after=R.read(p/'model.bbmodel')
assert before['groups']==after['groups'] and before['animations'][:len(after['animations'])]==after['animations']
after['animations']=before['animations'];R.write(p/'model.bbmodel',after)
assert R.sha(base/'assembly/atlas.png')==R.sha(p/'atlas.png')
cp(p,out/'assembly');cp(mod,out/'modules/sol003_outfit/7')
R.write(out/'COAT_PLAN.json',dict(mode=mode,reference='3D-SOL-003_v01/REFERENCE_DETAIL_CLOTH_CAPE_DRAFT_v01.png',target_size=dict(body_height_BB=33.585),parts=[{k:x[k] for k in ['name','from','to','origin','rotation']} for x in updates.values()]))
