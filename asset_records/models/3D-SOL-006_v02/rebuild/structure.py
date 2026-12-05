from pathlib import Path
import numpy as np
import hashlib,json,runpy,sys
repo,b,out=map(Path,sys.argv[1:4]);pairs=[(side,Path(p)) for side,p in zip(('L','R'),sys.argv[4:])]
tools=runpy.run_path(str(repo/'asset_records/models/3D-ENM-004_v01/appearance-v14-review/fit-coat-motion.py'));read,A=tools['glb'],tools['accessor']
digest=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
def tracks(d,raw):
 data={}
 for clip in d['animations']:
  ts=data[clip['name']]={}
  for channel in clip['channels']:
   s=clip['samplers'][channel['sampler']];c=channel['target']
   t,v=[A(d,raw,s[k]) for k in ('input','output')]
   ts[d['nodes'][c['node']]['name']+'/'+c['path']]=(t,v)
 return data
base,bb=read(b/'assembly/character.glb');base_source=json.loads((b/'assembly/model.bbmodel').read_bytes())
base_curves=tracks(base,bb);bs=base['skins'][0];base_joint_names=[base['nodes'][j]['name'] for j in bs['joints']]
check={}
for side,root in pairs:
 d,g=read(root/'assembly/character.glb');s=d['skins'][0];curve=tracks(d,g)
 src=json.loads((root/'assembly/model.bbmodel').read_bytes());assert src['elements'][:-1]==base_source['elements'] and src['animations'][:7]==base_source['animations']
 assert [d['nodes'][j]['name'] for j in s['joints']]==base_joint_names and np.array_equal(A(d,g,s['inverseBindMatrices']),A(base,bb,bs['inverseBindMatrices']))
 comparison={}
 for clip,ts in base_curves.items():
  assert set(curve[clip])==set(ts)
  for k,(a,v) in ts.items():
   z,y=curve[clip][k];np.testing.assert_allclose(a,z,rtol=0,atol=1e-7)
   if k.endswith('/rotation'):
    sign=np.where((v*y).sum(1,keepdims=True)>0,1,-1)
    np.testing.assert_allclose(v,y*sign,rtol=0,atol=5e-7)
   else:np.testing.assert_allclose(v,y,rtol=0,atol=5e-7)
  comparison[clip]=len(ts)
 deferred={}
 for key,(ts,vs) in base_curves['Walk'].items():
  if not key.startswith(('Thigh','Shin','Skirt','Foot')):continue
  at,val=curve['SupportArmSlowWalkDraft'][key]
  np.testing.assert_allclose(at,ts*1.64,rtol=1e-6,atol=1e-7)
  if key.endswith('/rotation'):
   val*=np.where((vs*val).sum(1,keepdims=True)>0,1,-1)
  np.testing.assert_allclose(val,vs,rtol=0,atol=5e-7);deferred[key]=len(ts)
 p,=d['meshes'][0]['primitives'];weights=A(d,g,p['attributes']['WEIGHTS_0'])
 assert len(d['images'])==1 and len(d['meshes'])==1 and np.allclose(weights.sum(1),1)
 check[side]=dict(packed_sha256=digest(root/'assembly/character.glb'),editable_sha256=digest(root/'assembly/model.bbmodel'),unchanged_joints=len(s['joints']),preserved_animation_channels=comparison,slow_walk_scaled_lower_channels=deferred,vertex_count=len(weights),triangles=d['accessors'][p['indices']]['count']//3)
out.write_text(json.dumps(check,indent=2),encoding='utf8')
