"""Build the R1 ENM-001 upper sleeve folds and hollow forearm turnbacks."""
import copy
import math
import shutil
import subprocess
import sys
import uuid
from pathlib import Path

repo,work=map(Path,sys.argv[1:])
assert work.resolve().drive.upper()=='D:'
root=repo/'asset_records/models'
previous=root/'3D-ENM-001_v05'
standard=repo/'asset_records/standards/ASSET-BASE-001-R1'
fixture=work/'fixture'
fixture.mkdir(parents=True)
for item in ('tools','templates','modules/body'):
    shutil.copytree(standard/item,fixture/item)
for version in ('v01','v02','v03','v04','v05'):
    shutil.copytree(root/f'3D-ENM-001_{version}'/'modules',fixture/'modules',dirs_exist_ok=True)
sys.path.insert(0,str(fixture/'tools'))
import library as R

module=fixture/'modules/enm001_outfit/4'
shutil.copytree(fixture/'modules/enm001_outfit/3',module)
meta=R.read(module/'module.json')
meta['version']='4'
R.write(module/'module.json',meta)
d=R.read(module/'model.bbmodel')
parts={e['name']:e for e in d['elements']}
original=copy.deepcopy(parts)
_,groups,_,binding=R.index(d)
changed=set()
moved={}
swatch={'rust':'upper shoulder drape','dark_rust':'upper short sleeve R','warm_grey':'wide folded front R',
        'light':'sleeve folded edge R','rim':'forearm volume R','shadow':'brown wrist layer R'}

def panel(name,seed,low,high,tone):
    for suffix,sign in (('L',-1),('R',1)):
        target=f'{name} {suffix}'
        source=original[f'{seed} {suffix}']
        anchor=parts[source['name']]
        if target not in parts:
            e=copy.deepcopy(source)
            e['name']=target
            e['uuid']=str(uuid.uuid5(uuid.NAMESPACE_URL,'yongchang/enm001/outfit/4/'+target))
            d['elements'].append(e)
            groups[binding[anchor['uuid']]]['children'].append(e['uuid'])
            parts[target]=e
        e=parts[target]
        if target in original:
            moved[target]={k:original[target].get(k) for k in ('from','to','origin','rotation')}
        left,right=sorted((sign*low[0],sign*high[0]))
        e['from']=[left,*low[1:]]
        e['to']=[right,*high[1:]]
        e['origin']=copy.deepcopy(source['origin'])
        e['rotation']=copy.deepcopy(source.get('rotation',[0,0,0]))
        e['faces']=copy.deepcopy(original[swatch[tone]]['faces'])
        changed.add(e['uuid'])

# Keep the upper arm envelope. Make red laps over the shoulder and subdue the old grey slab.
panel('sleeve side fold','sleeve side fold',(3.56,20.45,-1.84),(6.11,22.35,1.68),'dark_rust')
panel('shoulder upper face lap','sleeve side fold',(3.67,21.53,-1.89),(5.31,22.28,-1.63),'rust')
panel('shoulder upper outer lap','sleeve side fold',(5.26,21.35,-1.87),(6.02,22.05,1.58),'rust')
panel('shoulder lower face lap','sleeve side fold',(3.72,20.60,-1.885),(6.07,21.35,-1.56),'rust')
panel('shoulder rear overlap','sleeve side fold',(3.81,20.68,1.48),(5.97,21.94,1.68),'rust')
panel('sleeve folded edge','sleeve folded edge',(3.72,18.46,-1.77),(6.17,19.33,1.71),'dark_rust')
panel('sleeve edge narrow ridge','sleeve folded edge',(3.81,18.47,-1.83),(6.21,18.87,1.76),'rust')

# Four flanks make an open rectangular edge above the underlying dark wrist layer.
# The outer bounds remain inside the old front fold, except where the origin already preserves its seat.
panel('wide folded front','wide folded front',(3.88,16.77,-1.60),(5.94,17.85,1.16),'warm_grey')
panel('mid forearm short lap','wide folded front',(3.97,17.14,-1.645),(5.90,17.75,-1.45),'rim')
panel('cuff front turnback','wide folded front',(3.91,16.08,-1.662),(5.99,16.86,-1.00),'light')
panel('cuff rear turnback','wide folded front',(3.93,16.10,.72),(5.98,16.85,1.19),'light')
panel('cuff outer turnback','wide folded front',(5.50,16.08,-1.10),(6.01,16.86,.83),'light')
panel('cuff inner turnback','wide folded front',(3.84,16.10,-1.08),(4.30,16.87,.85),'rim')
panel('thin inner front fold','wide folded front',(4.08,16.04,-1.41),(5.80,16.29,-1.02),'rim')
panel('thin inner outer fold','wide folded front',(5.48,16.04,-1.01),(5.78,16.27,.68),'rim')

R.write(module/'model.bbmodel',d)
def call(tool,*args):
    subprocess.run([sys.executable,str(fixture/'tools'/tool),*map(str,args)],cwd=fixture,check=True)
call('lint.py',module)
old=R.read(previous/'assembly/model.bbmodel')
inputs=['body','enm001_head@2','enm001_hair@2','enm001_outfit@4','enm001_shoes']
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
shutil.copytree(module,work/'modules/enm001_outfit/4')
R.write(work/'SLEEVE_PLAN.json',{'base':previous.name,'source_front':'-Z','variants':inputs,'target_size':{
    'blockbench_units':[round(max(e['to'][axis] for e in old['elements'])-min(e['from'][axis] for e in old['elements']),6) for axis in range(3)]},
    'before':moved,'cubes':[{k:e.get(k) for k in ('name','from','to','origin','rotation')} for e in d['elements'] if e['uuid'] in changed]})
