"""Decompose source rectilinear solids into exact axis-aligned vertical prisms."""
from pathlib import Path
import json, math
from shapely.geometry import shape, box, Point
from shapely.ops import unary_union
R=Path(__file__).resolve().parents[1]
d=json.loads((R/'source/MAP007.json').read_text('utf8'))
out=[]
def bake(owner,g,base,top):
    parts=list(g.geoms) if g.geom_type=='MultiPolygon' else [g]
    for part in parts:
        coords=[p for ring in [part.exterior,*part.interiors] for p in ring.coords]
        xs=sorted(set(x for x,z in coords));zs=sorted(set(z for x,z in coords))
        filled=[]
        for a,b in zip(xs,xs[1:]):
            for c,e in zip(zs,zs[1:]):
                if min(b-a,e-c)<.00001 or not part.covers(Point((a+b)/2,(c+e)/2)):continue
                filled.append(box(a,c,b,e))
                out.append([owner,(a+b)/2,(base+top)/2,(c+e)/2,b-a,top-base,e-c])
        assert part.symmetric_difference(unary_union(filled)).area<.0003,owner
for s in d['structures']:
    p=s['profileH'];base=p['plinth'];b=s['id']
    bake(b,shape(s['collisionH']),0,p['eave'])
    for f in s['fixtureH']:bake(b+'/'+f['id'],shape(f['shapeH']),base,base+f['heightH'])
    if s['family'] not in ('stall','landing') and s['accessClass']!='ambient':
        w=p['doorWidth'];t=p['wallThickness'];h=base+p['doorHeight'];x,z=s['doorThresholdH']
        dx,dz={'south':(0,1),'north':(0,-1),'east':(1,0),'west':(-1,0)}[s['facing']]
        out.append([b+'/lintel',x-dx*t/2,(p['eave']+h)/2,z-dz*t/2,t if dx else w,p['eave']-h,w if dx else t])
for g in d['groups'].values():
    if 'fenceCollisionH' in g:bake(g['id']+'/fence',shape(g['fenceCollisionH']),0,.73)
(R/'solids3d.lua').write_text('return {\n'+',\n'.join('{'+','.join(json.dumps(x,ensure_ascii=False) if isinstance(x,str) else format(x,'.8g') for x in row)+'}' for row in out)+'\n}',encoding='utf8')
print(len(out),'3D static prisms from MAP007')
