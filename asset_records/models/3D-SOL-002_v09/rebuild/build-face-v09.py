"""Build recessed sockets, profiled cheek volumes and ear rims on the R1 v08 head."""
import copy
import shutil
import subprocess
import sys
import uuid
from pathlib import Path

repo,out=map(Path,sys.argv[1:])
assert out.resolve().drive.upper()=='D:'
models=repo/'asset_records/models'
source=models/'3D-SOL-002_v08'
r1=repo/'asset_records/standards/ASSET-BASE-001-R1'
fixture=out/'fixture'
fixture.mkdir(parents=True)
for k in ('tools','templates','modules/body'):
    shutil.copytree(r1/k,fixture/k)
for n in ('01','02','03','04','08'):
    shutil.copytree(models/f'3D-SOL-002_v{n}'/'modules',fixture/'modules',dirs_exist_ok=True)
sys.path.insert(0,str(fixture/'tools'))
import library as R
base=fixture/'modules/sol002_head/2'
module=fixture/'modules/sol002_head/3'
shutil.copytree(base,module)
config=R.read(module/'module.json')
config['version']='3'
R.write(module/'module.json',config)
d=R.read(module/'model.bbmodel')
existing={e['name']:e for e in d['elements']}
original=copy.deepcopy(existing)
_,groups,_,binding=R.index(d)
head_group=groups[binding[existing['face']['uuid']]]
palette={'skin':'face','shadow':'chin wedge','light':'nose','stubble':'soft stubble centre',
         'white':'white R','dark':'pupil R','amber':'iris R','ear':'ear R'}
changed=set()

def block(name,low,high,shade,rotation=(0,0,0)):
    item=existing.get(name)
    if item is None:
        item=copy.deepcopy(original['face'])
        item['name']=name
        item['uuid']=str(uuid.uuid5(uuid.NAMESPACE_URL,'yongchang/sol002/head/3/'+name))
        existing[name]=item
        d['elements'].append(item)
        head_group['children'].append(item['uuid'])
    item['from'],item['to']=list(low),list(high)
    item['origin']=[round((a+b)*.5,6) for a,b in zip(low,high)]
    item['rotation']=list(rotation)
    item['faces']=copy.deepcopy(original[palette[shade]]['faces'])
    changed.add(item['uuid'])

def pair(name,lo,hi,shade,angle=0.):
    for side,sign in (('L',-1),('R',1)):
        x0,x1=sorted((lo[0]*sign,hi[0]*sign))
        block(f'{name} {side}',(x0,*lo[1:]),(x1,*hi[1:]),shade,(0,0,angle*sign))

# The center block remains behind the eyes. Forehead, nose root and cheeks frame actual recesses.
block('face',(-2.74,27.41,-2.69),(2.74,32.39,1.95),'skin')
block('forehead face shell',(-2.71,29.69,-3.10),(2.71,32.19,-2.58),'skin')
pair('upper temple volume',(2.64,28.86,-2.58),(3.12,32.08,1.82),'skin')
pair('outer socket wall',(2.13,28.60,-2.99),(2.39,29.54,-2.60),'skin')
block('nose root face shell',(-.65,28.47,-3.045),(.65,29.76,-2.60),'skin')
pair('cheek face shell',(.55,27.35,-3.07),(2.24,28.63,-2.594),'skin')
pair('outer cheek plane',(2.04,27.22,-2.82),(2.71,28.58,-1.61),'skin')
pair('upper cheek relief',(.88,28.44,-3.105),(2.14,28.59,-2.96),'skin',4)
# Break the lower side's vertical wall. The center keeps the original front edge for the stubble.
block('long cheek base',(-1.91,25.44,-2.875),(1.91,27.85,1.29),'skin')
pair('downward jaw facet',(1.91,26.05,-2.875),(2.61,27.68,-.64),'skin')
pair('lower cheek bevel',(1.91,25.52,-2.875),(2.30,26.05,-.72),'skin')
pair('chin side step',(1.42,25.17,-2.79),(1.91,25.44,-.52),'skin')
block('chin wedge',(-1.42,24.92,-2.79),(1.42,25.99,1.25),'skin')
block('chin underfold',(-1.18,24.92,-2.57),(1.18,25.14,1.23),'shadow')
pair('hidden cheek joint',(1.81,25.65,-2.73),(2.16,27.24,-.70),'skin')
pair('hidden chin joint',(1.27,25.26,-2.67),(1.64,25.54,-.61),'skin')
pair('rear jaw support',(1.38,26.61,-.76),(2.27,27.89,1.02),'skin')
pair('upper jaw side plane',(2.15,27.03,-1.69),(2.69,28.37,.21),'skin')
# Retain the existing eye positions and build a hood and eyelid at two depths.
pair('white',(.74,28.73,-3.105),(2.18,29.35,-2.65),'white')
pair('upper eyelid',(.72,29.28,-3.23),(2.23,29.43,-3.02),'dark',7)
pair('eye lower corner shade',(1.79,28.61,-3.12),(2.20,28.77,-2.94),'skin',8)
pair('straight brow',(.68,29.57,-3.34),(2.31,29.95,-3.006),'dark',7)
pair('inner lid seat',(.70,29.37,-3.16),(2.28,29.58,-2.66),'skin',5)
# Nose bridge and tip are separated along the protruding facial plane.
block('nose',(-.24,27.52,-3.39),(.25,28.57,-2.93),'light')
block('nose bridge',(-.14,28.22,-3.28),(.16,28.86,-3.00),'light')
block('nose tip',(-.29,27.53,-3.58),(.30,27.79,-3.31),'light')
block('small nostril shade',(-.22,27.49,-3.42),(.23,27.58,-3.10),'shadow')
# Shape an open concha using side-facing rims around a recessed earpiece.
pair('ear',(2.56,27.11,-.63),(3.32,28.51,.55),'ear')
pair('ear concha',(3.24,27.46,-.38),(3.38,28.43,.40),'shadow')
pair('ear helix upper',(3.22,28.31,-.56),(3.53,28.54,.48),'skin')
pair('ear helix rear',(3.25,27.48,.27),(3.55,28.47,.54),'skin')
pair('ear lobe',(3.19,27.11,-.43),(3.48,27.49,.32),'skin')
pair('ear tragus',(3.23,27.63,-.59),(3.48,28.34,-.33),'ear')
pair('ear inner fold',(3.27,27.58,-.17),(3.44,28.04,.15),'ear')

R.write(module/'model.bbmodel',d)
def run(script,*args):
    subprocess.run([sys.executable,str(fixture/'tools'/script),*map(str,args)],cwd=fixture,check=True)
run('lint.py',module)
old=R.read(source/'assembly/model.bbmodel')
ingredients=['body','sol002_head@3','sol002_headwrap@2','sol002_outfit@3','sol002_shoes@2']
run('build.py','--name',old['name'],'--modules',*ingredients)
folder=fixture/'assembled'/old['name']
new=R.read(folder/'model.bbmodel')
assert new['groups']==old['groups']
assert len(new['animations'])==len(old['animations'])
for a,b in zip(new['animations'],old['animations']):
    if a['name']!='Walk':
        assert a==b
new['animations']=old['animations']
R.write(folder/'model.bbmodel',new)
assert R.sha(folder/'atlas.png')==R.sha(source/'assembly/atlas.png')
scope=lambda project:[e for e in project['elements'] if e['uuid'] not in changed]
assert scope(new)==scope(old)
shutil.copytree(folder,out/'assembly')
shutil.copytree(module,out/'modules/sol002_head/3')
R.write(out/'FACE_PLAN.json',{'base':source.name,'reference':'3D-SOL-002_v01/REFERENCE_DETAIL_HEAD_HAIR_DRAFT_v01.png',
    'target_size':{'fit_policy':'preserve R1 height, pivots and extents from v08','blockbench_units': [round(max(e['to'][axis] for e in old['elements']) - min(e['from'][axis] for e in old['elements']),6) for axis in range(3)], 'rig_reference_height':33.585},'front':'-Z','new_modules':ingredients,'elements':[
    {f:e[f] for f in ('uuid','name','from','to','origin','rotation')}
    for e in d['elements'] if e['uuid'] in changed], 'changed':len(changed)})
