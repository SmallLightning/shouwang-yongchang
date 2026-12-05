"""Append one independent wide idle diagnostic; never alter the eight production-source clips."""
from pathlib import Path
import sys, json, uuid, copy, math, hashlib
import numpy as np
src,dst,record=map(Path,sys.argv[1:]);assert dst.resolve().drive.upper()=="D:"
d=json.loads(src.read_bytes());g={x['name']:x for x in d['groups']}
anim=next(x for x in d['animations'] if x['name']=='Idle')
assert not any(a['name']=='ModerateIdleDraft' for a in d['animations'])
assert set(a['name'] for a in anim['animators'].values())=={'Chest','Head'}
new=copy.deepcopy(anim);new['name']='ModerateIdleDraft'
def uid(k):return str(uuid.uuid5(uuid.NAMESPACE_URL,'yongchang:sol003:moderate-idle-v03:'+k))
new['uuid']=uid('clip')
for a in new['animators'].values():
 for k in a['keyframes']:k['uuid']=uid(k['uuid'])
def rot(v):
 x,y,z=np.radians(v);cx,cy,cz=np.cos((x,y,z));sx,sy,sz=np.sin((x,y,z))
 return np.array([[cz*cy,cz*sy*sx-sz*cx,cz*sy*cx+sz*sx],
                  [sz*cy,sz*sy*sx+cz*cx,sz*sy*cx-cz*sx],[-sy,cy*sx,cy*cx]])
def euler(m):
 return np.degrees([math.atan2(m[2,1],m[2,2]),math.asin(-m[2,0]),math.atan2(m[1,0],m[0,0])])
def add(name,channel,vec):
 keys=[]
 for t in (0,1):
  keys.append(dict(channel=channel,data_points=[dict(zip('xyz',[f'{a:.10g}' for a in vec]))],uuid=uid(name+str(t)),time=t,color=-1,interpolation='linear'))
 new['animators'][g[name]['uuid']]=dict(name=name,type='bone',rotation_global=False,quaternion_interpolation=False,keyframes=keys)
plan={}; drops=[]
for side,sign in [('L',-1),('R',1)]:
 thigh,shin,foot=[prefix+side for prefix in ('Thigh','Shin','Foot')]
 orig=[np.asarray(g[n]['origin']) for n in (thigh,shin,foot)]
 th=np.array([10.,0.,7.*sign]);sn=np.array([-22.,0.,6.4*sign])
 r1=rot(th);r2=r1@rot(sn);ft=euler(r2.T)
 pose=orig[0]+r1@(orig[1]-orig[0])+r2@(orig[2]-orig[1])
 drops.append(float(orig[2][1]-pose[1]))
 for n,angles in ((thigh,th),(shin,sn),(foot,ft)):
  add(n,'rotation',angles)
  plan[n]=[float(v) for v in angles]
 assert np.allclose(r2@rot(ft),np.eye(3),atol=1e-10)
assert abs(drops[0]-drops[1])<1e-9
plan['Hips']=[0,drops[0],0];add('Hips','position',plan['Hips'])
d['animations'].append(new);dst.parent.mkdir(parents=True,exist_ok=True)
dst.write_text(json.dumps(d,ensure_ascii=False,separators=(',',':'))+'\n',encoding='utf8')
record.write_text(json.dumps(dict(clip='ModerateIdleDraft',base_clip='Idle',fixed_lower_body=plan,source_sha256=hashlib.sha256(src.read_bytes()).hexdigest(),destination_sha256=hashlib.sha256(dst.read_bytes()).hexdigest(),scope='Screen-art standing diagnostic on existing R1 body; never default or mass/collision calibration.'),indent=2)+'\n',encoding='utf8')
