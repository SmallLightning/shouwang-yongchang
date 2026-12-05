"""Build the shoe module and repack a matched R1 lower-body assembly in a D-drive fixture."""
import json,sys,hashlib,subprocess,shutil,copy,uuid
from pathlib import Path
repo,clothes,out=map(lambda p:Path(p).resolve(),sys.argv[1:])
assert out.drive.upper()=='D:' and not (out/'assembly').exists()
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
load=lambda p:json.loads(p.read_bytes())
def save(p,d):p.write_text(json.dumps(d,ensure_ascii=False,indent=1)+'\n',encoding='utf8')
def tree(a,b):shutil.copytree(a,b,dirs_exist_ok=True)
std=repo/'asset_records/standards/ASSET-BASE-001-R1';base=repo/'asset_records/models/3D-SOL-003_v01';v2=repo/'asset_records/models/3D-SOL-003_v02'
lib=out/'fixture';lib.mkdir(parents=True);tree(std/'tools',lib/'tools');tree(std/'templates',lib/'templates');tree(std/'modules/body',lib/'modules/body');tree(base/'modules',lib/'modules');tree(v2/'modules',lib/'modules');tree(clothes/'modules',lib/'modules')
sys.path.insert(0,str(lib/'tools'));import library as R
mod=lib/'modules/sol003_shoes/2';old=lib/'modules/sol003_shoes/1';tree(old,mod)
spec=load(mod/'module.json');spec['version']='2';save(mod/'module.json',spec)
d=load(mod/'model.bbmodel');orig=copy.deepcopy(d);origels={e['name']:e for e in orig['elements']};els={e['name']:e for e in d['elements']};_,ns,_,own=R.index(d)
# Positive-x half, x measured from the body's midline. Keep the ankle, original toe length,
# floor and mild asymmetric foot turn. Build a faceted toe that is wider than the heel.
rows=[
 ('thick rough sole','thick rough sole', .30,4.85,0,.47,-2.56,-.97),
 ('toe sole step','thick rough sole', .40,4.60,0,.47,-2.96,-2.56),
 ('instep sole step','thick rough sole', .37,4.45,0,.47,-.97,.43),
 ('heel sole step','thick rough sole', .59,3.94,0,.47,.43,1.42),
 ('boot vamp','boot vamp', .55,3.77,.43,2.39,-1.49,1.10),
 ('toe expansion','toe expansion', .40,4.63,.45,1.30,-2.57,-1.04),
 ('toe end','toe expansion', .51,4.40,.45,1.10,-2.87,-2.57),
 ('toe crown','boot vamp', .53,4.43,1.28,1.52,-2.30,-.92),
 ('instep side welt','toe expansion',3.65,4.15,.45,1.10,-1.04,.22),
 ('toe band','toe band', .58,4.04,1.48,1.66,-1.55,-1.24),
 ('stepped block heel','stepped block heel', .67,3.72,.41,1.43,1.02,1.35)
]
plan=[]
for side,sgn in [('L',-1),('R',1)]:
 for nm,t,xi,xo,y0,y1,z0,z1 in rows:
  if nm=='toe band' and side=='R': y0-=.03;y1-=.03
  name=nm+' '+side;tpl=origels[t+' '+side]
  if name in els:e=els[name]
  else:
   e=copy.deepcopy(tpl);e['name']=name;e['uuid']=str(uuid.uuid5(uuid.NAMESPACE_URL,'yongchang/sol003/shoes/2/'+name));d['elements'].append(e);ns[own[tpl['uuid']]]['children'].append(e['uuid'])
  lo,hi=sorted((sgn*xi,sgn*xo));e['from']=[lo,y0,z0];e['to']=[hi,y1,z1]
  # The entire left shoe uses the original shared 9-degree turn around the FootL pivot.
  e['origin']=([-2,1.2,-.2] if side=='L' else [round((lo+hi)*.5,8),round((y0+y1)*.5,8),round((z0+z1)*.5,8)])
  e['rotation']=[0,9,0] if side=='L' else [0,0,0]
  plan.append({k:e[k] for k in ['name','from','to','origin','rotation']})
save(mod/'model.bbmodel',d);subprocess.run([sys.executable,str(lib/'tools/lint.py'),str(mod)],check=True,cwd=lib)
b=load(clothes/'assembly/model.bbmodel');keys=load(clothes/'assembly/packing.json')['inputs']
assert keys.count('sol003_shoes')==1
subprocess.run([sys.executable,str(lib/'tools/build.py'),'--name',b['name'],'--modules',*[('sol003_shoes@2' if x=='sol003_shoes' else x) for x in keys]],check=True,cwd=lib)
generated=lib/'assembled'/b['name'];doc=load(generated/'model.bbmodel')
doc['animations'].append(load(repo/'tasks/TEAM-ASSET-001/B/r1-repro-v01/3D-SOL-003_stance.json'));R.write(generated/'model.bbmodel',doc)
with (generated/'model.bbmodel').open('a',encoding='utf8') as f:f.write('\n')
left={e['uuid']:e for e in b['elements']};right={e['uuid']:e for e in doc['elements']};assert left.keys()<=right.keys()
changed={e['name'] for k,e in right.items() if left.get(k)!=e};assert changed=={q['name'] for q in plan}
assert doc['animations']==b['animations'] and doc['groups']==b['groups'] and sha(generated/'atlas.png')==sha(clothes/'assembly/atlas.png')
tree(generated,out/'assembly');tree(mod,out/'modules/sol003_shoes/2')
save(out/'SHOE_PLAN.json',dict(reference='3D-SOL-003_v01/REFERENCE_MAIN_DRAFT_v01.png',source_module_sha256=sha(old/'model.bbmodel'),fit='Existing fitted R1 skeleton. Heel retained narrower than front. Positions in existing Blockbench units. The new outer envelope is an art candidate, not a game collision size.',cubes=plan,changed_existing=len(origels),added=len(plan)-len(origels),old_assembly_sha256=sha(clothes/'assembly/model.bbmodel'),result_sha256=sha(out/'assembly/model.bbmodel'),unchanged_rig_and_animations=True))
print('Shoe module and fitted assembly',sha(out/'assembly/model.bbmodel'))
