"""Fit the original decorative R1 shoulder strip to a stock actor.
Usage: build-shoulder.py REPO OUT 002|003 L|R attached|tab"""
import base64,copy,io,json,math,sys,uuid
from pathlib import Path
import numpy as np
from PIL import Image
repo,out=map(Path,sys.argv[1:3]);kind,side,variant=sys.argv[3:]
assert out.resolve().drive.upper()=='D:' and not out.exists() and kind in ('002','003') and side in ('L','R') and variant in ('attached','tab')
models=repo/'asset_records/models';base=models/('3D-SOL-002_v01' if kind=='002' else '3D-SOL-003_v08');refs=models/'3D-SOL-004_v01'
def load(p):return json.loads(p.read_bytes())
def save(p,d):p.write_text(json.dumps(d,ensure_ascii=False,separators=(',',':'))+'\n',encoding='utf-8')
def uid(n):return str(uuid.uuid5(uuid.NAMESPACE_URL,f'yongchang/sol004/shoulder/v02/{kind}/{side}/{n}'))
def q(z):return [round(float(p),8) for p in z]
d=load(base/'assembly/model.bbmodel');before=copy.deepcopy(d);packing=load(base/'assembly/packing.json')
strip=load(refs/'components/shoulder_strap.bbmodel');neutral=load(refs/'previews/neutral_fit.bbmodel')
def image(doc):return Image.open(io.BytesIO(base64.b64decode(doc['textures'][0]['source'].split(',')[1]))).convert('RGBA')
source_atlas=image(strip);other=image(neutral);assert source_atlas.size==other.size and source_atlas.tobytes()==other.tobytes()
assert source_atlas.size==(64,64) and source_atlas.getchannel('A').getextrema()==(255,255)
patch=(151,4,215,68)
atlas=Image.open(base/'assembly/atlas.png').convert('RGBA')
assert atlas.crop(patch).getcolors(1)==[(4096,(0,0,0,255))]
atlas.paste(source_atlas,(patch[0],patch[1]))
buf=io.BytesIO();atlas.save(buf,format='PNG');d['textures'][0]['source']='data:image/png;base64,'+base64.b64encode(buf.getvalue()).decode()
group=next(g for g in d['groups'] if g['name']=='UpperArm'+side)
def tree_find(o):
 if o['uuid']==group['uuid']:return o
 for c in o['children']:
  if isinstance(c,dict):
   z=tree_find(c)
   if z:return z
point=tree_find(d['outliner'][0]);assert point is not None
def add_group(alias):
 g=copy.deepcopy(group);g.update(uuid=uid(alias),name='sol004~'+alias+'~UpperArm'+side);g.pop('children',None);d['groups'].append(g)
 f=dict(uuid=g['uuid'],children=[]);point['children'].append(f);return f
mount=add_group('resting rear seam');full=add_group('removable shoulder strip') if variant=='attached' else None
sgn=1 if side=='R' else -1
partname=('indigo sleeve ' if kind=='002' else 'sleeve shoulder cap ')+side
seat=next(e for e in d['elements'] if e['name']==partname)
assert seat['rotation'][:2]==[0,0]
ang=math.radians(seat['rotation'][2]);rz=np.array([[math.cos(ang),-math.sin(ang),0],[math.sin(ang),math.cos(ang),0],[0,0,1.]])
pivot=np.array(seat['origin'])
seat_y=seat['to'][1]
center=4.62 if kind=='002' else 5.04
width=.57 if kind=='002' else .49
y_gain=.72;z_gain=1.13
z_center=-.065
bottom={}
for x,y,z in strip['elements'][0]['vertices'].values():bottom[x]=min(bottom.get(x,999),y)
u=sorted(bottom);y=[bottom[x] for x in u]
def absolute(z):return pivot+rz@(np.array(z)-pivot)
def transform(x,y0,z):
 return absolute([sgn*(center+width*x),seat_y-.046+y_gain*(y0-np.interp(x,u,y)),z_center+z_gain*z])
def offset_uv(e):
 for f in e['faces'].values():
  if isinstance(f['uv'],dict):
   for uv in f['uv'].values():uv[0]+=patch[0];uv[1]+=patch[1]
  else:f['uv']=[v+patch[i%2] for i,v in enumerate(f['uv'])]
def regular_cube(e,dest,final_center,size,alias):
 mid=absolute(final_center);xyz=np.array(size);e['name']=alias;e['uuid']=uid(alias);e['origin']=q(mid)
 e['from']=q(mid-xyz*.5);e['to']=q(mid+xyz*.5);e['rotation']=seat['rotation'][:]
 offset_uv(e);d['elements'].append(e);dest['children'].append(e['uuid'])
for e in neutral['elements']:
 if not e['name'].startswith('short rear'):continue
 e=copy.deepcopy(e);l,h=np.array(e['from']),np.array(e['to']);mid=(l+h)*.5
 # The small seam stays in precisely the same position when the large strip is removed.
 is_core=e['name']=='short rear cloth seam tab'
 if is_core:
  e['faces']['up']=copy.deepcopy(next(p for p in neutral['elements'] if p['name'].startswith('short rear stitch'))['faces']['up'])
 cy=seat_y+(.020 if is_core else .025)+(mid[1]-2.80)*.34
 regular_cube(e,mount,[sgn*(center-.56+(mid[0]-2.12)*1.03),cy,z_center+.14+(mid[2]-.24)*1.06],(h-l)*[1.03,1.15,1.03],'SOL004 tab '+e['name'])
if full:
 for original in strip['elements']:
  e=copy.deepcopy(original)
  if e['type']=='mesh':
   alias='SOL004 strap '+e['name'];e['name']=alias;e['uuid']=uid(alias)
   e['vertices']={k:q(transform(*v)) for k,v in e['vertices'].items()};e['origin']=[0,0,0];e['rotation']=[0,0,0]
   if side=='L':
    for f in e['faces'].values():f['vertices'].reverse()
   offset_uv(e);d['elements'].append(e);full['children'].append(e['uuid'])
  else:
   l,h=np.array(e['from']),np.array(e['to']);x,yy,z=(l+h)*.5
   regular_cube(e,full,[sgn*(center+width*x),seat_y-.046+y_gain*(yy-np.interp(x,u,y)),z_center+z_gain*z],(h-l)*[width,y_gain,z_gain],'SOL004 strap '+e['name'])
assert d['elements'][:len(before['elements'])]==before['elements'] and d['animations']==before['animations']
packing['local_component_fit']=dict(id='3D-SOL-004',side=side,mode=variant,owner=group['name'],atlas_patch_xyxy=patch,source=base.name,slot='TBD')
final=out/'assembly';final.mkdir(parents=True)
save(final/'model.bbmodel',d);save(final/'packing.json',packing);atlas.save(final/'atlas.png')
save(out/'FIT_PLAN.json',dict(body=base.name,body_height_BB=33.585,side=side,attached=variant=='attached',shoulder_source=partname,seat_plane_local_y=seat_y,strip_center_x=sgn*center,dimensions_scale=[width,y_gain,z_gain],source='3D-SOL-004_v01/components/shoulder_strap.bbmodel',groups=[mount]+([full] if full else []),existing_animations=len(d['animations'])))
