"""Fit the local lower coat and trouser volume against the front, side and back clothing board."""
import copy,hashlib,json,shutil,subprocess,sys,uuid
from pathlib import Path
from PIL import Image
repo,out=map(lambda s:Path(s).resolve(),sys.argv[1:3]);assert out.drive.upper()=='D:'
load=lambda p:json.loads(p.read_bytes())
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
def save(p,d):p.write_text(json.dumps(d,indent=1,ensure_ascii=False)+'\n',encoding='utf-8')
def cp(a,b):shutil.copytree(a,b,dirs_exist_ok=True)
b=repo/'asset_records/models/3D-SOL-003_v02';a=repo/'asset_records/models/3D-SOL-003_v01'
std=repo/'asset_records/standards/ASSET-BASE-001-R1'
lib=out/'fixture';lib.mkdir(exist_ok=True)
for name in ['tools','templates']:cp(std/name,lib/name)
cp(std/'modules/body',lib/'modules/body');cp(a/'modules',lib/'modules');cp(b/'modules',lib/'modules')
sys.path.insert(0,str(lib/'tools'));import library as R
base=load(b/'assembly/model.bbmodel');packet=load(b/'assembly/packing.json')
st=repo/'tasks/TEAM-ASSET-001/B/r1-repro-v01/3D-SOL-003_stance.json'
def command(*args):subprocess.run([sys.executable,*map(str,args)],check=True,cwd=lib)
def assemble(keys):
 command(lib/'tools/build.py','--name',base['name'],'--modules',*keys)
 d=lib/'assembled'/base['name'];m=load(d/'model.bbmodel');m['animations'].append(load(st));R.write(d/'model.bbmodel',m)
 with open(d/'model.bbmodel','a',encoding='utf8') as f:f.write('\n')
 return d
prior=assemble(packet['inputs'])
for n in ('model.bbmodel','atlas.png','packing.json'):assert sha(prior/n)==sha(b/'assembly'/n)
pm=lib/'modules/sol003_outfit/2';mod=lib/'modules/sol003_outfit/3';cp(pm,mod)
registry=load(mod/'module.json');registry['version']='3';save(mod/'module.json',registry)
m=load(mod/'model.bbmodel');old=copy.deepcopy(m);orig={e['name']:e for e in old['elements']};named={e['name']:e for e in m['elements']};_,ns,_,own=R.index(m);plan=[]
# Each mirrored half uses prescribed R1 bone pivots. Front is -Z.
# ix, ox, bottom, top, front, back, z tilt around geometric centre. Bounds in BB.
rows=[
 ('front short coat panel','front short coat panel','front short coat panel',(.085,3.57,12.22,14.96,-2.19,-1.57,0)),
 ('front coat lower course','front short coat panel','front short coat panel',(.055,2.19,11.63,12.76,-3.035,-1.64,0)),
 ('front coat outer fold','front short coat panel','front short coat panel',(3.42,4.44,11.63,12.13,-2.55,-1.26,0)),
 ('front lower piping','front short coat panel','front lower piping',(.052,2.21,10.72,11.72,-3.26,-1.89,0)),
 ('front linen corner','front short coat panel','front lower piping',(3.56,4.48,10.75,11.71,-2.61,-1.64,0)),
 ('rear short coat panel','rear short coat panel','rear short coat panel',(.075,3.57,12.17,15.01,1.46,2.19,0)),
 ('rear coat lower course','rear short coat panel','front short coat panel',(.11,3.34,11.69,12.64,1.49,2.26,0)),
 ('rear coat outer fold','rear short coat panel','rear short coat panel',(3.13,3.96,11.69,12.16,1.16,2.12,5)),
 ('rear linen margin','rear short coat panel','front lower piping',(.084,3.87,10.91,11.76,1.52,2.22,0)),
 ('rear linen corner','rear short coat panel','front lower piping',(3.32,3.99,10.96,11.79,1.11,2.02,7)),
 ('coat lateral gore','front short coat panel','rear short coat panel',(3.39,4.55,11.63,12.025,-1.88,1.49,5)),
 ('coat linen side','front short coat panel','front lower piping',(3.68,4.59,10.73,11.72,-1.97,1.55,4)),
 ('dark wide thigh','dark wide thigh','dark wide thigh',(.34,3.58,7.48,13.88,-1.79,1.76,0)),
 ('trouser side crease','dark wide thigh','dark wide thigh',(3.06,4.49,7.72,10.82,-1.70,1.64,9)),
 ('trouser front fold','dark wide thigh','dark wide thigh',(.44,3.98,7.76,10.84,-1.98,-1.62,3)),
 ('trouser seat fold','dark wide thigh','dark wide thigh',(.67,3.91,7.71,10.87,1.66,1.99,2)),
 ('trouser outer gather','dark wide thigh','trouser side crease',(.38,4.82,7.05,8.58,-1.83,1.79,2)),
 ('trouser gather facing','dark wide thigh','dark wide thigh',(.57,4.57,7.12,8.65,-2.115,-1.81,2)),
 ('trouser gather rear','dark wide thigh','dark wide thigh',(.61,4.55,7.12,8.66,1.74,2.055,2)),
 ('worn hem cuff','dark wide thigh','worn hem cuff',(.62,4.22,6.57,7.30,-1.70,1.67,1)),
 ('knee wrap ridge','tapered shin','trouser side crease',(.68,3.53,5.80,6.63,-1.54,1.43,0)),
 ('shin front rolled cloth','tapered shin','dark wide thigh',(.91,3.20,3.41,5.76,-1.47,1.38,0)),
]
rows.extend([
 ('front coat middle drape','front short coat panel','front short coat panel',(2.02,3.74,11.64,12.26,-2.90,-1.60,0)),
 ('linen middle drape','front short coat panel','front lower piping',(2.05,3.84,10.74,11.74,-3.09,-1.85,0)),
 ('lap skirt front seam','front short coat panel','front short coat panel',(.072,2.37,12.19,13.18,-2.72,-1.68,0)),
 ('lap skirt outer seam','front short coat panel','front short coat panel',(2.08,2.96,12.13,13.13,-2.57,-1.53,0)),
 ('trouser inner pleat','dark wide thigh','dark wide thigh',(.12,1.04,8.21,12.60,-1.71,1.53,-3)),
 ('trouser inner upper gore','dark wide thigh','trouser side crease',(.09,.85,10.15,13.54,-1.58,1.48,2)),
 ('trouser outer front roll','dark wide thigh','dark wide thigh',(3.62,4.47,7.81,10.69,-1.93,-1.52,7)),
 ('trouser inseam facing','dark wide thigh','dark wide thigh',(.23,.91,8.18,10.81,-1.91,-1.54,-2)),
 ('trouser crotch rise','dark hip lining','dark wide thigh',(.015,.94,11.05,13.77,-1.46,1.43,0)),
 ('trouser crotch tip','dark hip lining','dark wide thigh',(.008,.48,10.73,11.50,-1.38,1.33,0)),
 ('coat inner side gusset','front short coat panel','rear short coat panel',(2.79,3.13,12.09,14.84,-1.24,1.34,0)),
 ('coat outer hem return','front short coat panel','front short coat panel',(3.02,3.50,11.76,12.44,-1.95,-1.44,12)),
 ('coat rear hem return','rear short coat panel','rear short coat panel',(3.20,3.65,11.87,12.61,1.41,2.0,12))
])
for side,s in [('R',1),('L',-1)]:
 for name,group,material,bounds in rows:
  central=name.startswith('trouser crotch')
  if central and side=='L':continue
  key=name if central else name+' '+side; origin=orig.get(group+' '+side,orig.get(group));mat=orig.get(material+' '+side,orig.get(material));assert mat
  if name in ('front short coat panel','rear short coat panel'):continue
  if key in named:e=named[key]
  else:
   e=copy.deepcopy(origin);e['uuid']=str(uuid.uuid5(uuid.NAMESPACE_URL,'yongchang/sol003/cloth-v03/'+key));e['name']=key
   m['elements'].append(e);ns[own[origin['uuid']]]['children'].append(e['uuid'])
  ix,ox,y0,y1,z0,z1,angle=bounds;low,hi=(-ox,ox) if central else sorted((s*ix,s*ox))
  e['from']=[low,y0,z0];e['to']=[hi,y1,z1];e['origin']=[round((low+hi)*.5,5),round((y0+y1)*.5,5),round((z0+z1)*.5,5)];e['rotation']=[0,0,angle*s];
  if name in ('front coat lower course','front lower piping','lap skirt front seam'):e['rotation'][0]=15
  if name in ('front coat middle drape','linen middle drape','lap skirt outer seam'):e['rotation']=[13,-12*s,0]
  if name in ('front coat outer fold','front linen corner'):e['rotation']=[9,-23*s,0]
  if name in ('trouser outer front roll','trouser inseam facing'):e['rotation'][1]=(-15 if name=='trouser outer front roll' else 9)*s
  e['faces']=copy.deepcopy(mat['faces'])
  plan.append({k:e[k] for k in ('name','from','to','origin','rotation')})
# Seat the original sash ends on the refitted drape without changing their lengths or attachment pivots.
for nm,tilt in [('sash long tag',17),('sash short tag',12)]:
 e=named[nm];e['rotation'][0]=tilt
 plan.append({k:e[k] for k in ('name','from','to','origin','rotation')})
save(mod/'model.bbmodel',m);command(lib/'tools/lint.py',mod)
post=assemble([n.replace('sol003_outfit@2','sol003_outfit@3') for n in packet['inputs']]);result=load(post/'model.bbmodel')
A={e['uuid']:e for e in base['elements']};B={e['uuid']:e for e in result['elements']};Akeys=set(A);Bkeys=set(B)
assert Akeys<=Bkeys
changed=sorted(e['name'] for u,e in A.items() if e!=B[u]);added=sorted(B[u]['name'] for u in Bkeys-Akeys)
assert set(changed+added)=={p['name'] for p in plan}
assert all(result[k]==base[k] for k in ['groups','textures','animations']);assert sha(post/'atlas.png')==sha(b/'assembly/atlas.png')
cp(mod,out/'modules/sol003_outfit/3');cp(post,out/'assembly')
save(out/'CLOTH_PLAN.json',{'target_size':'retained R1 body and baseline v02 bone coordinates; no changes to shoe centres or dimensions','project_sources':['3D-SOL-003_v01/REFERENCE_MAIN_DRAFT_v01.png','3D-SOL-003_v01/REFERENCE_DETAIL_CLOTH_CAPE_DRAFT_v01.png'],'intent':'Flared short coat, visible light linen, fullness above tied knee; static geometry factor only','cubes':plan})
save(out/'R1_PROOF.json',{'module_sha256':sha(mod/'model.bbmodel'),'source_sha256':sha(post/'model.bbmodel'),'base_source_sha256':sha(b/'assembly/model.bbmodel'),'v02_rebuilt_byte_identical':['model.bbmodel','atlas.png','packing.json'],'unchanged_elements':len(A)-len(changed),'total_old':len(A),'total_new':len(B),'changed':changed,'added':added,'groups_unchanged':len(base['groups']),'animations_unchanged':[a['name'] for a in base['animations']],'atlas_unchanged':sha(post/'atlas.png'),'team_lint':'passed'})
print(len(A),len(B),len(changed),len(added),sha(post/'model.bbmodel'))

