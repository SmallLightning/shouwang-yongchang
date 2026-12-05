"""Build a stepped R1 center apron over the v07 tunic split."""
import copy
import json
import math
import shutil
import subprocess
import sys
import uuid
from pathlib import Path

repo,work,plan=map(Path,sys.argv[1:])
assert work.resolve().drive.upper()=='D:'
root=repo/'asset_records/models'
previous=root/'3D-ENM-001_v07'
standard=repo/'asset_records/standards/ASSET-BASE-001-R1'
fixture=work/'fixture'
fixture.mkdir(parents=True)
for item in ('tools','templates','modules/body'):
    shutil.copytree(standard/item,fixture/item)
for version in ('v01','v02','v03','v04','v05','v06','v07'):
    shutil.copytree(root/f'3D-ENM-001_{version}'/'modules',fixture/'modules',dirs_exist_ok=True)
sys.path.insert(0,str(fixture/'tools'))
import library as R

module=fixture/'modules/enm001_outfit/6'
shutil.copytree(fixture/'modules/enm001_outfit/5',module)
meta=R.read(module/'module.json')
meta['version']='6'
R.write(module/'module.json',meta)
d=R.read(module/'model.bbmodel')
parts={e['name']:e for e in d['elements']}
original=copy.deepcopy(parts)
_,groups,_,binding=R.index(d)
changed=set()
shapes=json.loads(plan.read_bytes())
hips=groups[binding[parts['main waist belt']['uuid']]]
swatch={'rust':'upper shoulder drape','dark_rust':'front short coat panel R','trim':'front lower piping R'}
parts_table=(('front','upper','dark_rust'),('front','top_face','rust'),('front','middle_face','dark_rust'),
             ('front','lower','dark_rust'),('rear','upper','rust'),('rear','lower','dark_rust'))
for side,role,tone in parts_table:
    shape=shapes[side][role]
    seed=original[swatch[tone]]
    element=copy.deepcopy(seed)
    element['name']=f'central {side} apron {role.replace("_"," ")}'
    element['uuid']=str(uuid.uuid5(uuid.NAMESPACE_URL,'yongchang/enm001/outfit/6/'+element['name']))
    element['from'],element['to']=[round(v,5) for v in shape['from']],[round(v,5) for v in shape['to']]
    element['origin']=[round((a+b)/2,6) for a,b in zip(element['from'],element['to'])]
    element['rotation']=[shape['angle_deg'],0,0]
    d['elements'].append(element)
    hips['children'].append(element['uuid'])
    changed.add(element['uuid'])

R.write(module/'model.bbmodel',d)
def call(tool,*args):
    subprocess.run([sys.executable,str(fixture/'tools'/tool),*map(str,args)],cwd=fixture,check=True)
call('lint.py',module)
old=R.read(previous/'assembly/model.bbmodel')
inputs=['body','enm001_head@2','enm001_hair@2','enm001_outfit@6','enm001_shoes']
call('build.py','--name',old['name'],'--modules',*inputs)
built=fixture/'assembled'/old['name']
new=R.read(built/'model.bbmodel')
assert new['groups']==old['groups']
for a in new['animations']:
    assert a==next(b for b in old['animations'] if b['name']==a['name'])
new['animations']=old['animations']
R.write(built/'model.bbmodel',new)
assert R.sha(built/'atlas.png')==R.sha(previous/'assembly/atlas.png')
outside=lambda model:[e for e in model['elements'] if e['uuid'] not in changed]
assert outside(old)==outside(new)
shutil.copytree(built,work/'assembly')
shutil.copytree(module,work/'modules/enm001_outfit/6')
R.write(work/'APRON_PLAN.json',{'base':previous.name,'source_front':'-Z','variants':inputs,'target_size':{
    'blockbench_units':[round(max(e['to'][axis] for e in old['elements'])-min(e['from'][axis] for e in old['elements']),6) for axis in range(3)]},
    'screened_shapes':shapes,'cubes':[{k:e.get(k) for k in ('name','from','to','origin','rotation')} for e in d['elements'] if e['uuid'] in changed]})
