import sys,json,struct,base64,io,subprocess,hashlib,importlib.util
from pathlib import Path
from PIL import Image
import numpy as np
repo,out=map(lambda x:Path(x).resolve(),sys.argv[1:3]);assert out.drive.upper()=='D:'
A=repo/'asset_records/models/3D-SOL-003_v01'; N=out/'native';std=repo/'asset_records/standards/ASSET-BASE-001-R1'
def dec(p):
 r=p.read_bytes();assert struct.unpack_from('<4sII',r)==(b'glTF',2,len(r));n=struct.unpack_from('<I',r,12)[0];return json.loads(r[20:20+n]),r[n+28:]
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def uri(m,b):return 'data:'+m+';base64,'+base64.b64encode(b).decode()
def load(p):return json.loads(p.read_bytes())
def arr(g,b,ai):
 a=g['accessors'][ai];v=g['bufferViews'][a['bufferView']];dt=np.dtype({5126:'<f4',5123:'<u2',5121:'u1',5125:'<u4'}[a['componentType']]);k={'SCALAR':1,'VEC3':3,'VEC2':2,'VEC4':4}[a['type']];return np.ndarray((a['count'],k),dtype=dt,buffer=b,offset=v.get('byteOffset',0)+a.get('byteOffset',0),strides=(v.get('byteStride',k*dt.itemsize),dt.itemsize)).copy()
def animations(g,b):
 return {(an['name'],g['nodes'][ch['target']['node']]['name'],ch['target']['path']):tuple(arr(g,b,an['samplers'][ch['sampler']][param]).tobytes() for param in ('input','output')) for an in g['animations'] for ch in an['channels']}
ms={}
arts={}
for tag in ['BASE','NEW']:
 p=N/(tag+'_BLOCKBENCH_NATIVE.glb');g,b=dec(p);meta=load(N/(tag+'_EXPORT.json'));assert meta['version']=='5.2.2' and meta['glb_sha256']==sha(p)
 v=g['bufferViews'][g['images'][0]['bufferView']];s=v.get('byteOffset',0);png=b[s:s+v['byteLength']]
 assert np.array_equal(np.asarray(Image.open(io.BytesIO(png)).convert('RGBA')),np.asarray(Image.open(A/'assembly/atlas.png').convert('RGBA')))
 parents={c:i for i,n in enumerate(g['nodes']) for c in n.get('children',[])};bit={};attrs={}
 def path(i):return (path(parents[i])+'/' if i in parents else '')+g['nodes'][i]['name']
 for j,node in enumerate(g['nodes']):
  if 'mesh' not in node:continue
  key=path(j);assert key not in attrs
  geom=g['meshes'][node['mesh']]['primitives']
  attrs[key]=([node.get(k) for k in ('translation','rotation','scale')],[(arr(g,b,pr['indices']).tobytes(),{k:arr(g,b,i).tobytes() for k,i in pr['attributes'].items()}) for pr in geom])
 arts[tag]=attrs;ms[tag]=animations(g,b)
 assert len(g['animations'])==8 and len(attrs)==(104 if tag=='BASE' else 114)
 g['images'][0]={'uri':uri('image/png',png)};g['buffers'][0]['uri']=uri('application/octet-stream',b[:g['buffers'][0]['byteLength']])
 temp=out/'pack-intermediates';temp.mkdir(exist_ok=True);parts=temp/(tag+'.gltf');parts.write_text(json.dumps(g),encoding='utf8')
 dest=out/'assembly/character.glb' if tag=='NEW' else temp/'character.glb'
 subprocess.run([sys.executable,str(std/'tools/pack_glb.py'),str(parts),str(dest)],check=True)
 # Check the packed file with the team R1 audit used for the baseline.
 sys.path.insert(0,str(std/'tools'));import library
 spec=importlib.util.spec_from_file_location('verify',repo/'tasks/TEAM-ASSET-001/B/r1-repro-v01/verify-assembly.py');md=importlib.util.module_from_spec(spec);spec.loader.exec_module(md)
 if tag=='BASE':
  import shutil;shutil.copyfile(A/'assembly/atlas.png',temp/'atlas.png')
 ed=load((A if tag=='BASE' else out)/'assembly/model.bbmodel')
 audited=md.audit_export(dest.parent,ed,library)
 bit.update(native_meshes=len(attrs),packed=audited)
 if tag=='BASE':stats={'BASE':bit}
 else: stats['NEW']=bit
assert ms['BASE']==ms['NEW'];changed_native=[k for k,e in arts['BASE'].items() if arts['NEW'][k]!=e];added_names=sorted(arts['NEW'].keys()-arts['BASE'].keys());assert(len(changed_native),len(added_names))==(6,10)
stats.update(unchanged_native_animation_tracks=len(ms['NEW']),unchanged_existing_source_meshes=104-len(changed_native),changed_native_meshes=changed_native,added_native_meshes=added_names,packed_candidate_sha256=sha(out/'assembly/character.glb'),scope='Blockbench native export and official R1 skin packing. No game runtime/remote release tested.')
(out/'EXPORT_PROOF.json').write_text(json.dumps(stats,indent=2)+'\n',encoding='utf8')
print(stats['packed_candidate_sha256'],len(ms['NEW']),changed_native)
