"""Closed triangulated terrain beyond the approved playable rectangle, in H."""
import argparse
import json
import math
import struct
from pathlib import Path

from river_mouths import RiverMouths, terrain_sectors

root = Path(__file__).resolve().parent
parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument("--water-source", type=Path, required=True)
parser.add_argument("--land-source", type=Path, required=True)
parser.add_argument("--output", type=Path, required=True)
parser.add_argument("--landscape-only", action="store_true")
args = parser.parse_args()
assert args.output.resolve() != root
river = RiverMouths(args.water_source)
vertices, colors, indices = [], [], []
sectors = list(terrain_sectors())
angles = [math.tau * (i + cut / divisions) / len(sectors)
          for i, divisions in enumerate(sectors) for cut in range(divisions)]
coarse_angles = [math.tau * i / len(sectors) for i in range(len(sectors))]
rings = []


def join(inner, outer, reverse=False):
    def triangle(a, b, c):
        indices.extend((a, c, b) if reverse else (a, b, c))

    first, last = 0, len(inner)
    if last == len(outer):
        for i in range(last):
            j = (i + 1) % last
            triangle(inner[i], inner[j], outer[i])
            triangle(inner[j], outer[j], outer[i])
        return

    # The riverbanks need extra vertices only in the near rings.
    for i, divisions in enumerate(sectors):
        j = (i + 1) % len(sectors)
        for k in range(first, first + divisions):
            triangle(inner[k], inner[(k + 1) % last], outer[i])
        first += divisions
        triangle(inner[first % last], outer[j], outer[i])


for row in range(37):
    ring_angles = angles if row <= 8 else coarse_angles
    start = len(vertices) // 3
    rings.append(range(start, start + len(ring_angles)))
    for a in ring_angles:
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
        x, z = 85.1776 + dx*radius, 55.806 + dz*radius
        height, channel = river.bank_height(x, height, z)
        vertices.extend((x, height, z))
        fog = min(.86, t*.97)
        color = (.30+.11*hill, .41+.1*hill, .27+.13*hill) if row<11 else (.24,.34,.33)
        if row <= 4:
            grass = tuple(((v/255+.055)/1.055)**2.4 for v in (164,173,131))
            blend = max(0,(row-2)/3)
            color = tuple(c*(1-blend)+d*blend for c,d in zip(grass,color))
        bank = (.17, .16, .12)
        color = tuple(c*(1-channel*.70)+s*channel*.70 for c,s in zip(color,bank))
        colors.extend(v*(1-fog)+h*fog for v,h in zip(color,(.72,.73,.68)))
    if row:
        join(rings[row-1], rings[row])
# Split field patches along the actual terrain triangles. Bilinear heights
# between rings cut through the triangles at the steep river shoulders.
def field_point(r,i,dr,di):
    j = (i + 1) % len(angles)
    verts = [rings[r][i], rings[r][j], rings[r+1][i], rings[r+1][j]]
    a,b,c,d=(vertices[index*3:index*3+3] for index in verts)
    if dr+di <= 1:
        return [p+(q-p)*di+(s-p)*dr for p,q,s in zip(a,b,c)]
    return [p+(q-p)*(1-dr)+(s-p)*(1-di) for p,q,s in zip(d,b,c)]


def field_halves():
    outline=((.12,.065),(.88,.065),(.88,.94),(.12,.94))
    for side in (-1,1):
        piece=[]
        for a,b in zip(outline,outline[1:]+outline[:1]):
            u,v=sum(a)-1,sum(b)-1
            if u*side>=0:
                piece.append(a)
            if u*v<0:
                t=u/(u-v)
                piece.append(tuple(p+t*(q-p) for p,q in zip(a,b)))
        yield piece


field_shapes=tuple(field_halves())


def build_field(r,i,wet,col):
    halves=[[field_point(r,i,*uv) for uv in piece] for piece in field_shapes]
    points=[point for piece in halves for point in piece]
    low,high=min(p[1] for p in points),max(p[1] for p in points)
    if low<.02 or high-low>(.10 if wet else .28):
        return
    if any(river.bank_height(x,y,z)[1]>.02 for x,y,z in points):
        return
    for piece in halves:
        first=len(vertices)//3
        for x,y,z in piece:
            vertices.extend((x,high+.022 if wet else y+.026,z))
            colors.extend(col)
        for j in range(1,len(piece)-1):
            indices.extend((first,first+j,first+j+1))

for r in range(4,8):
    for i in range(len(angles)):
        sector = int(angles[i] * len(sectors) / math.tau + .0001)
        if (sector//7+r//3)%4==0 or sector%13==0:continue
        wet=(i//4+r//2)%3==0
        col=(.29,.41,.38) if wet else (.36+.027*(i%3),.43+.020*(r%3),.25)
        build_field(r,i,wet,col)
# Bottom cap and side closure from the inner rim to the outer rim.
join(rings[0], rings[36], reverse=True)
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
args.output.mkdir(parents=True, exist_ok=True)
(args.output/'landscape.glb').write_bytes(struct.pack('<4sII',b'glTF',2,28+len(meta)+len(blob))+struct.pack('<I4s',len(meta),b'JSON')+meta+struct.pack('<I4s',len(blob),b'BIN\0')+blob)
if not args.landscape_only:
    river.extend(args.output / "v3models/water/river-mouths.glb")
    river.sink_land_caps(args.land_source, args.output / "quality_models/land.glb")
