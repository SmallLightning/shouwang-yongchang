"""Assign diagnostic display materials to named triangles of a skinned R1 model. The geometry/rig are unaltered.
The isolated version uses the identical triangles/rig/camera to measure projected area without other-body occlusion."""
from pathlib import Path
import struct,json,sys,hashlib,copy
import numpy as np
native,packed,out,nm=map(Path,sys.argv[1:5]);names=set(json.loads(nm.read_bytes()));assert names and out.resolve().drive.upper()=='D:';out.mkdir(parents=True,exist_ok=True)
def read(p):
 b=p.read_bytes();n=struct.unpack_from('<I',b,12)[0];return json.loads(b[20:20+n]),b[28+n:]
nat,_=read(native);g,buf=read(packed);prim,=g['meshes'][0]['primitives'];act=g['accessors'][prim['indices']];v=g['bufferViews'][act['bufferView']]
ix=np.frombuffer(buf,dtype={5123:'<u2',5125:'<u4'}[act['componentType']],offset=v.get('byteOffset',0)+act.get('byteOffset',0),count=act['count'])
tri=ix.reshape(-1,3);ranges={};offset=0;to=0;sel=np.zeros(len(tri),bool)
for n in nat['nodes']:
 if 'mesh' not in n:continue
 for q in nat['meshes'][n['mesh']]['primitives']:
  vc=nat['accessors'][q['attributes']['POSITION']]['count'];tc=nat['accessors'][q['indices']]['count']//3;ts=tri[to:to+tc];assert np.all((ts>=offset)&(ts<offset+vc))
  if n['name'] in names:sel[to:to+tc]=True;ranges[n['name']]=[to,to+tc]
  offset+=vc;to+=tc
assert set(ranges)==names and to==len(tri)
def write(name,isolated):
 d=copy.deepcopy(g);b=bytearray(buf[:g['buffers'][0]['byteLength']]);mes=d['meshes'][0];mes['primitives']=[];mi=len(d['materials']);d['materials'].append(dict(name='VISIBILITY_ID_MAGENTA',doubleSided=True,pbrMetallicRoughness={'baseColorFactor':[1.,0.,1.,1.],'metallicFactor':0.,'roughnessFactor':1.},emissiveFactor=[.6,0,.6]))
 for selector,mat in ((~sel,prim.get('material',0)),(sel,mi)):
  if isolated and mat!=mi:continue
  vs=tri[selector].ravel();vs=vs.astype('<u2') if np.max(ix)<65536 else vs.astype('<u4');raw=vs.tobytes()
  b.extend(bytes((-len(b))%4));z=len(b);b.extend(raw);vi=len(d['bufferViews']);d['bufferViews'].append(dict(buffer=0,byteOffset=z,byteLength=len(raw),target=34963))
  ai=len(d['accessors']);d['accessors'].append({'bufferView':vi,'componentType':5123 if vs.itemsize==2 else 5125,'count':len(vs),'type':'SCALAR','min':[int(vs.min())],'max':[int(vs.max())]});q=copy.deepcopy(prim);q['indices']=ai;q['material']=mat;mes['primitives'].append(q)
 d['buffers'][0]['byteLength']=len(b);b.extend(bytes((-len(b))%4));raw=json.dumps(d,separators=(',',':')).encode();raw+=b' '*((-len(raw))%4)
 dst=out/name;dst.write_bytes(struct.pack('<4sII',b'glTF',2,28+len(raw)+len(b))+struct.pack('<I4s',len(raw),b'JSON')+raw+struct.pack('<I4s',len(b),b'BIN\0')+b)
write('body-id.glb',False);write('isolated-id.glb',True)
(out/'ID_INPUTS.json').write_text(json.dumps(dict(native=hashlib.sha256(native.read_bytes()).hexdigest(),packed=hashlib.sha256(packed.read_bytes()).hexdigest(),named_triangle_ranges=ranges,selected_triangles=int(sel.sum())),indent=2),encoding='utf8')
