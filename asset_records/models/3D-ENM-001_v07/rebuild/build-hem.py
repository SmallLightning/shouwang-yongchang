"""Build the staggered front and rear panels of the ENM-001 short tunic hem."""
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
previous=root/'3D-ENM-001_v06'
standard=repo/'asset_records/standards/ASSET-BASE-001-R1'
fixture=work/'fixture'
fixture.mkdir(parents=True)
for item in ('tools','templates','modules/body'):
    shutil.copytree(standard/item,fixture/item)
for version in ('v01','v02','v03','v04','v05','v06'):
    shutil.copytree(root/f'3D-ENM-001_{version}'/'modules',fixture/'modules',dirs_exist_ok=True)
sys.path.insert(0,str(fixture/'tools'))
import library as R

module=fixture/'modules/enm001_outfit/5'
shutil.copytree(fixture/'modules/enm001_outfit/4',module)
meta=R.read(module/'module.json')
meta['version']='5'
R.write(module/'module.json',meta)
d=R.read(module/'model.bbmodel')
parts={e['name']:e for e in d['elements']}
original=copy.deepcopy(parts)
_,groups,_,binding=R.index(d)
changed=set()
moved={}
swatch={'rust':'upper shoulder drape','dark_rust':'front short coat panel R',
        'shadow':'rear short coat panel R','trim':'front lower piping R'}

def panel(name,seed,low,high,tone):
    for suffix,sign in (('L',-1),('R',1)):
        target=f'{name} {suffix}'
        source=original[f'{seed} {suffix}']
        anchor=parts[source['name']]
        if target not in parts:
            e=copy.deepcopy(source)
            e['name']=target
            e['uuid']=str(uuid.uuid5(uuid.NAMESPACE_URL,'yongchang/enm001/outfit/5/'+target))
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

# Keep the original SkirtL/R bindings and pivots. Overlay wider upper laps above staggered lower pieces.
panel('front short coat panel','front short coat panel',(.22,12.67,-2.25),(3.12,15.02,-1.60),'dark_rust')
panel('front upper inner lap','front short coat panel',(.25,13.68,-2.42),(1.28,14.76,-1.93),'rust')
panel('front upper middle lap','front short coat panel',(1.24,13.76,-2.289),(2.33,14.80,-1.90),'rust')
panel('front upper outside lap','front short coat panel',(2.27,13.84,-2.34),(3.20,14.81,-1.92),'dark_rust')
panel('front inner hanging panel','front short coat panel',(.29,12.27,-2.37),(1.25,13.88,-1.94),'dark_rust')
panel('front middle hanging panel','front short coat panel',(1.20,12.39,-2.35),(2.28,13.96,-1.89),'dark_rust')
panel('front outside hanging panel','front short coat panel',(2.22,12.54,-2.31),(3.10,14.03,-1.92),'dark_rust')
panel('front lower piping','front lower piping',(.30,12.26,-2.387),(1.27,12.62,-1.98),'trim')
panel('front middle hem lip','front lower piping',(1.21,12.40,-2.372),(2.28,12.77,-1.97),'trim')
panel('front outer hem lip','front lower piping',(2.24,12.54,-2.358),(3.09,12.88,-1.95),'trim')
panel('rear short coat panel','rear short coat panel',(.19,12.61,1.60),(3.17,15.19,2.21),'shadow')
panel('rear upper inner lap','rear short coat panel',(.21,13.64,1.94),(1.26,14.99,2.37),'rust')
panel('rear upper middle lap','rear short coat panel',(1.19,13.70,1.94),(2.27,15.03,2.35),'dark_rust')
panel('rear upper outer lap','rear short coat panel',(2.24,13.82,1.91),(3.22,15.11,2.29),'rust')
panel('rear inner hanging panel','rear short coat panel',(.26,12.49,1.94),(1.38,13.76,2.32),'dark_rust')
panel('rear middle hanging panel','rear short coat panel',(1.35,12.59,1.92),(2.38,13.85,2.30),'dark_rust')
panel('rear outside hanging panel','rear short coat panel',(2.34,12.74,1.90),(3.12,13.96,2.26),'dark_rust')
panel('rear offset hem lip','rear short coat panel',(.28,12.46,1.99),(1.36,12.76,2.34),'trim')

R.write(module/'model.bbmodel',d)
def call(tool,*args):
    subprocess.run([sys.executable,str(fixture/'tools'/tool),*map(str,args)],cwd=fixture,check=True)
call('lint.py',module)
old=R.read(previous/'assembly/model.bbmodel')
inputs=['body','enm001_head@2','enm001_hair@2','enm001_outfit@5','enm001_shoes']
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
shutil.copytree(module,work/'modules/enm001_outfit/5')
R.write(work/'HEM_PLAN.json',{'base':previous.name,'source_front':'-Z','variants':inputs,'target_size':{
    'blockbench_units':[round(max(e['to'][axis] for e in old['elements'])-min(e['from'][axis] for e in old['elements']),6) for axis in range(3)]},
    'before':moved,'cubes':[{k:e.get(k) for k in ('name','from','to','origin','rotation')} for e in d['elements'] if e['uuid'] in changed]})
