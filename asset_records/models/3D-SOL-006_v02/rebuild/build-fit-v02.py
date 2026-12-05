"""Fit the original fictional short sleeve cloth onto an existing R1 assembly.
Use: build-fit.py REPO OUTPUT L|R [bare]"""
import base64,copy,hashlib,io,json,math,sys,uuid
from pathlib import Path
import numpy as np
from PIL import Image
repo,out=map(Path,sys.argv[1:3]);side=sys.argv[3];bare=len(sys.argv)>4 and sys.argv[4]=='bare'
assert out.resolve().drive.upper()=='D:' and not out.exists() and side in ('L','R')
role=repo/'asset_records/models/3D-SOL-002_v01';cloth=repo/'asset_records/models/3D-SOL-006_v01';out.mkdir(parents=True)
def load(p):return json.loads(p.read_bytes())
def save(p,o):p.write_text(json.dumps(o,ensure_ascii=False,separators=(',',':'))+'\n',encoding='utf8')
def uid(s):return str(uuid.uuid5(uuid.NAMESPACE_URL,'yongchang/sol006/full-fit-v02/'+s))
sy={'L':-1,'R':1};handbone='Forearm'+side
d=load(role/'assembly/model.bbmodel');base=copy.deepcopy(d);p=load(role/'assembly/packing.json');wrap=load(cloth/'components/arm_wrap_folded.bbmodel')
g={q['name']:q for q in d['groups']};nodes={}
def index(t):
 nodes[t['uuid']]=t
 for q in t['children']:
  if isinstance(q,dict):index(q)
index(d['outliner'][0])
def q(v):return [round(float(k),7) for k in v]
def normalize(v):return v/np.linalg.norm(v)
def convert(a,b):
 a,b=normalize(a),normalize(b);v=np.cross(a,b);c=a@b
 x,y,z=v;skew=np.array([[0,-z,y],[z,0,-x],[-y,x,0]])
 return np.eye(3)+skew+skew@skew/(1+c)
def euler(r):
 return q(np.degrees([np.arctan2(r[2,1],r[2,2]),np.arcsin(-r[2,0]),np.arctan2(r[1,0],r[0,0])]))
with_wrap=[]
for s in ('L','R'):
 sign=sy[s];injured=s==side
 a,b,c=(np.array(g[n+s]['origin']) for n in ('UpperArm','Forearm','Hand'))
 v0=b-a;v1=c-b
 upper=convert(v0,np.array([-.26*sign,-3.90,-3.57 if injured else -3.61]))
 lower=convert(v1,np.array([-3.17*sign,-1.88,-2.21] if injured else [-3.66*sign,1.00,-1.73]))
 common={'side':s,'shoulder':q(a),'target_elbow':q(a+upper@v0),'target_wrist':q(a+upper@v0+lower@v1),'channels':{'UpperArm'+s:euler(upper),'Forearm'+s:euler(upper.T@lower)}}
 with_wrap.append(common)
pose={n:v for r in with_wrap for n,v in r['channels'].items()}
def clip(name,parent,dur,iswalk):
 old=next(a for a in d['animations'] if a['name']==parent)
 n=copy.deepcopy(old);n.update(name=name,uuid=uid(side+name),length=dur)
 if iswalk:
  n['animators']={key:anim for key,anim in n['animators'].items() if anim['name'] not in pose}
 for stream in n['animators'].values():
  for frame in stream['keyframes']:
   frame['uuid']=uid(side+name+frame['uuid']);frame['time']*=dur/old['length']
 for bone,p0 in pose.items():
  frames=[]
  for i,(t,k) in enumerate([(0,1.0),(.25,.98),(.5,1.0),(.75,1.02),(1,1.0)]):
   frames.append(dict(uuid=uid(side+name+bone+str(i)),time=t*dur,channel='rotation',interpolation='linear',data_points=[dict(zip('xyz',[str(round(v*k,7)) for v in p0]))]))
  n['animators'][g[bone]['uuid']]=dict(name=bone,type='bone',rotation_global=False,quaternion_interpolation=False,keyframes=frames)
 return n
d['animations'] += [clip('SupportArmDraft','Idle',1.30,False),clip('SupportArmSlowWalkDraft','Walk',1.64,True)]
patch=(151,4,215,68);atlas=Image.open(role/'assembly/atlas.png').convert('RGBA')
assert atlas.crop(patch).getcolors(500)==[(4096,(0,0,0,255))]
outsub=out/'assembly';outsub.mkdir()
angles=[];bounds={}
if not bare:
 e=copy.deepcopy(wrap['elements'][0]);e['uuid']=uid(side+'strip');e['name']='SOL006 removable cloth '+side
 cuff=next(c for c in d['elements'] if c['name']=='simple dark wrist wrap '+side);rot=euler(np.eye(3))
 lo,hi=map(np.array,(cuff['from'],cuff['to']));mid=(lo+hi)*.5
 # Absolute points follow the old sleeve block's 3-degree rotation around its declared pivot.
 o=np.array(cuff['origin']);t=math.radians(cuff['rotation'][2]);rz=np.array([[math.cos(t),-math.sin(t),0],[math.sin(t),math.cos(t),0],[0,0,1]])
 A=(hi[0]-lo[0])*.5;Z=(hi[2]-lo[2])*.5
 for k,v in e['vertices'].items():
  x,y,z=v;theta=math.atan2(z,x);v1=np.array([math.cos(theta),math.sin(theta)])
  if side=='L':v1[0]*=-1
  rr=max(abs(v1[0])/A,abs(v1[1])/Z);px,pz=v1/rr
  # Add the existing strip thickness radially instead of inflating the entire sleeve circumference.
  thickness=(math.hypot(x,z)-1.155)
  xy=[mid[0]+px+v1[0]*thickness,15.11+y*.94,mid[2]+pz+v1[1]*thickness]
  e['vertices'][k]=q(o+rz@(np.array(xy)-o))
 for face in e['faces'].values():
  if side=='L':face['vertices'].reverse()
  for uv in face['uv'].values():uv[0]+=patch[0];uv[1]+=patch[1]
 e['origin']=[0,0,0];e['rotation']=rot
 nid=uid('group-'+side)
 gn=copy.deepcopy(g[handbone]);gn.update(name='sol006_fit~cloth~'+handbone,uuid=nid,origin=g[handbone]['origin'][:],rotation=[0,0,0]);gn.pop('children',None);d['groups'].append(gn)
 nodes[g[handbone]['uuid']]['children'].append({'uuid':nid,'children':[e['uuid']]})
 d['elements'].append(e)
 im=Image.open(io.BytesIO(base64.b64decode(wrap['textures'][0]['source'].split(',')[1]))).convert('RGBA')
 assert im.size==(64,64) and im.getchannel('A').getextrema()==(255,255)
 atlas.paste(im,(patch[0],patch[1]))
 data=io.BytesIO();atlas.save(data,format='PNG');d['textures'][0]['source']='data:image/png;base64,'+base64.b64encode(data.getvalue()).decode()
 p['local_component_fit']={'requested_by':'3D-SOL-006','atlas_patch_xyxy':patch,'forearm':handbone,'temporary_mounted_model':True,'note':'Local mesh-fit trial after R1 assembly. Approved module slot TBD.'}
 v=np.array(list(e['vertices'].values()));bounds=dict(min=q(v.min(0)),max=q(v.max(0)),faces=len(e['faces']),vertices=len(v))
assert d['animations'][:len(base['animations'])]==base['animations'] and d['elements'][:len(base['elements'])]==base['elements']
save(outsub/'model.bbmodel',d);save(outsub/'packing.json',p);atlas.save(outsub/'atlas.png')
save(out/'FIT_PLAN.json',dict(body='3D-SOL-002_v01',body_scale_BB=33.585,side=side,note='Game appearance trial using existing cuff, matte fictional cloth. Original side and project slot undecided.',with_wrap=not bare,mesh=bounds,pose=with_wrap,fixture_clips=['SupportArmDraft','SupportArmSlowWalkDraft']))
