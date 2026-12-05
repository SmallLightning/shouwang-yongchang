from pathlib import Path
import sys,json,hashlib,struct
import numpy as np
nine,ten,out=map(Path,sys.argv[1:4]);read=lambda q:json.loads(q.read_bytes());sha=lambda b:hashlib.sha256(b).hexdigest()
def geo(p):
 b=p.read_bytes();n=struct.unpack_from('<I',b,12)[0];g=json.loads(b[20:20+n]);bb=b[28+n:]
 def raw(idx):
  a=g['accessors'][idx];v=g['bufferViews'][a['bufferView']];dt=np.dtype({5126:'<f4',5123:'<u2',5125:'<u4',5121:'u1'}[a['componentType']]);dim={'SCALAR':1,'VEC3':3,'VEC2':2,'VEC4':4,'MAT4':16}[a['type']]
  arr=np.ndarray((a['count'],dim),dtype=dt,buffer=bb,offset=v.get('byteOffset',0)+a.get('byteOffset',0),strides=(v.get('byteStride',dim*dt.itemsize),dt.itemsize))
  return sha(arr.copy().tobytes())
 pr,=g['meshes'][0]['primitives'];sk,=g['skins'];return dict(mesh_attributes={k:raw(v) for k,v in pr['attributes'].items()},indices=raw(pr['indices']),inverse_bind=raw(sk['inverseBindMatrices']),joints=[g['nodes'][i]['name'] for i in sk['joints']])
n9=read(nine/'assembly/model.bbmodel');n10=read(ten/'assembly/model.bbmodel');d9=geo(nine/'assembly/character.glb');d10=geo(ten/'assembly/character.glb');assert d9==d10 and n9['elements']==n10['elements'] and n9['groups']==n10['groups'] and n9['animations']==n10['animations'][:9]
out.write_text(json.dumps({'standard_9_sha256':sha((nine/'assembly/character.glb').read_bytes()),'optional_10_sha256':sha((ten/'assembly/character.glb').read_bytes()),'editing_elements_equal':True,'groups_equal':True,'first_nine_editing_animations_equal':True,'packed_geometry_identical':True,'packed_schema_and_buffer_hashes':d9},indent=2),encoding='utf8')
