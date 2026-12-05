"""Build the ENM-001 segmented hair, fitted wrap, rear knot and short ribbons."""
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
previous=root/'3D-ENM-001_v04'
standard=repo/'asset_records/standards/ASSET-BASE-001-R1'
fixture=work/'fixture'
fixture.mkdir(parents=True)
for item in ('tools','templates','modules/body'):
    shutil.copytree(standard/item,fixture/item)
for version in ('v01','v02','v03','v04'):
    shutil.copytree(root/f'3D-ENM-001_{version}'/'modules',fixture/'modules',dirs_exist_ok=True)
sys.path.insert(0,str(fixture/'tools'))
import library as R

module=fixture/'modules/enm001_hair/2'
shutil.copytree(fixture/'modules/enm001_hair/1',module)
meta=R.read(module/'module.json')
meta['version']='2'
R.write(module/'module.json',meta)
d=R.read(module/'model.bbmodel')
parts={e['name']:e for e in d['elements']}
original=copy.deepcopy(parts)
_,groups,_,binding=R.index(d)
group=groups[binding[parts['inner hair cap']['uuid']]]
palette={'deep':'temple hair R','hair':'inner hair cap','top':'upper hair tier',
         'band':'cloth band across brow','fold':'rear cloth knot'}
changed=set()

def block(name,lo,hi,tone,rot=(0,0,0)):
    if name not in parts:
        current=copy.deepcopy(original['inner hair cap'])
        current['name']=name
        current['uuid']=str(uuid.uuid5(uuid.NAMESPACE_URL,'yongchang/enm001/hair/2/'+name))
        parts[name]=current
        group['children'].append(current['uuid'])
        d['elements'].append(current)
    e=parts[name]
    e['from'],e['to']=list(lo),list(hi)
    e['origin']=[round((a+b)/2,6) for a,b in zip(lo,hi)]
    e['rotation']=list(rot)
    e['faces']=copy.deepcopy(original[palette[tone]]['faces'])
    changed.add(e['uuid'])

def pair(name,lo,hi,tone,angles=(0,0,0)):
    for suffix,side in (('L',-1),('R',1)):
        xs=sorted((lo[0]*side,hi[0]*side))
        block(f'{name} {suffix}',(xs[0],*lo[1:]),(xs[1],*hi[1:]),tone,
              (angles[0],angles[1]*side,angles[2]*side))

# Shape the side masses around the ears rather than leaving one continuous slab.
pair('temple hair',(3.09,28.75,-1.94),(3.46,32.1,1.78),'deep')
pair('front cropped lock',(3.24,28.61,-2.25),(3.68,30.89,-1.63),'top',(0,0,-5))
pair('middle cropped lock',(3.29,28.82,-1.68),(3.65,30.63,-1.05),'hair',(2,0,-4))
pair('sideburn short edge',(3.30,28.68,-1.14),(3.58,29.65,-.62),'deep')
pair('behind ear upper lock',(3.17,28.69,.60),(3.57,30.26,1.53),'top')
pair('behind ear lower lock',(2.83,28.15,1.12),(3.24,29.42,2.40),'hair',(0,-8,0))
block('rear crown mass',(-2.76,29.10,2.08),(2.75,32.82,2.98),'deep')
block('rear crown facet',(-2.35,31.74,2.70),(2.38,33.12,3.17),'hair')
for i,(x,lo,hi) in enumerate(((-2.07,28.24,29.62),(-1.34,27.96,29.65),(-.58,27.83,29.62),
                              (.24,27.85,29.64),(1.05,28.02,29.63),(1.92,28.16,29.57))):
    block(f'nape short strand {i+1}',(x-.46,lo,2.68),(x+.43,hi,3.25+(i%2)*.10),
          ('hair','top')[i%2])
for i,(x,y,z) in enumerate(((-2.21,29.34,3.10),(-1.23,29.21,3.21),(-.18,29.20,3.32),
                            (.78,29.23,3.26),(1.87,29.35,3.12))):
    block(f'nape upper overlap {i+1}',(x-.55,y,2.79),(x+.55,31.17,z),('top','hair')[i%2])
# Three close fitting bands support separate exterior laps. Their fronts sit clear of the eyebrows.
block('cloth band across brow',(-3.20,31.05,-3.39),(3.22,31.83,-2.83),'fold')
block('cloth band across nape',(-3.10,30.85,2.98),(3.12,31.56,3.49),'fold')
block('side band left',(-3.62,30.84,-2.66),(-3.09,31.79,2.86),'band',(9,0,0))
block('side band right',(3.10,30.84,-2.66),(3.62,31.79,2.86),'band',(9,0,0))
pair('front band side turn',(2.65,31.00,-3.38),(3.65,31.87,-2.40),'band',(2,-21,-5))
pair('rear band side turn',(2.47,30.67,2.41),(3.59,31.47,3.40),'band',(7,-25,0))
for row,(bottom,height,inset) in enumerate(((31.09,.41,-3.45),(31.55,.39,-3.47))):
    for i,(x0,x1) in enumerate(((-2.86,-1.65),(-1.70,-.39),(-.45,.87),(.81,2.12),(2.06,2.91))):
        block(f'forehead wrap lap {row+1}.{i+1}',(x0,bottom+(i%3)*.035,inset+(i%2)*.025),
              (x1,bottom+height+(i%3)*.035,-3.22),'band' if row==0 else 'fold')
for row,(line,height,x) in enumerate(((31.02,.40,3.69),(31.54,.41,3.66))):
    for i,(z0,z1) in enumerate(((-2.33,-.78),(-.85,.85),(.76,2.58))):
        y=line-((z0+z1)*.5)*math.tan(math.radians(9))
        tip=x-(i%2)*.03
        pair(f'side wrap lap {row+1}.{i+1}',(tip-.42,y-height/2,z0),(tip,y+height/2,z1),'band',(9,0,0))
pair('nape wrap draw in',(.35,30.84,3.27),(2.90,31.44,3.56),'band',(0,0,10))

# Replace the visible crown surfaces with staggered short bands. The peak stays at 34.55 BB.
block('inner hair cap',(-3.15,31.43,-2.61),(3.16,32.98,2.75),'deep')
block('forehead hairline backing',(-2.94,31.72,-3.105),(2.94,32.54,-2.55),'deep')
block('upper hair tier',(-2.63,32.60,-2.17),(2.57,33.48,2.32),'hair')
block('left raised hair run',(-2.43,33.31,-1.67),(-.53,34.22,2.00),'hair')
block('right raised hair run',(.49,33.32,-1.60),(2.42,34.09,2.03),'hair')
block('single crest tier',(-.69,33.81,-1.21),(.68,34.55,1.88),'top')
block('pushed crest ridge',(-.69,33.38,-2.55),(.69,34.20,-1.49),'top',(7,0,0))
for i,(x,y,z) in enumerate(((-2.74,31.91,-3.135),(-1.76,32.18,-3.18),(-.71,32.41,-3.204),
                            (.34,32.43,-3.205),(1.38,32.25,-3.18),(2.39,32.04,-3.135))):
    block(f'front crown short lock {i+1}',(x,y,z),(x+1.15,y+.83,-2.02),('hair','top')[i%2])
for i,(x,y,z) in enumerate(((-2.38,32.19,2.86),(-1.51,32.44,3.00),(-.60,32.50,3.08),
                            (.35,32.46,3.04),(1.24,32.31,2.95),(2.01,32.07,2.81))):
    block(f'rear crown short lock {i+1}',(x,y,2.12),(x+.98,y+.82,z),('top','hair')[i%2])
pair('crown high side lock',(1.69,32.98,-1.40),(2.89,33.73,1.79),'top',(3,0,-6))
# The raised knot overlies two outward tilted cloth ends, each with a folded return.
block('rear cloth knot',(-.67,30.60,3.38),(.67,31.68,4.16),'fold',(-4,0,0))
block('knot raised diagonal',(-.50,30.70,3.88),(.50,31.57,4.38),'band',(-4,0,21))
block('rear left ribbon',(-1.00,28.36,3.67),(-.24,31.02,4.29),'band',(-18,-4,-12))
block('rear right ribbon',(.24,28.51,3.73),(1.02,31.03,4.34),'band',(-21,6,12))
pair('ribbon lower return',(.46,27.92,3.99),(1.21,29.13,4.54),'fold',(-16,4,11))

R.write(module/'model.bbmodel',d)
def call(tool,*args):
    subprocess.run([sys.executable,str(fixture/'tools'/tool),*map(str,args)],cwd=fixture,check=True)
call('lint.py',module)
old=R.read(previous/'assembly/model.bbmodel')
inputs=['body','enm001_head@2','enm001_hair@2','enm001_outfit@3','enm001_shoes']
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
shutil.copytree(module,work/'modules/enm001_hair/2')
R.write(work/'WRAP_PLAN.json',{'base':previous.name,'source_front':'-Z','variants':inputs,'target_size':{
    'blockbench_units':[round(max(e['to'][axis] for e in old['elements'])-min(e['from'][axis] for e in old['elements']),6) for axis in range(3)]},
    'cubes':[{k:e.get(k) for k in ('name','from','to','origin','rotation')} for e in d['elements'] if e['uuid'] in changed]})
