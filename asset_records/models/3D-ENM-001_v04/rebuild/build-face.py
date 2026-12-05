"""Rebuild the R1 ENM-001 face using the candidate head views and the existing atlas."""
import copy
import shutil
import subprocess
import sys
import uuid
from pathlib import Path

repo,work=map(Path,sys.argv[1:])
assert work.resolve().drive.upper()=='D:'
root=repo/'asset_records/models'
previous=root/'3D-ENM-001_v03'
standard=repo/'asset_records/standards/ASSET-BASE-001-R1'
fixture=work/'fixture'
fixture.mkdir(parents=True)
for item in ('tools','templates','modules/body'):
    shutil.copytree(standard/item,fixture/item)
for version in ('v01','v02','v03'):
    shutil.copytree(root/f'3D-ENM-001_{version}'/'modules',fixture/'modules',dirs_exist_ok=True)
sys.path.insert(0,str(fixture/'tools'))
import library as R

module=fixture/'modules/enm001_head/2'
shutil.copytree(fixture/'modules/enm001_head/1',module)
meta=R.read(module/'module.json')
meta['version']='2'
R.write(module/'module.json',meta)
d=R.read(module/'model.bbmodel')
parts={e['name']:e for e in d['elements']}
original=copy.deepcopy(parts)
_,groups,_,binding=R.index(d)
group=groups[binding[parts['sculpted face']['uuid']]]
palette={'skin':'sculpted face','pink':'nose','recess':'chin block','dark':'brow R',
         'white':'eye light R','pupil':'iris R'}
changed=set()

def block(name,lo,hi,tone,rot=(0,0,0)):
    if name not in parts:
        current=copy.deepcopy(original['sculpted face'])
        current['name']=name
        current['uuid']=str(uuid.uuid5(uuid.NAMESPACE_URL,'yongchang/enm001/head/2/'+name))
        parts[name]=current
        group['children'].append(current['uuid'])
        d['elements'].append(current)
    e=parts[name]
    e['from'],e['to']=list(lo),list(hi)
    e['origin']=[round((a+b)/2,6) for a,b in zip(lo,hi)]
    e['rotation']=list(rot)
    e['faces']=copy.deepcopy(original[palette.get(tone,'iris R')]['faces'])
    if tone=='amber':
        for i,face in enumerate(('north','east','south','west','up','down')):
            x=97+i*8
            y=25
            if x>=128:
                x-=128
                y+=8
            e['faces'][face]['uv']=[x,y,x+6,y+6]
    changed.add(e['uuid'])

def pair(name,lo,hi,tone,angle=0):
    for suffix,side in (('L',-1),('R',1)):
        xs=sorted((lo[0]*side,hi[0]*side))
        block(f'{name} {suffix}',(xs[0],*lo[1:]),(xs[1],*hi[1:]),tone,(0,0,angle*side))

# Hold the skull and neck interface while stepping the front and underside of the jaw.
block('sculpted face',(-3.09,26.42,-2.79),(3.09,32.19,2.13),'skin')
block('forehead panel',(-2.67,29.82,-3.04),(2.67,31.78,-2.68),'skin')
block('lower cheek',(-2.18,25.70,-2.89),(2.19,27.03,1.55),'skin')
block('chin block',(-1.88,25.12,-2.76),(1.88,26.12,1.25),'skin')
pair('jaw outside',(2.12,25.93,-2.89),(2.75,27.15,-.88),'skin')
pair('jaw bottom facet',(1.87,25.38,-2.76),(2.20,25.90,-.94),'skin')
pair('jaw lateral seat',(1.85,25.50,-2.67),(2.36,26.19,1.25),'skin')
pair('front cheek plane',(.57,26.84,-3.13),(2.58,28.64,-2.65),'skin')
pair('outer cheek facet',(2.41,26.68,-2.93),(2.97,28.67,-1.30),'skin')
block('nose root face bridge',(-.62,26.79,-3.115),(.60,29.83,-2.67),'skin')
# The lids and raised brow frame the projected iris. Keep the long dark forelocks clear of the rim.
pair('eye light',(.85,28.78,-3.13),(2.36,29.36,-2.75),'white')
pair('upper lid',(.82,29.28,-3.258),(2.38,29.44,-3.02),'dark',6)
pair('outer eye cheek wall',(2.17,28.63,-3.06),(2.42,29.48,-2.70),'skin')
pair('brow',(.68,29.56,-3.33),(2.25,29.87,-3.15),'dark',9)
pair('brow root',(.67,29.60,-3.19),(1.97,29.83,-2.66),'skin',6)
pair('iris',(1.19,28.78,-3.242),(1.87,29.32,-3.08),'amber')
pair('iris pupil',(1.38,28.83,-3.282),(1.69,29.26,-3.21),'pupil')
pair('iris glint',(1.34,29.10,-3.303),(1.47,29.22,-3.265),'white')
block('nose',(-.23,27.58,-3.31),(.24,28.63,-2.96),'pink')
block('nose tip',(-.27,27.55,-3.52),(.27,27.77,-3.22),'pink')
block('nose underside',(-.20,27.51,-3.36),(.20,27.61,-3.13),'recess')
# Keep the tense expression as a short narrow closure with a restrained lower edge.
block('mouth',(-.66,26.72,-3.204),(.64,26.85,-3.04),'dark')
block('lower lip edge',(-.46,26.68,-3.221),(.46,26.75,-3.112),'pink')
block('narrow lip light',(-.43,26.759,-3.221),(.44,26.80,-3.17),'white')
pair('tight mouth corner',(.48,26.68,-3.205),(.68,26.81,-3.07),'recess',-7)
# Build the outer folds around the recessed ear center.
for side,direction,label in (('left',-1,'L'),('right',1,'R')):
    x0,x1=sorted((3.00*direction,3.52*direction))
    block('ear '+side,(x0,27.27,-.63),(x1,28.50,.52),'recess')
pair('ear top rim',(3.44,28.29,-.65),(3.72,28.53,.44),'pink')
pair('ear rear rim',(3.45,27.46,.26),(3.73,28.38,.56),'skin')
pair('ear lobe',(3.44,27.30,-.47),(3.67,27.61,.34),'skin')
pair('ear front notch',(3.41,27.69,-.65),(3.65,28.22,-.39),'skin')

R.write(module/'model.bbmodel',d)
def call(tool,*args):
    subprocess.run([sys.executable,str(fixture/'tools'/tool),*map(str,args)],cwd=fixture,check=True)
call('lint.py',module)
old=R.read(previous/'assembly/model.bbmodel')
inputs=['body','enm001_head@2','enm001_hair','enm001_outfit@3','enm001_shoes']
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
shutil.copytree(module,work/'modules/enm001_head/2')
R.write(work/'FACE_PLAN.json',{'base':previous.name,'source_front':'-Z','variants':inputs,'target_size':{
    'blockbench_units':[round(max(e['to'][axis] for e in old['elements'])-min(e['from'][axis] for e in old['elements']),6) for axis in range(3)]},
    'cubes':[{k:e.get(k) for k in ('name','from','to','origin','rotation')} for e in d['elements'] if e['uuid'] in changed]})
