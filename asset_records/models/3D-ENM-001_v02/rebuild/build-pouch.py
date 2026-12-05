"""Build the R1 ENM-001 accessory-clearance candidate, retaining its existing design choices."""
import copy
import shutil
import subprocess
import sys
import uuid
from pathlib import Path

repo,work=map(Path,sys.argv[1:])
assert work.resolve().drive.upper()=='D:'
base=repo/'asset_records/models/3D-ENM-001_v01'
standard=repo/'asset_records/standards/ASSET-BASE-001-R1'
fixture=work/'fixture'
fixture.mkdir()
for item in ('tools','templates','modules/body'):
    shutil.copytree(standard/item,fixture/item)
shutil.copytree(base/'modules',fixture/'modules',dirs_exist_ok=True)
sys.path.insert(0,str(fixture/'tools'))
import library as R

module=fixture/'modules/enm001_outfit/2'
shutil.copytree(fixture/'modules/enm001_outfit/1',module)
metadata=R.read(module/'module.json')
metadata['version']='2'
R.write(module/'module.json',metadata)
model=R.read(module/'model.bbmodel')
parts={item['name']:item for item in model['elements']}
_,groups,_,binding=R.index(model)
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
for name in ('small left pouch core','left pouch flap','fastening patch'):
    shift(name,(1,2.5,-.25))
shift('belt folded wrap at left hip',(0,.75,1))
shift('left tool tag one',(-.5,0,0))
shift('left tool tag two',(-.5,.5,.15))
form('left plain loop side',(-3.96,13.16,.98),(-3.67,15.61,1.81))
shift('left waist fastening dot',(-.3,.5,.26))
source=parts['belt folded wrap at left hip']
strap=copy.deepcopy(source)
strap['name']='left tool loop belt strap'
strap['uuid']=str(uuid.uuid5(uuid.NAMESPACE_URL,'yongchang/enm001/outfit/2/left tool loop belt strap'))
model['elements'].append(strap)
groups[binding[source['uuid']]]['children'].append(strap['uuid'])
parts[strap['name']]=strap
form(strap['name'],(-3.94,15.31,1.09),(-2.88,15.78,1.57))
old.pop(strap['name'])
R.write(module/'model.bbmodel',model)
def call(tool,*args):
    subprocess.run([sys.executable,str(fixture/'tools'/tool),*map(str,args)],cwd=fixture,check=True)
call('lint.py',module)
prior=R.read(base/'assembly/model.bbmodel')
ingredients=['body','enm001_head','enm001_hair','enm001_outfit@2','enm001_shoes']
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
shutil.copytree(module,work/'modules/enm001_outfit/2')
R.write(work/'POUCH_PLAN.json',{
    'base':base.name,'source_front':'-Z','variants':ingredients,'target_size':{
        'blockbench_units':[round(max(e['to'][axis] for e in prior['elements']) - min(e['from'][axis] for e in prior['elements']),6) for axis in range(3)],
        'fit_policy':'keep the existing R1 rig and body extents'},
    'before':old,'cubes':[{key:e.get(key) for key in ('name','from','to','origin','rotation')}
                    for e in model['elements'] if e['uuid'] in changed],
})
