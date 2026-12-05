"""Validate source, the runtime's actual animation samples, and a reconstruction of the module."""
from pathlib import Path
import sys,json,struct,hashlib,numpy as np
repo,base,full,out=map(Path,sys.argv[1:5]);v3=repo/'asset_records/models/3D-SOL-003_v03';src=(v3/'rebuild/source-check.py').read_text(encoding='utf8')
g={'struct':struct,'hashlib':hashlib,'json':json};exec(src[src.index('def access('):src.index('ac=[cliphash')],g);access,cliphash=g['access'],g['cliphash'];sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest();load=lambda p:json.loads(p.read_bytes())
def read(p):
 b=p.read_bytes();ln=struct.unpack_from('<I',b,12)[0];assert b[:4]==b'glTF' and len(b)==struct.unpack_from('<I',b,8)[0];return json.loads(b[20:20+ln])
def summary(folder):
 src=folder/'assembly/model.bbmodel';runtime=folder/'assembly/character.glb';native=folder/'native/character.glb';d=load(src);b=read(runtime);sk,=b['skins'];p,=b['meshes'][0]['primitives'];names=[b['nodes'][k]['name'] for k in sk['joints']]
 assert len(names)==27 and 'JOINTS_0'in p['attributes'] and 'WEIGHTS_0'in p['attributes']
 return d,b,dict(source=sha(src),runtime=sha(runtime),native=sha(native),atlas=sha(folder/'assembly/atlas.png'),joints=names,inverse_bind_sha256=hashlib.sha256(access(b,runtime,sk['inverseBindMatrices'])).hexdigest(),runtime_clips={a['name']:cliphash(b,runtime,i) for i,a in enumerate(b['animations'])},triples=b['accessors'][p['indices']]['count']//3,vertices=b['accessors'][p['attributes']['POSITION']]['count'],elements=len(d['elements']))
a,og,rec=summary(base);b,ng,new=summary(full);assert len(a['animations'])==9 and a['animations']==b['animations'][:9];assert a['groups']==b['groups']
assert all(new['runtime_clips'][n]==h for n,h in rec['runtime_clips'].items())
assert rec['joints']==new['joints'] and rec['inverse_bind_sha256']==new['inverse_bind_sha256'] and rec['atlas']==new['atlas']
el=lambda d:{v['uuid']:v for v in d['elements']};A=el(a);B=el(b);assert A.keys()<=B.keys();existing=[v['name'] for k,v in B.items() if k in A and v!=A[k]]
extras=[v['name'] for k,v in B.items() if k not in A]
# Confirm no existing arm or hand mesh data (geometry, faces or UV) changed
same=[v['name'] for k,v in B.items() if k in A and v==A[k]]
for required in ['palm','brown wrist layer R','brown wrist layer L','protective brown sleeve flap L','protective brown sleeve flap R','forearm volume R','forearm volume L']:
 assert required in same
out.parent.mkdir(parents=True,exist_ok=True)
out.write_text(json.dumps(dict(base=rec,new=new,existing_cubes_modified=existing,added_cubes=extras,unchanged_original_cubes=len(same),old_animations_and_arm_geometry_preserved=True,extra_clips=[v['name'] for v in b['animations'][9:]]),indent=2),encoding='utf8')
print(new['runtime'],new['vertices'],new['elements'],existing)
