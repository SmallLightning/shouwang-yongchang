from pathlib import Path
import copy, json, shutil, subprocess, sys, uuid
import numpy as np
repo, output=map(Path,sys.argv[1:3])
assert output.resolve().drive.upper()=='D:' and not (output/'fixture').exists()
assets=repo/'asset_records'; models=assets/'models'; standard=assets/'standards/ASSET-BASE-001-R1'; base=models/'3D-SOL-003_v05'; fixture=output/'fixture'
fixture.mkdir(parents=True)
def tree(a,b):shutil.copytree(a,b,dirs_exist_ok=True)
for t in ('tools','templates','modules/body'):tree(standard/t,fixture/t)
for v in ('01','03','04','05'):tree(models/('3D-SOL-003_v'+v)/'modules',fixture/'modules')
old=fixture/'modules/sol003_hair/1'; module=fixture/'modules/sol003_hair/2';tree(old,module)
sys.path.insert(0,str(fixture/'tools'));import library as R
meta=R.read(module/'module.json');meta['version']='2';R.write(module/'module.json',meta)
d=R.read(module/'model.bbmodel');lookup={e['name']:e for e in d['elements']};old_parts=copy.deepcopy(lookup);_,groups,_,own=R.index(d)
palette={'shadow':'temple hair L','middle':'inner hair cap','warm':'rear crown facet','cloth':'cloth band across brow','cloth shade':'cloth band across nape'}
group=groups[own[lookup['inner hair cap']['uuid']]]
def cuboid(name,low,high,shade=None,rotation=(0,0,0)):
 if isinstance(shade,str):faces=old_parts[palette[shade]]['faces']
 else:faces=None
 if name in lookup:
  e=lookup[name]
 else:
  e=copy.deepcopy(old_parts['inner hair cap']);e['name']=name;e['uuid']=str(uuid.uuid5(uuid.NAMESPACE_URL,'yongchang/sol003/hair/2/'+name));group['children'].append(e['uuid']);d['elements'].append(e)
 e['from']=list(low);e['to']=list(high);e['origin']=[round((x+y)/2,6) for x,y in zip(low,high)];e['rotation']=list(rotation)
 if faces:e['faces']=copy.deepcopy(faces)
 return e
def mirror(name,lo,hi,shade,tilt=(0,0,0)):
 for side,sign in [('R',1),('L',-1)]:
  a,b=sorted([lo[0]*sign,hi[0]*sign]);cuboid(name+' '+side,(a,*lo[1:]),(b,*hi[1:]),shade,(tilt[0],sign*tilt[1],sign*tilt[2]))
# Sub-forms share the parent hair bone. Keep the skull covered at the forehead and crown.
cuboid('inner hair cap',(-3.50,31.50,-2.92),(3.59,33.04,2.80),'middle')
cuboid('upper hair tier',(-2.88,32.38,-1.98),(2.82,33.70,2.45),'middle',(0,0,1))
cuboid('single crest tier',(-1.52,33.10,-1.57),(1.59,33.94,2.06),'middle',(-1,0,0))
cuboid('left raised hair run',(-2.68,32.94,-1.57),(-1.18,33.79,2.17),'middle',(-6,-6,8))
cuboid('right raised hair run',(1.12,32.95,-1.53),(2.64,33.80,2.20),'middle',(-6,6,-7))
# Low layered nape, leaving a visibly separate ear and brow.
cuboid('rear crown mass',(-3.18,29.17,2.24),(3.18,32.64,3.04),'middle')
cuboid('rear crown facet',(-2.52,30.82,2.85),(2.53,33.04,3.42),'middle',(-8,0,0))
cuboid('lower nape',(-2.22,27.47,2.43),(2.24,30.31,3.23),'shadow',(-5,0,0))
mirror('temple hair',(3.43,28.70,-1.13),(3.88,32.36,2.45),'shadow')
mirror('ear side edge',(3.38,29.79,-2.70),(4.01,31.94,-1.04),'middle',(1,1,-4))
mirror('tidy side lock',(3.00,27.98,-3.08),(3.51,31.06,-2.56),'shadow',(3,-2,4))
mirror('secondary short temple lock',(2.65,28.69,-3.18),(3.01,30.74,-2.81),'middle',(2,0,4))
mirror('ear cap facet',(3.48,29.61,-1.70),(4.02,30.90,-.52),'middle',(-4,3,-7))
mirror('nape flank facet',(2.60,28.99,2.35),(3.49,30.67,3.08),'shadow',(-5,7,-3))
mirror('nape middle facet',(1.65,27.84,2.46),(2.72,30.44,3.33),'middle',(-8,5,6))
# Swept locks curve from behind the upper edge of the brow band toward the bun.
mirror('crown outer sweep',(2.55,32.05,-2.31),(3.26,32.88,1.63),'middle',(-9,10,8))
mirror('crown mid sweep',(1.57,32.54,-2.40),(2.48,33.42,1.74),'warm',(-12,5,5))
mirror('crown inner sweep',(.66,32.70,-2.25),(1.50,33.63,1.75),'middle',(-14,-1,-5))
cuboid('front hairline foundation',(-3.31,31.40,-3.234),(3.30,32.30,-2.69),'middle')
mirror('front hairline sweep',(2.48,31.48,-3.239),(3.60,32.27,-2.70),'shadow',(0,6,6))
mirror('fringe root over temples',(2.72,30.28,-3.291),(3.44,31.14,-2.56),'middle',(4,0,6))
mirror('nape tapered bottom',(.35,26.87,2.37),(1.65,28.66,3.02),'shadow',(-3,0,5))
mirror('nape back corner',(2.35,28.08,2.36),(3.16,29.90,3.11),'shadow',(-5,9,-3))
mirror('temple crown join',(3.42,31.54,-2.95),(3.65,32.22,-.56),'middle',(-3,0,2))
mirror('rear side crown join',(3.14,30.42,2.10),(3.61,32.18,2.78),'shadow',(-2,6,-3))
cuboid('nape central low lock',(-.44,26.76,2.46),(.47,28.71,3.15),'middle',(-4,-4,-1))
cuboid('central swept fringe',(-.43,31.58,-3.29),(.40,33.08,-2.52),'shadow',(-12,-3,4))
cuboid('crown central sweep',(-.47,32.96,-2.48),(.56,33.84,1.64),'middle',(-12,-2,3))
# A higher compact knot at the rear, with four offset edges and a shallow fastening.
cuboid('knot root',(-1.22,32.98,1.30),(1.22,34.05,3.57),'shadow',(-7,0,0))
cuboid('short top hair knot',(-1.48,33.66,1.69),(1.53,34.97,3.93),'middle',(-5,-4,0))
cuboid('hair knot upper tier',(-1.01,34.62,2.10),(1.03,35.46,3.55),'middle',(1,-4,1))
mirror('knot side coil',(1.09,33.71,2.30),(1.82,34.83,3.53),'shadow',(-5,-6,-10))
mirror('knot rear fold',(.37,33.64,3.27),(1.29,34.82,4.16),'middle',(-7,6,4))
cuboid('knot rear crest',(-.64,34.56,3.14),(.58,35.32,3.90),'warm',(3,4,-7))
cuboid('knot narrow fastening',(-.66,33.51,1.44),(.70,33.90,1.98),'cloth shade',(-6,0,-4))
# Head cloth follows four faces. Dark central lock can interrupt its top edge while the lower strip continues.
cuboid('cloth band across brow',(-3.68,31.03,-3.39),(3.68,31.74,-2.87),'cloth')
cuboid('cloth band across nape',(-3.50,30.93,3.12),(3.51,31.64,3.65),'cloth')
cuboid('side band left',(-3.89,30.92,-2.70),(-3.44,31.64,3.03),'cloth',(1,0,0))
cuboid('side band right',(3.44,30.93,-2.70),(3.89,31.65,3.03),'cloth',(.8,0,0))
mirror('band front wrap bevel',(3.34,31.00,-3.39),(3.87,31.77,-2.32),'cloth',(0,-24,0))
mirror('band rear wrap bevel',(3.27,30.91,2.52),(3.84,31.66,3.63),'cloth shade',(0,22,0))
cuboid('rear cloth knot',(-.72,30.66,3.53),(.71,31.73,4.14),'cloth',(-5,0,0))
cuboid('rear left ribbon',(-1.10,28.85,3.51),(-.24,31.27,4.14),'cloth',(-10,-5,-14))
cuboid('rear right ribbon',(.23,28.96,3.54),(1.06,31.31,4.15),'cloth shade',(-11,6,14))
cuboid('left ribbon turn',(-1.31,27.96,3.71),(-.44,29.48,4.23),'cloth',(0,-4,-8))
cuboid('right ribbon turn',(.43,28.13,3.72),(1.28,29.55,4.22),'cloth',(1,5,9))
R.write(module/'model.bbmodel',d)
def invoke(*cmd):subprocess.run([sys.executable,*map(str,cmd)],cwd=fixture,check=True)
invoke(fixture/'tools/lint.py',module)
src=R.read(base/'assembly/model.bbmodel');pack=R.read(base/'assembly/packing.json');keys=['sol003_hair@2' if k=='sol003_hair' else k for k in pack['inputs']]
assert keys!=pack['inputs']
invoke(fixture/'tools/build.py','--name',src['name'],'--modules',*keys)
out=fixture/'assembled'/src['name'];e=R.read(out/'model.bbmodel');assert e['groups']==src['groups'];assert src['animations'][:len(e['animations'])]==e['animations'];e['animations']=src['animations'];R.write(out/'model.bbmodel',e)
assert R.sha(out/'atlas.png')==R.sha(base/'assembly/atlas.png')
a={v['uuid']:v for v in src['elements']};b={v['uuid']:v for v in e['elements']};assert a.keys()<=b.keys()
hair_ids={x['uuid'] for x in d['elements']};assert {i for i in b if a.get(i)!=b[i]}<=hair_ids
tree(out,output/'assembly');tree(module,output/'modules/sol003_hair/2')
R.write(output/'HAIR_PLAN.json',dict(reference=str(models/'3D-SOL-003_v01/REFERENCE_DETAIL_HEAD_HAIR_DRAFT_v01.png'),original_r1_body_height=33.585,front='-Z',parts=[{f:x[f] for f in ('name','from','to','rotation','origin')} for x in d['elements']],old_count=len(old_parts),new_count=len(d['elements'])))
