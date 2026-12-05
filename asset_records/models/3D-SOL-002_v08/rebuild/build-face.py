"""Build the long face, eyes and stubble using the existing R1 head atlas."""
import copy
import shutil
import subprocess
import sys
import uuid
from pathlib import Path

repo,out=map(Path,sys.argv[1:])
assert out.resolve().drive.upper()=='D:'
models=repo/'asset_records/models'
source=models/'3D-SOL-002_v07'
r1=repo/'asset_records/standards/ASSET-BASE-001-R1'
fixture=out/'fixture'
fixture.mkdir(parents=True)
for k in ('tools','templates','modules/body'):
    shutil.copytree(r1/k,fixture/k)
for n in ('01','02','03','04'):
    shutil.copytree(models/f'3D-SOL-002_v{n}'/'modules',fixture/'modules',dirs_exist_ok=True)
sys.path.insert(0,str(fixture/'tools'))
import library as R
base=fixture/'modules/sol002_head/1'
module=fixture/'modules/sol002_head/2'
shutil.copytree(base,module)
config=R.read(module/'module.json')
config['version']='2'
R.write(module/'module.json',config)
d=R.read(module/'model.bbmodel')
existing={e['name']:e for e in d['elements']}
original=copy.deepcopy(existing)
_,groups,_,binding=R.index(d)
head_group=groups[binding[existing['face']['uuid']]]
palette={'skin':'face','shadow':'chin wedge','light':'nose','stubble':'soft stubble centre',
         'white':'white R','dark':'iris R'}
changed=set()

def block(name,low,high,shade,rotation=(0,0,0)):
    item=existing.get(name)
    if item is None:
        item=copy.deepcopy(original['face'])
        item['name']=name
        item['uuid']=str(uuid.uuid5(uuid.NAMESPACE_URL,'yongchang/sol002/head/2/'+name))
        existing[name]=item
        d['elements'].append(item)
        head_group['children'].append(item['uuid'])
    item['from'],item['to']=list(low),list(high)
    item['origin']=[round((a+b)*.5,6) for a,b in zip(low,high)]
    item['rotation']=list(rotation)
    if shade=='amber':
        item['faces']=copy.deepcopy(original['iris R']['faces'])
        # Six original palette cells of the existing soft warm brown swatch.
        for i, direction in enumerate(('north','east','south','west','up','down')):
            x=(6+i)%16*8+1
            y=25+(6+i)//16*8
            item['faces'][direction]['uv']=[x,y,x+6,y+6]
    else:
        item['faces']=copy.deepcopy(original[palette[shade]]['faces'])
    changed.add(item['uuid'])

def pair(name,lo,hi,shade,angle=0.):
    for side,sign in (('L',-1),('R',1)):
        x0,x1=sorted((lo[0]*sign,hi[0]*sign))
        block(f'{name} {side}',(x0,*lo[1:]),(x1,*hi[1:]),shade,(0,0,angle*sign))

# Keep the wrap and ear line. Reduce width below the upper cheek, with rounded sloping lateral panels.
block('face',(-3.12,27.40,-2.98),(3.12,32.39,2.43),'skin')
block('long cheek base',(-1.91,25.44,-2.875),(1.91,27.85,2.14),'skin')
block('chin wedge',(-1.42,24.92,-2.79),(1.42,25.99,1.92),'skin')
pair('downward jaw facet',(1.91,26.05,-2.875),(2.89,27.85,2.04),'skin')
pair('lower cheek bevel',(1.91,25.52,-2.875),(2.44,26.05,1.98),'skin')
pair('chin side step',(1.42,25.17,-2.79),(1.91,25.44,1.98),'skin')
pair('hidden cheek joint',(1.81,25.65,-2.73),(2.16,27.24,1.77),'skin')
pair('hidden chin joint',(1.27,25.26,-2.67),(1.64,25.54,1.81),'skin')
block('chin underfold',(-1.18,24.92,-2.57),(1.18,25.14,1.97),'shadow')
# Short nose front, with inset vertical bridge and broad tip.
block('nose',(-.23,27.43,-3.23),(.28,28.51,-2.91),'light')
block('nose bridge',(-.14,28.11,-3.16),(.19,28.83,-2.94),'light')
block('nose tip',(-.25,27.53,-3.40),(.30,27.80,-3.12),'light')
block('small nostril shade',(-.18,27.46,-3.25),(.22,27.56,-3.06),'shadow')
block('mouth line',(-.55,26.44,-2.997),(.55,26.56,-2.853),'stubble')
pair('short lip end',(.45,26.50,-2.961),(.68,26.59,-2.853),'stubble',3)
# Eyes stay inside the temple hair. A small brow slope and a narrow lid distinguish them.
pair('white',(.74,28.69,-3.115),(2.35,29.35,-2.958),'white')
pair('upper eyelid',(.73,29.27,-3.242),(2.36,29.43,-3.037),'dark',5)
pair('eye lower corner shade',(1.91,28.65,-3.144),(2.31,28.80,-2.96),'skin',9)
pair('straight brow',(.74,29.63,-3.232),(2.35,29.96,-2.959),'dark',7)
pair('iris',(1.18,28.69,-3.197),(1.83,29.34,-3.09),'amber')
pair('pupil',(1.36,28.78,-3.251),(1.66,29.29,-3.173),'dark')
pair('catchlight',(1.32,29.12,-3.279),(1.50,29.25,-3.23),'white')
# Discrete shallow stubble replaces the old continuous three bars.
block('soft stubble centre',(-.075,25.17,-2.833),(.073,25.39,-2.765),'amber')
pair('soft stubble',(.45,25.09,-2.830),(.55,25.34,-2.765),'amber',5)
pair('short stubble inner',(.70,25.24,-2.830),(.82,25.36,-2.765),'amber',12)
pair('short stubble above chin',(.97,25.45,-2.934),(1.12,25.67,-2.853),'amber',10)
pair('short stubble cheek',(1.29,25.69,-2.931),(1.41,25.89,-2.85),'amber',15)
pair('short stubble far cheek',(1.72,25.88,-2.925),(1.85,26.07,-2.85),'amber',20)

R.write(module/'model.bbmodel',d)
def run(script,*args):
    subprocess.run([sys.executable,str(fixture/'tools'/script),*map(str,args)],cwd=fixture,check=True)
run('lint.py',module)
old=R.read(source/'assembly/model.bbmodel')
ingredients=['body','sol002_head@2','sol002_headwrap@2','sol002_outfit@3','sol002_shoes@2']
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
shutil.copytree(module,out/'modules/sol002_head/2')
R.write(out/'FACE_PLAN.json',{'base':source.name,'reference':'3D-SOL-002_v01/REFERENCE_DETAIL_HEAD_HAIR_DRAFT_v01.png',
    'rig_bb_reference_height':33.585,'front':'-Z','new_modules':ingredients,'elements':[
    {f:e[f] for f in ('uuid','name','from','to','origin','rotation')}
    for e in d['elements'] if e['uuid'] in changed], 'changed':len(changed)})
