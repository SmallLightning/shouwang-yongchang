"""Centered unit cube with flat normals. Every stage part shares this geometry."""
import json, struct
from pathlib import Path
verts, normals = [], []
for axis in range(3):
    for sign in (-1, 1):
        corners = []
        for a, b in [(-1,-1),(1,-1),(1,1),(-1,1)]:
            p = [0.,0.,0.]
            p[axis] = sign*.5
            p[(axis+1)%3],p[(axis+2)%3] = a*.5,b*.5
            corners.append(p)
        for i in ([0,1,2,0,2,3] if sign==1 else [0,2,1,0,3,2]):
            verts.extend(corners[i])
            normals.extend(sign if j==axis else 0 for j in range(3))
raw = struct.pack('<216f', *(verts+normals))
doc = dict(asset=dict(version='2.0',generator='YC-CAMERA-001A make_proxy.py'),scene=0,
    scenes=[dict(nodes=[0])], nodes=[dict(mesh=0)], meshes=[dict(primitives=[
    dict(attributes=dict(POSITION=0,NORMAL=1),material=0)])],materials=[dict(doubleSided=True,
    pbrMetallicRoughness=dict(metallicFactor=0,roughnessFactor=1))],buffers=[dict(byteLength=len(raw))],
    bufferViews=[dict(buffer=0,byteOffset=i*432,byteLength=432) for i in range(2)],
    accessors=[dict(bufferView=0,componentType=5126,count=36,type='VEC3',min=[-.5]*3,max=[.5]*3),
               dict(bufferView=1,componentType=5126,count=36,type='VEC3')])
js=json.dumps(doc,separators=(',',':')).encode()
js+=b' '*(-len(js)%4)
Path(__file__).with_name('PLACEHOLDER_unit.glb').write_bytes(struct.pack('<4sII',b'glTF',2,28+len(js)+len(raw))+struct.pack('<I4s',len(js),b'JSON')+js+struct.pack('<I4s',len(raw),b'BIN\0')+raw)
