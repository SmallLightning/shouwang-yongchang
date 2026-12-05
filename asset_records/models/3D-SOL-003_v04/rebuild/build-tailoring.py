"""Regenerate a fitted R1 outfit on the unchanged v03 rig, preserving the source actions.
Use: PY build-tailoring.py REPO input-outfit-directory plan.json output-directory"""
import sys,shutil,json,hashlib,subprocess,uuid,copy
from pathlib import Path
from PIL import Image
repo,inc,plan,out=map(Path,sys.argv[1:]);assert out.resolve().drive.upper()=='D:' and not (out/'fixture').exists()
std=repo/'asset_records/standards/ASSET-BASE-001-R1';models=repo/'asset_records/models';v3=models/'3D-SOL-003_v03';lib=out/'fixture';lib.mkdir(parents=True)
tree=lambda a,b:shutil.copytree(a,b,dirs_exist_ok=True)
for tag in ['tools','templates']:tree(std/tag,lib/tag)
tree(std/'modules/body',lib/'modules/body');tree(models/'3D-SOL-003_v01/modules',lib/'modules');tree(v3/'modules',lib/'modules')
mod=lib/'modules/sol003_outfit/5';tree(inc,mod)
sys.path.insert(0,str(lib/'tools'));import library as R
j=R.read(mod/'module.json');j['version']='5';R.write(mod/'module.json',j);d=R.read(mod/'model.bbmodel');p=R.read(plan);src=R.read(v3/'modules/sol003_outfit/3/model.bbmodel')
old={e['name']:e for e in src['elements']};els={e['name']:e for e in d['elements']};g,ns,pa,own=R.index(d);im=Image.open(mod/'albedo.png')
for nm,entry in p.items():
 ref=els[nm];assert ref==old[nm] and entry['source_uuid']==ref['uuid'];src_cube=copy.deepcopy(ref)
 # Every face of these solids currently samples a uniform swatch. Sharing its original integer UV
 # on the new surfaces preserves that face's authored colour exactly, with no stretched detail.
 for fc in ref['faces'].values():
  x,y,X,Y=fc['uv'];assert len(im.crop((min(x,X),min(y,Y),max(x,X),max(y,Y))).getcolors(4096))==1
 for k,part in enumerate(entry['parts']):
  e=ref if k==0 else copy.deepcopy(src_cube)
  if k:
   e['name']=nm+' fitted segment '+str(k+1);e['uuid']=str(uuid.uuid5(uuid.NAMESPACE_URL,'sol003/outfit/5/'+e['name']));d['elements'].append(e);ns[own[ref['uuid']]]['children'].append(e['uuid'])
  e['from']=part['lo'];e['to']=part['hi']
R.write(mod/'model.bbmodel',d)
def run(*cmd):subprocess.run([sys.executable,*map(str,cmd)],check=True,cwd=lib)
run(lib/'tools/lint.py',mod)
orig=R.read(v3/'assembly/model.bbmodel');inputs=R.read(v3/'assembly/packing.json')['inputs'];inputs=[('sol003_outfit@5' if x.split('@')[0]=='sol003_outfit' else x) for x in inputs]
run(lib/'tools/build.py','--name',orig['name'],'--modules',*inputs)
dest=lib/'assembled'/orig['name'];b=R.read(dest/'model.bbmodel');assert b['animations']==orig['animations'][:len(b['animations'])]
b['animations']=copy.deepcopy(orig['animations']);R.write(dest/'model.bbmodel',b)
assert b['groups']==orig['groups'] and R.sha(dest/'atlas.png')==R.sha(v3/'assembly/atlas.png')
tree(mod,out/'modules/sol003_outfit/5');tree(dest,out/'assembly');print('Cut plan applied',R.sha(out/'assembly/model.bbmodel'))
