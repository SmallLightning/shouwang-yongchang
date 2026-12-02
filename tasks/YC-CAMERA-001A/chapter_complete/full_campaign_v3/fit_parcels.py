"""Fit postwar parcels between MAP-007 roofs, roads, water and actor stops."""
from pathlib import Path
import json
from shapely.geometry import shape, box, Point, Polygon
from shapely.ops import unary_union
R=Path(__file__).resolve().parent
j=json.loads((R.parents[2]/'YC-008B/LAYOUT_CANDIDATE.json').read_text(encoding='utf-8-sig'))
river=shape(j['map']['riverH'])
roads=unary_union([shape(v['bandH']) for v in j['roads'].values()])
shell=Polygon(j['planOverlay']['wallH']['coordinates'][0]).buffer(-2.4)
blocked=[river.buffer(.7),roads.buffer(.17)]
for b in j['structures']:
 for k in ('roofH','porchStepsH'):
  if b.get(k):blocked.append(shape(b[k]).buffer(.72))
for a in j['npcAnchors']:
 if 'pointH' in a:blocked.append(Point(a['pointH']).buffer(2.2))
sites=[]
for name,origin,w,d in [('villa',(45,77),8.5,7.6),('restaurant',(67,74),3.35,3.4),('shop',(70,73),2.35,2.65)]:
 avoid=unary_union(blocked);best=None
 for i in range(-82,171):
  for k in range(-116,52):
   x,z=origin[0]+i*.80,origin[1]+k*.80
   footprint=box(x-w,z-d,x+w,z+d)
   if x-w<2 or z-d<2 or x+w>171 or z+d>108 or (name!="villa" and not shell.contains(footprint)) or (name=="villa" and shell.boundary.distance(footprint)<2.5) or avoid.intersects(footprint):continue
   score=.48*Point(x,z).distance(Point(origin))+abs(roads.distance(Point(x,z+d))-.85)+(1.8*river.distance(footprint) if name=='villa' else 0)
   if best is None or score<best[0]:best=(score,x,z,footprint)
 assert best,name
 _,x,z,p=best;blocked.append(p.buffer(1));sites.append(f'{name}={{{x:.2f},{z:.2f}}}')
 print(name,x,z,'road clearance',round(roads.distance(p),2),'river clearance',round(river.distance(p),2))
(R/'EstateSites.lua').write_text('return {'+','.join(sites)+'}',encoding='utf8')