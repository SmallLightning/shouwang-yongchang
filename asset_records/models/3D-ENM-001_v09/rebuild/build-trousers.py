"""Build gathered trousers and layered shin wraps over the ENM-001 v08 rig."""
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
previous=root/'3D-ENM-001_v08'
standard=repo/'asset_records/standards/ASSET-BASE-001-R1'
fixture=work/'fixture'
fixture.mkdir(parents=True)
for item in ('tools','templates','modules/body'):
    shutil.copytree(standard/item,fixture/item)
for version in ('v01','v02','v03','v04','v05','v06','v07','v08'):
    shutil.copytree(root/f'3D-ENM-001_{version}'/'modules',fixture/'modules',dirs_exist_ok=True)
sys.path.insert(0,str(fixture/'tools'))
import library as R

module=fixture/'modules/enm001_outfit/7'
shutil.copytree(fixture/'modules/enm001_outfit/6',module)
meta=R.read(module/'module.json')
meta['version']='7'
R.write(module/'module.json',meta)
d=R.read(module/'model.bbmodel')
parts={e['name']:e for e in d['elements']}
original=copy.deepcopy(parts)
_,groups,_,binding=R.index(d)
changed=set()
moved={}
swatch={'charcoal':'dark wide thigh R','crease':'trouser side crease R','dark':'worn hem cuff R',
        'wrap_light':'forearm volume R','wrap_middle':'wide folded front R','wrap_shadow':'brown wrist layer R'}

def panel(name,seed,low,high,tone):
    for suffix,sign in (('L',-1),('R',1)):
        target=f'{name} {suffix}'
        source=original[f'{seed} {suffix}']
        anchor=parts[source['name']]
        if target not in parts:
            e=copy.deepcopy(source)
            e['name']=target
            e['uuid']=str(uuid.uuid5(uuid.NAMESPACE_URL,'yongchang/enm001/outfit/7/'+target))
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

# Keep the upper pants inside the existing skirt fit, then widen the folds just above the knee.
panel('dark wide thigh','dark wide thigh',(.55,7.04,-1.70),(3.54,14.05,1.64),'charcoal')
panel('trouser side crease','trouser side crease',(2.92,8.62,-1.76),(3.66,11.66,1.54),'crease')
panel('knee front central pleat','dark wide thigh',(1.15,7.10,-1.825),(2.85,10.96,-1.46),'charcoal')
panel('knee inner short pleat','dark wide thigh',(.56,7.26,-1.77),(1.32,9.50,-1.27),'dark')
panel('knee outer billow','dark wide thigh',(2.69,7.42,-1.75),(3.73,10.45,1.57),'crease')
panel('knee rear diagonal volume','dark wide thigh',(.79,7.32,1.34),(3.44,10.83,1.76),'dark')
panel('lower trouser gathering','dark wide thigh',(.82,6.76,-1.594),(3.18,7.60,1.57),'charcoal')
panel('worn hem cuff','worn hem cuff',(.77,6.39,-1.56),(3.31,7.48,1.57),'dark')
panel('trouser cuff binding','worn hem cuff',(.79,6.43,-1.62),(3.29,6.80,1.58),'crease')

# Use existing palette cells for an overlapping low-contrast cloth wrap above the shoe.
panel('tapered shin','tapered shin',(.95,2.26,-1.29),(3.12,6.96,1.27),'dark')
panel('shin front rolled cloth','shin front rolled cloth',(.89,3.20,-1.42),(3.19,5.76,1.32),'wrap_shadow')
panel('shin wrap high turn','shin front rolled cloth',(.86,4.85,-1.505),(3.23,5.68,1.36),'wrap_middle')
panel('shin wrap middle turn','shin front rolled cloth',(.92,4.09,-1.49),(3.22,4.95,1.38),'wrap_light')
panel('shin wrap low turn','shin front rolled cloth',(.99,3.37,-1.47),(3.17,4.18,1.34),'wrap_middle')
panel('shin wrap end fold','shin front rolled cloth',(2.51,3.41,-1.53),(3.02,4.96,-1.34),'wrap_light')

R.write(module/'model.bbmodel',d)
def call(tool,*args):
    subprocess.run([sys.executable,str(fixture/'tools'/tool),*map(str,args)],cwd=fixture,check=True)
call('lint.py',module)
old=R.read(previous/'assembly/model.bbmodel')
inputs=['body','enm001_head@2','enm001_hair@2','enm001_outfit@7','enm001_shoes']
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
shutil.copytree(module,work/'modules/enm001_outfit/7')
R.write(work/'TROUSER_PLAN.json',{'base':previous.name,'source_front':'-Z','variants':inputs,'target_size':{
    'blockbench_units':[round(max(e['to'][axis] for e in old['elements'])-min(e['from'][axis] for e in old['elements']),6) for axis in range(3)]},
    'before':moved,'cubes':[{k:e.get(k) for k in ('name','from','to','origin','rotation')} for e in d['elements'] if e['uuid'] in changed]})
