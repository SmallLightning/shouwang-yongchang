"""Build the R1 ENM-001 accessory-clearance candidate, retaining its existing design choices."""
import json
import shutil
import subprocess
import sys
from pathlib import Path

repo,work,plan=map(Path,sys.argv[1:])
assert work.resolve().drive.upper()=='D:'
root=repo/'asset_records/models'
base=root/'3D-ENM-001_v02'
standard=repo/'asset_records/standards/ASSET-BASE-001-R1'
fixture=work/'fixture'
fixture.mkdir()
for item in ('tools','templates','modules/body'):
    shutil.copytree(standard/item,fixture/item)
for version in ('v01','v02'):
    shutil.copytree(root/f'3D-ENM-001_{version}'/'modules',fixture/'modules',dirs_exist_ok=True)
sys.path.insert(0,str(fixture/'tools'))
import library as R

module=fixture/'modules/enm001_outfit/3'
shutil.copytree(fixture/'modules/enm001_outfit/2',module)
metadata=R.read(module/'module.json')
metadata['version']='3'
R.write(module/'module.json',metadata)
model=R.read(module/'model.bbmodel')
parts={item['name']:item for item in model['elements']}
changed=set()
old={}
def form(name,lo,hi):
    e=parts[name]
    old.setdefault(name,{key:e.get(key) for key in ('from','to','origin')})
    e['from'],e['to']=list(lo),list(hi)
    e['origin']=[round((a+b)/2,6) for a,b in zip(lo,hi)]
    changed.add(e['uuid'])
def shift(name,offset):
    e=parts[name]
    form(name,*([round(v+d,6) for v,d in zip(e[key],offset)] for key in ('from','to')))
transforms=json.loads(plan.read_bytes())
assert set(transforms) == {'left tool loop belt strap','left plain loop side','left tool tag two'}
for name,delta in transforms.items():
    shift(name,delta)
R.write(module/'model.bbmodel',model)
def call(tool,*args):
    subprocess.run([sys.executable,str(fixture/'tools'/tool),*map(str,args)],cwd=fixture,check=True)
call('lint.py',module)
prior=R.read(base/'assembly/model.bbmodel')
ingredients=['body','enm001_head','enm001_hair','enm001_outfit@3','enm001_shoes']
call('build.py','--name',prior['name'],'--modules',*ingredients)
built=fixture/'assembled'/prior['name']
candidate=R.read(built/'model.bbmodel')
assert candidate['groups']==prior['groups']
for clip in candidate['animations']:
    original=next(a for a in prior['animations'] if a['name']==clip['name'])
    assert clip==original,clip['name']
candidate['animations']=prior['animations']
R.write(built/'model.bbmodel',candidate)
assert R.sha(built/'atlas.png')==R.sha(base/'assembly/atlas.png')
assert [e for e in prior['elements'] if e['uuid'] not in changed]==[e for e in candidate['elements'] if e['uuid'] not in changed]
shutil.copytree(built,work/'assembly')
shutil.copytree(module,work/'modules/enm001_outfit/3')
R.write(work/'POUCH_PLAN.json',{
    'base':base.name,'source_front':'-Z','variants':ingredients,'target_size':{
        'blockbench_units':[round(max(e['to'][axis] for e in prior['elements']) - min(e['from'][axis] for e in prior['elements']),6) for axis in range(3)],
        'fit_policy':'keep the existing R1 rig and body extents'},
    'transforms_bb':transforms,'before':old,'cubes':[{key:e.get(key) for key in ('name','from','to','origin','rotation')}
                    for e in model['elements'] if e['uuid'] in changed],
})
