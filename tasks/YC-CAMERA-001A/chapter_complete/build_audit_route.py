"""Build a test itinerary using the chapter's H-space collision and zone polygons."""
import heapq,json,math
from pathlib import Path
from shapely.geometry import Point,LineString,shape
from shapely.ops import unary_union,nearest_points
from shapely.prepared import prep
ROOT=Path(__file__).resolve().parent
c=json.loads((ROOT/'../../YC-012A/ASSET_CONTRACT.json').read_bytes())
d=c['mapBindings']
bridges=unary_union([shape(p) for p in d['bridges'].values()])
water=shape(d['water']).difference(bridges)
obs=[water]+[shape(b['footprint']) for b in c['buildings'].values()]+[shape(f) for f in d['fenceSolids'].values()]
for i in c['instances']:
    if i['logical']!='furniture':continue
    b=c['variants'][i['variant']]['bounds'];x,y,z=i['position']
    obs.append(Point(x,z).buffer(max(abs(b[0][0]),abs(b[1][0]),abs(b[0][2]),abs(b[1][2]))+.15))
free=shape(d['dryBoundary']).difference(unary_union(obs)).buffer(-.52)
open_space=prep(free)
def clear(a,b):return open_space.covers(LineString([a,b]))
def route(a,b):
    def snap(p):
        k=(round(p[0]),round(p[1]))
        return min(((k[0]+x,k[1]+z) for x in range(-3,4) for z in range(-3,4) if clear(p,(k[0]+x,k[1]+z))),key=lambda n:math.dist(n,p))
    start,end=snap(a),snap(b);prev={start:None};cost={start:0};q=[(0,0,start)]
    while q:
        _,g,p=heapq.heappop(q)
        if p==end:break
        if g>cost[p]:continue
        for dx,dz in ((1,0),(0,1),(-1,0),(0,-1),(1,1),(-1,1),(1,-1),(-1,-1)):
            v=(p[0]+dx,p[1]+dz);ng=g+math.hypot(dx,dz)
            if ng<cost.get(v,1e20) and clear(p,v):
                prev[v]=p;cost[v]=ng;heapq.heappush(q,(ng+math.dist(v,end),ng,v))
    assert end in prev,(a,b)
    pts=[b];v=end
    while v is not None:pts.append(v);v=prev[v]
    pts.append(a);pts.reverse();out=[a];i=0
    while i<len(pts)-1:
        j=len(pts)-1
        while j>i+1 and not clear(pts[i],pts[j]):j-=1
        out.append(pts[j]);i=j
    return out[1:]
rows=[];a=c['spawn']
for key in ('dock','market','housing_s','survey','granary','farm','main_bridge','ancestral','yard','smith','housing_n','second_bridge'):
    area=shape((d['zones']|d['bridges'])[key]).intersection(free.buffer(-.35))
    p=area.representative_point();b=[p.x,p.y];pts=route(a,b)
    rows.append(dict(id=key,x=b[0],z=b[1],route=pts,eye=[b[0]+5,4,b[1]+7],target=[b[0],.65,b[1]]));a=b
(ROOT/'audit_route.json').write_text(json.dumps(rows,indent=2),encoding='utf-8')
(ROOT/'AuditRoute.lua').write_text('return {\n'+''.join(' {id="%s",pts={%s}},\n'%(r['id'],','.join('{%.5f,%.5f}'%tuple(p) for p in r['route'])) for r in rows)+'}',encoding='utf-8')