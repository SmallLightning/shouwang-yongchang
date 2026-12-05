
"""Build ENM-001's layered chest wrap over the v09 Blockbench assembly."""
import copy
import shutil
import subprocess
import sys
import uuid
from pathlib import Path

repo,work=map(Path,sys.argv[1:])
assert work.resolve().drive.upper()=='D:'
root=repo/'asset_records/models'
previous=root/'3D-ENM-001_v09'
standard=repo/'asset_records/standards/ASSET-BASE-001-R1'
fixture=work/'fixture'
fixture.mkdir(parents=True)
for item in ('tools','templates','modules/body'):
    shutil.copytree(standard/item,fixture/item)
for i in range(1,10):
    shutil.copytree(root/f'3D-ENM-001_v{i:02d}'/'modules',fixture/'modules',dirs_exist_ok=True)
sys.path.insert(0,str(fixture/'tools'))
import library as R

module=fixture/'modules/enm001_outfit/8'
shutil.copytree(fixture/'modules/enm001_outfit/7',module)
meta=R.read(module/'module.json')
meta['version']='8'
R.write(module/'module.json',meta)
d=R.read(module/'model.bbmodel')
parts={e['name']:e for e in d['elements']}
original=copy.deepcopy(parts)
_,groups,_,binding=R.index(d)
changed=set()
seed=original['ochre chest band top']
chest=groups[binding[seed['uuid']]]
tone={'base':'broad ochre cloth support','body':'brown wrist layer R','seam':'dark hip lining'}
def set_panel(name, low, high, shade):
    if name not in parts:
        panel=copy.deepcopy(seed)
        panel['name']=name
        panel['uuid']=str(uuid.uuid5(uuid.NAMESPACE_URL,'yongchang/enm001/outfit/8/'+name))
        d['elements'].append(panel)
        chest['children'].append(panel['uuid'])
        parts[name]=panel
    panel=parts[name]
    panel['from']=low
    panel['to']=high
    panel['faces']=copy.deepcopy(original[tone[shade]]['faces'])
    changed.add(panel['uuid'])

# The dark wrap stops below the crossed collar and above the existing belt.
set_panel('broad ochre cloth support',[-2.48,17.89,-2.27],[2.47,21.38,-1.86],'seam')
set_panel('ochre chest band top',[-2.30,20.69,-2.43],[2.31,21.56,-2.23],'body')
set_panel('ochre chest band middle',[-2.41,19.72,-2.42],[2.42,20.57,-2.22],'body')
set_panel('ochre chest band base',[-2.39,18.81,-2.37],[2.38,19.59,-2.19],'body')
set_panel('ochre chest lower panel',[-2.48,17.90,-2.36],[2.48,18.69,-2.14],'body')
set_panel('ochre chest rim at lower edge',[-2.36,17.80,-2.35],[2.36,17.99,-2.13],'base')
set_panel('ochre chest return L',[-2.52,18.71,-2.29],[-2.34,20.57,-1.87],'base')
set_panel('ochre chest return R',[2.34,18.68,-2.29],[2.52,20.56,-1.87],'base')
collar=parts['front crossover collar']
collar['from'][1]=21.09
changed.add(collar['uuid'])

R.write(module/'model.bbmodel',d)
def call(tool,*args):
    subprocess.run([sys.executable,str(fixture/'tools'/tool),*map(str,args)],cwd=fixture,check=True)
call('lint.py',module)
old=R.read(previous/'assembly/model.bbmodel')
inputs=['body','enm001_head@2','enm001_hair@2','enm001_outfit@8','enm001_shoes']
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
shutil.copytree(module,work/'modules/enm001_outfit/8')
dims=[round(max(e['to'][i] for e in old['elements'])-min(e['from'][i] for e in old['elements']),6) for i in range(3)]
R.write(work/'CHEST_PLAN.json',{'base':previous.name,'source_front':'-Z','variants':inputs,
    'target_size':{'blockbench_units':dims},
    'before':[e for e in original.values() if e['uuid'] in changed],
    'cubes':[e for e in d['elements'] if e['uuid'] in changed]})

