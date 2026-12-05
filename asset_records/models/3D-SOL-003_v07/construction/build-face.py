"""Create a candidate faceted head against the team's own head design sheet.
Uses only the original R1 head palette, fixed skeleton and existing UV swatches."""
import copy, json, shutil, subprocess, sys, uuid
from pathlib import Path
repo, output=map(Path,sys.argv[1:3])
assert output.resolve().drive.upper()=='D:' and not (output/'fixture').exists()
record=repo/'asset_records'; models=record/'models'; std=record/'standards/ASSET-BASE-001-R1'; base=models/'3D-SOL-003_v06'; fixture=output/'fixture'
fixture.mkdir(parents=True)
def tree(a,b):shutil.copytree(a,b,dirs_exist_ok=True)
for n in ('tools','templates','modules/body'):tree(std/n,fixture/n)
for v in ('01','03','04','05','06'):tree(models/('3D-SOL-003_v'+v)/'modules',fixture/'modules')
old=fixture/'modules/sol003_head/1'; mod=fixture/'modules/sol003_head/2';tree(old,mod)
sys.path.insert(0,str(fixture/'tools')); import library as R
info=R.read(mod/'module.json'); info['version']='2';R.write(mod/'module.json',info)
d=R.read(mod/'model.bbmodel'); old_cubes={p['name']:copy.deepcopy(p) for p in d['elements']}; cubes={p['name']:p for p in d['elements']}
_,groups,_,owner=R.index(d);node=groups[owner[cubes['sculpted face']['uuid']]];changed={}
def cube(name,center,size,rot=(0,0,0),color='sculpted face'):
 if name in cubes:el=cubes[name]
 else:
  el=copy.deepcopy(old_cubes['sculpted face']);el['uuid']=str(uuid.uuid5(uuid.NAMESPACE_URL,'yongchang/sol003/head/2/'+name));el['name']=name
  d['elements'].append(el);node['children'].append(el['uuid'])
 el['from']=[round(v-s/2,7) for v,s in zip(center,size)];el['to']=[round(v+s/2,7) for v,s in zip(center,size)]
 el['origin']=list(center);el['rotation']=list(rot)
 el['faces']=copy.deepcopy(old_cubes[color]['faces']);changed[name]=el
def pair(name,c,size,angles=(0,0,0),color='sculpted face',names=None):
 for i,(label,sgn) in enumerate((('L',-1),('R',1))):
  cube(names[i] if names else name+' '+label,(c[0]*sgn,c[1],c[2]),size,(angles[0],angles[1]*sgn,angles[2]*sgn),color)
# Upper skull stays compatible with the tightly seated hair. The central face projects beyond the cheek facets.
cube('sculpted face',(0,30.00,-.02),(6.42,4.40,5.22))
pair('upper temple plane',(3.05,30.13,-.21),(.92,3.70,4.87),(0,-8,-2))
cube('forehead under band',(0,30.86,-2.71),(5.74,1.81,.77))
cube('midface',(0,28.37,-2.55),(5.06,2.97,1.04))
pair('cheekbone plane',(2.65,28.61,-2.03),(1.46,2.18,1.83),(-2,-15,4))
cube('lower cheek',(0,27.12,-.18),(5.34,2.47,5.12))
cube('jaw front plane',(0,26.84,-2.45),(4.73,2.07,.95),(4,0,0))
pair('sloping jaw side',(2.22,26.92,-1.46),(1.08,1.96,2.65),(-2,-9,-20))
cube('chin block',(0,26.00,-.66),(4.13,1.15,3.42),(4,0,0),'lower cheek')
cube('chin plane',(0,25.93,-2.24),(3.88,.83,.84),(6,0,0),'lower cheek')
cube('under chin',(0,25.61,-.23),(3.73,.64,3.31),(1,0,0),'chin block')
# Restore shaped ears while keeping their upper edges within the existing hair clearance.
pair('ear shell',(3.50,27.78,-.17),(.91,1.40,1.19),(5,0,9),'lower cheek',('ear left','ear right'))
pair('ear outer helix',(3.86,27.93,-.03),(.33,.86,.69),(5,0,2),'nose')
pair('ear dark inner bowl',(3.98,27.84,-.07),(.10,.55,.47),(7,0,2),'ear left')
pair('ear forward rim',(3.82,27.79,-.50),(.39,.93,.30),(11,0,5),'sculpted face')
pair('ear lobe',(3.61,27.33,-.14),(.57,.61,.77),(0,0,4),'lower cheek')
# Subtle separate planes of bridge, tip and side. The center of the mouth stays almost level.
cube('nose',(0,28.35,-3.130),(.46,1.39,.49),(-10,0,0),'sculpted face')
cube('nose tip ridge',(0,27.89,-3.269),(.54,.42,.53),(-12,0,0),'nose')
pair('nose wing',(.31,27.78,-3.13),(.28,.30,.45),(-5,-8,0),'lower cheek')
cube('mouth',(0,26.90,-2.996),(1.06,.10,.23),(-5,0,0),'mouth')
pair('mouth edge',(.53,26.875,-2.94),(.19,.10,.27),(-5,-3,-9),'mouth')
cube('lower lip',(0,26.76,-2.936),(.68,.08,.21),(-5,0,0),'sculpted face')
# Place the irises forward of cream eye panels. The brow outer halves rise gently; the lids set the eye contour.
pair('eye light',(1.50,29.03,-3.145),(1.56,.67,.34),(0,-3,6),'eye light L')
pair('iris',(1.49,29.00,-3.332),(.61,.61,.185),(0,-3,0),'iris L')
pair('iris lower crescent',(1.49,28.80,-3.409),(.40,.15,.10),(0,-3,0),'mouth')
pair('iris dark pupil',(1.50,29.06,-3.436),(.29,.38,.11),(0,-3,0),'brow L')
# The highlight should read on the same screen side of each eye under a shared lamp.
for side,sgn in (('L',-1),('R',1)):
 cube('iris glint '+side,(1.49*sgn+.103,29.185,-3.504),(.11,.105,.065),color='eye light L')
pair('upper lid inner',(1.29,29.37,-3.322),(1.16,.126,.19),(0,-4,7),'iris L')
pair('upper lid outer',(2.04,29.40,-3.277),(.48,.17,.16),(0,-7,-12),'brow L')
pair('lower lid edge',(1.63,28.722,-3.199),(1.20,.127,.16),(0,-5,7),'lower cheek')
pair('brow',(1.55,29.91,-3.144),(1.54,.39,.435),(5,-6,11),'brow L')
pair('brow outer slope',(2.23,30.045,-3.040),(.47,.34,.38),(0,-11,-5),'brow L')
R.write(mod/'model.bbmodel',d)
def invoke(*cmd):subprocess.run([sys.executable,*map(str,cmd)],cwd=fixture,check=True)
invoke(fixture/'tools/lint.py',mod)
src=R.read(base/'assembly/model.bbmodel');pack=R.read(base/'assembly/packing.json');keys=['sol003_head@2' if k=='sol003_head' else k for k in pack['inputs']]
assert keys!=pack['inputs']
invoke(fixture/'tools/build.py','--name',src['name'],'--modules',*keys)
out=fixture/'assembled'/src['name'];e=R.read(out/'model.bbmodel');assert e['groups']==src['groups'];assert src['animations'][:len(e['animations'])]==e['animations'];e['animations']=src['animations'];R.write(out/'model.bbmodel',e)
assert R.sha(out/'atlas.png')==R.sha(base/'assembly/atlas.png')
a={v['uuid']:v for v in src['elements']};b={v['uuid']:v for v in e['elements']};assert a.keys()<=b.keys()
head_ids={x['uuid'] for x in d['elements']};assert {i for i in b if a.get(i)!=b[i]}=={x['uuid'] for x in changed.values()}
tree(out,output/'assembly');tree(mod,output/'modules/sol003_head/2')
R.write(output/'FACE_PLAN.json',dict(reference='3D-SOL-003_v01/REFERENCE_DETAIL_HEAD_HAIR_DRAFT_v01.png',body_height_BB=33.585,part_count=len(d['elements']),old_part_count=len(old_cubes),changed=[{k:n[k] for k in ('name','from','to','origin','rotation')} for n in changed.values()]))
