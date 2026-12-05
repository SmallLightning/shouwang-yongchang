"""Audit R1 skin occupancy, contact plane, and stance channels on actual decoded GLBs."""
from pathlib import Path
import sys,json,struct,hashlib,io
from PIL import Image
import numpy as np
before,after,record=map(Path,sys.argv[1:]);scale=16
def read(path):
 b=path.read_bytes();n=struct.unpack_from('<I',b,12)[0];return json.loads(b[20:20+n]),b[28+n:]
def accessor(d,b,i):
 a=d['accessors'][i];v=d['bufferViews'][a['bufferView']];dt=np.dtype({5126:'<f4',5123:'<u2',5121:'u1',5125:'<u4'}[a['componentType']]);k={'SCALAR':1,'VEC2':2,'VEC3':3,'VEC4':4,'MAT4':16}[a['type']]
 return np.ndarray((a['count'],k),dtype=dt,buffer=b,offset=v.get('byteOffset',0)+a.get('byteOffset',0),strides=(v.get('byteStride',k*dt.itemsize),dt.itemsize))
def tracks(d,b):
 return {anim['name']:{(d['nodes'][c['target']['node']]['name'],c['target']['path']):(s['interpolation'],accessor(d,b,s['input']),accessor(d,b,s['output'])) for c in anim['channels'] for s in [anim['samplers'][c['sampler']]]} for anim in d['animations']}
def equals(t,s):
 return t[0]==s[0] and all(np.array_equal(t[k],s[k]) for k in [1,2])
def normq(q):
 x,y,z,w=q/np.linalg.norm(q)
 return np.array([[1-2*(y*y+z*z),2*(x*y-z*w),2*(x*z+y*w)],[2*(x*y+z*w),1-2*(x*x+z*z),2*(y*z-x*w)],[2*(x*z-y*w),2*(y*z+x*w),1-2*(x*x+y*y)]])
def sample(path,t):
 _,times,val=path;a=times.ravel()
 if t<=a[0]:return val[0].astype(float)
 if t>=a[-1]:return val[-1].astype(float)
 i=int(np.searchsorted(a,t)-1);r=(t-a[i])/(a[i+1]-a[i]);left,right=val[i].astype(float),val[i+1].astype(float)
 if val.shape[1]!=4:return left*(1-r)+right*r
 dot=float(left@right)
 if dot<0:dot=-dot;right=-right
 if dot>.9995:return (left*(1-r)+right*r)/np.linalg.norm(left*(1-r)+right*r)
 theta=np.arccos(dot);return (left*np.sin((1-r)*theta)+right*np.sin(r*theta))/np.sin(theta)
def pic(g,blob):
 v=g['bufferViews'][g['images'][0]['bufferView']];off=v['byteOffset'];im=Image.open(io.BytesIO(blob[off:off+v['byteLength']]));return np.array(im.convert('RGBA'))
a,x=read(before);d,b=read(after)
assert a['nodes']==d['nodes'] and a['skins']==d['skins'] and a['materials']==d['materials']
assert np.array_equal(pic(a,x),pic(d,b))
p,q=a['meshes'][0]['primitives'][0],d['meshes'][0]['primitives'][0]
for key in p['attributes']:
 assert np.array_equal(accessor(a,x,p['attributes'][key]),accessor(d,b,q['attributes'][key]))
assert np.array_equal(accessor(a,x,p['indices']),accessor(d,b,q['indices']))
source,edit=tracks(a,x),tracks(d,b)
assert len(source)==8 and set(edit)==(set(source)|{'ModerateIdleDraft'})
for name,tr in source.items():
 assert tr.keys()==edit[name].keys() and all(equals(v,edit[name][k]) for k,v in tr.items())
wide='ModerateIdleDraft';idle='Idle'
assert all(equals(v,edit[wide][k]) for k,v in edit[idle].items())
extra=set(edit[wide])-set(edit[idle]);assert extra=={('Hips','translation')}|{(part+side,'rotation') for side in ('L','R') for part in ('Thigh','Shin','Foot')}
assert all(np.allclose(edit[wide][k][2],edit[wide][k][2][0],atol=1e-8) for k in extra)
skin=d['skins'][0];jj=skin['joints'];jmap={d['nodes'][i]['name']:k for k,i in enumerate(jj)};P=accessor(d,b,q['attributes']['POSITION']);J=accessor(d,b,q['attributes']['JOINTS_0'])[:,0]
assert np.allclose(accessor(d,b,q['attributes']['WEIGHTS_0'])[:,0],1)
ib=accessor(d,b,skin['inverseBindMatrices']).reshape(-1,4,4).transpose(0,2,1).astype(float)
parents={c:i for i,n in enumerate(d['nodes']) for c in n.get('children',[])};t=.30775797
def points(action):
 ch=edit[action];world={}
 def mat(i):
  if i in world:return world[i]
  n=d['nodes'][i];j=n['name']
  def at(key,default):
   c=ch.get((j,key));return sample(c,t) if c else np.array(n.get(key,default))
  m=np.eye(4);m[:3,:3]=normq(at('rotation',[0,0,0,1]))@np.diag(at('scale',[1,1,1]));m[:3,3]=at('translation',[0,0,0])
  world[i]=(mat(parents[i]) if i in parents else np.eye(4))@m;return world[i]
 mats=np.array([mat(i) for i in jj]);Q=np.einsum('nij,nj->ni',(mats@ib)[J],np.c_[P,np.ones(len(P))])[:,:3]*scale
 return Q,mats
def xzarea(pts):
 pts=sorted(set(map(tuple,np.round(pts,6))))
 def cross(o,a,b):return (a[0]-o[0])*(b[1]-o[1])-(a[1]-o[1])*(b[0]-o[0])
 lo=[];hi=[]
 for pnt in pts:
  while len(lo)>=2 and cross(lo[-2],lo[-1],pnt)<=0:lo.pop()
  lo.append(pnt)
 for pnt in reversed(pts):
  while len(hi)>=2 and cross(hi[-2],hi[-1],pnt)<=0:hi.pop()
  hi.append(pnt)
 hull=lo[:-1]+hi[:-1];area=.5*abs(sum(o[0]*n[1]-o[1]*n[0] for o,n in zip(hull,hull[1:]+hull[:1])))
 return area,len(hull)
def audit(action):
 pts,m=points(action);out={};feet=[];bottom=[]
 for side in ('L','R'):
  mask=J==jmap['Foot'+side];rest_y=P[mask,1];floor=np.abs(rest_y-np.min(rest_y))<1e-6
  corners=pts[mask][floor];area,count=xzarea(corners[:,[0,2]])
  assert len(corners)>=4 and area>10 and abs(corners[:,1]).max()<1e-5 and np.max(np.abs(m[jmap['Foot'+side],:3,:3]-np.eye(3)))<1e-6
  out['shoe_'+side]=dict(bottom_lowest_y_BB=corners[:,1].min().item(),sole_interval_x_BB=[float(corners[:,0].min()),float(corners[:,0].max())],bottom_highest_y_BB=corners[:,1].max().item(),distinct_support_corners=count,convex_sole_contact_area_BB2=area,filtered_bottom_vertex_count=len(corners))
  feet.append(m[jmap['Foot'+side],:3,3]*scale);bottom.extend(corners)
 bot=np.array(bottom);xmin,xmax=bot[:,0].min(),bot[:,0].max();lx=out['shoe_L']['sole_interval_x_BB'];rx=out['shoe_R']['sole_interval_x_BB'];out['sole_inner_x_gap_BB']=rx[0]-lx[1];out['sole_inner_x_gap_fraction_of_height']=(rx[0]-lx[1])/(pts[:,1].max()-pts[:,1].min())
 out.update(foot_joint_distance_x_BB=float(abs(feet[1][0]-feet[0][0])),outer_sole_span_x_BB=float(xmax-xmin),pose_height_BB=float(pts[:,1].max()-pts[:,1].min()),outer_sole_span_fraction_of_pose_height=float((xmax-xmin)/(pts[:,1].max()-pts[:,1].min())),hips_y_BB=float(m[jmap['Hips'],1,3]*scale),min_all_vertices_y_BB=float(pts[:,1].min()))
 return out
stats={k:audit(k) for k in [idle,wide]}
assert stats[wide]['outer_sole_span_x_BB']>stats[idle]['outer_sole_span_x_BB']+3
out=dict(source_sha256=hashlib.sha256(before.read_bytes()).hexdigest(),diagnostic_sha256=hashlib.sha256(after.read_bytes()).hexdigest(),time=t,unit='BB; GLB native units times 16. Endpoints of six lower rotations and Hips offset are constant for entire clip.',source_mesh_vertices=len(P),unchanged_standard_and_diagnostic_source_clips=list(source),unchanged_source_animation_tracks=sum(map(len,source.values())),additional_wide_clip_tracks=len(edit[wide]),idle_tracks_retained_in_wide=[list(k) for k in edit[idle]],preserved_skin_attributes=True,preserved_skeleton_and_bind=True,preserved_texture_rgba=True,measurements=stats,scope='foot-joint distance, support polygon and visual hip height; no physical mass, gameplay clearance, official footprint or locomotion state verified')
record.write_text(json.dumps(out,indent=2)+'\n',encoding='utf8');print(json.dumps(stats))
