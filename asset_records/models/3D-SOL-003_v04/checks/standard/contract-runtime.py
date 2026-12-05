import sys,json,hashlib,struct
from pathlib import Path
import numpy as np
from PIL import Image
import io
old,new,out=map(Path,sys.argv[1:4]);sha=lambda x:hashlib.sha256(x).hexdigest()
def parse(p):
 b=p.read_bytes();l=struct.unpack_from('<I',b,12)[0];g=json.loads(b[20:20+l]);blob=b[28+l:]
 def acc(a):
  a=g['accessors'][a];v=g['bufferViews'][a['bufferView']];dt=np.dtype({5126:'<f4',5123:'<u2',5125:'<u4',5121:'u1'}[a['componentType']]);k={'SCALAR':1,'VEC3':3,'VEC2':2,'VEC4':4,'MAT4':16}[a['type']];return np.ndarray((a['count'],k),dtype=dt,buffer=blob,offset=v.get('byteOffset',0)+a.get('byteOffset',0),strides=(v.get('byteStride',k*dt.itemsize),dt.itemsize)).copy()
 return g,acc,blob
def runtime(p):
 g,acc,blob=parse(p);sk,=g['skins'];nodes=g['nodes'];trans={n['name']:{k:v for k,v in n.items() if k in ('translation','rotation','scale','matrix')} for n in nodes if 'mesh' not in n};joints=[nodes[i]['name'] for i in sk['joints']];actions={}
 for c in g['animations']:
  items={}
  for t in c['channels']:
   s=c['samplers'][t['sampler']];k=nodes[t['target']['node']]['name']+'/'+t['target']['path'];items[k]=[s.get('interpolation','LINEAR'),sha(acc(s['input']).tobytes()),sha(acc(s['output']).tobytes())]
  actions[c['name']]=sha(json.dumps(items,sort_keys=True).encode())
 im=g['images'][0];v=g['bufferViews'][im['bufferView']];o=v.get('byteOffset',0);tex=Image.open(io.BytesIO(blob[o:o+v['byteLength']])).convert('RGBA')
 return joints,trans,sha(acc(sk['inverseBindMatrices']).tobytes()),actions,sha(tex.tobytes())
def bb(p):
 x=json.loads(p.read_bytes());return x,{e['uuid']:e for e in x['elements']}
a,b=runtime(old/'assembly/character.glb'),runtime(new/'assembly/character.glb')
a1,ea=bb(old/'assembly/model.bbmodel');b1,eb=bb(new/'assembly/model.bbmodel')
oldani={i['name']:i for i in a1['animations']};newani={i['name']:i for i in b1['animations']}
def upp(n):
 return any(t in n.lower() for t in ['sleeve','palm','thumb','wrist','chest','collar','upper arm','forearm','upper shoulder'])
upch=[ea[k]['name'] for k in ea if upp(ea[k]['name']) and ea[k]!=eb.get(k)]+[eb[k]['name'] for k in eb.keys()-ea.keys() if upp(eb[k]['name'])]
d=dict(v03=sha((old/'assembly/character.glb').read_bytes()),candidate=sha((new/'assembly/character.glb').read_bytes()),old_runtime_animation_hashes=a[3],new_runtime_animation_hashes=b[3],old_animations_same_runtime={n:(v==b[3].get(n)) for n,v in a[3].items()},old_animations_same_bb_source={n:(v==newani.get(n)) for n,v in oldani.items()},joints=a[0],joint_order_equal=a[0]==b[0],bind_matrices_equal=a[2]==b[2],joint_transform_equal=a[1]==b[1],atlas_pixels_equal=a[4]==b[4],groups_equal=a1['groups']==b1['groups'],upper_part_name_filter_changes=upch,new_or_changed_parts=[v['name'] for k,v in eb.items() if ea.get(k)!=v],removed_parts=[ea[k]['name'] for k in sorted(ea.keys()-eb.keys())])
out.write_text(json.dumps(d,indent=1),encoding='utf8')
