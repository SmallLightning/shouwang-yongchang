"""Closed triangulated terrain beyond the approved playable rectangle, in H."""
import json
import math
import struct
from pathlib import Path

root = Path(__file__).resolve().parent
vertices, colors, indices = [], [], []
count = 160
for row in range(37):
    for index in range(count):
        a = math.tau * index / count
        dx, dz = math.cos(a), math.sin(a)
        edge = min(82 / max(1e-8, abs(dx)), 53 / max(1e-8, abs(dz)))
        t = row / 36
        radius = edge - 6 + row * 6.5
        hill = (0.54 + 0.21*math.sin(7*a + row/7) + 0.17*math.cos(13*a - row/6))
        relief = hill * (4 + 37*t) * (0.52 - 0.48*math.cos(row*.61))
        height = -1.5 + min(1,row/3) * relief
        if row < 9:
            height = math.floor(height*1.5)/1.5
        if row <= 3:
            height = (-.055,-.033,-.012,.025)[row]
        if row == 36:
            height = -6
        vertices.extend((85.1776 + dx*radius, height, 55.806 + dz*radius))
        fog = min(.86, t*.97)
        color = (.30+.11*hill, .41+.1*hill, .27+.13*hill) if row<11 else (.24,.34,.33)
        if row <= 4:
            grass = tuple(((v/255+.055)/1.055)**2.4 for v in (164,173,131))
            blend = max(0,(row-2)/3)
            color = tuple(c*(1-blend)+d*blend for c,d in zip(grass,color))
        colors.extend(v*(1-fog)+h*fog for v,h in zip(color,(.72,.73,.68)))
        if row:
            prev = (row-1)*count
            j = (index+1)%count
            indices.extend([prev+index,prev+j,prev+count+index,prev+j,prev+count+j,prev+count+index])
# Small flooded beds with raised banks follow the measured near slopes.
def point(r,i,dr,di,dy):
    i %= count
    a,b,c,d=(vertices[(rr*count+ii%count)*3:(rr*count+ii%count)*3+3]
             for rr,ii in [(r,i),(r,i+1),(r+1,i),(r+1,i+1)])
    p=[(a[k]*(1-di)+b[k]*di)*(1-dr)+(c[k]*(1-di)+d[k]*di)*dr for k in range(3)]
    p[1]+=dy
    return p
for r in range(4,8):
    for i in range(count):
        if (i//7+r//3)%4==0 or i%13==0:continue
        first=len(vertices)//3
        wet=(i//4+r//2)%3==0
        col=(.40,.52,.48) if wet else (.46+.035*(i%3),.51+.025*(r%3),.29)
        for dr,di in ((.12,.065),(.88,.065),(.88,.94),(.12,.94)):
            vertices.extend(point(r,i,dr,di,.11));colors.extend(col)
        indices.extend([first,first+1,first+2,first,first+2,first+3])
# Bottom cap and side closure from the inner rim to the outer rim.
for i in range(count):
    j=(i+1)%count
    indices.extend((i,36*count+i,j,j,36*count+i,36*count+j))
blob=bytearray()
views=[]
for data,fmt in ((vertices,'f'),(colors,'f'),(indices,'H')):
    raw=struct.pack('<'+str(len(data))+fmt,*data)
    views.append(dict(buffer=0,byteOffset=len(blob),byteLength=len(raw)))
    blob.extend(raw)
    blob.extend(b'\0'*(-len(blob)%4))
doc=dict(asset=dict(version="2.0"),scene=0,scenes=[dict(nodes=[0])],nodes=[dict(mesh=0)],meshes=[dict(primitives=[dict(attributes=dict(POSITION=0,COLOR_0=1),indices=2,material=0)])],materials=[dict(doubleSided=True,pbrMetallicRoughness=dict(metallicFactor=0,roughnessFactor=1),extensions={"KHR_materials_unlit":{}})],extensionsUsed=["KHR_materials_unlit"],buffers=[dict(byteLength=len(blob))],bufferViews=views,accessors=[dict(bufferView=0,componentType=5126,type="VEC3",count=len(vertices)//3,min=[min(vertices[i::3]) for i in range(3)],max=[max(vertices[i::3]) for i in range(3)]),dict(bufferView=1,componentType=5126,type="VEC3",count=len(colors)//3),dict(bufferView=2,componentType=5123,type="SCALAR",count=len(indices))])
meta=json.dumps(doc,separators=(',',':')).encode()
meta+=b' '*(-len(meta)%4)
(root/'landscape.glb').write_bytes(struct.pack('<4sII',b'glTF',2,28+len(meta)+len(blob))+struct.pack('<I4s',len(meta),b'JSON')+meta+struct.pack('<I4s',len(blob),b'BIN\0')+blob)
