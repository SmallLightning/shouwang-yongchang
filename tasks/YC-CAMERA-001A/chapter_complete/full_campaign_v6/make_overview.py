"""Bake remote silhouettes from the same footprint and river/road data as the near map."""
from pathlib import Path
import json, math, sys
from shapely.geometry import shape
from shapely.ops import unary_union
from shapely import constrained_delaunay_triangles
root=Path(__file__).resolve().parent
base=root.parents[2]/'YC-012A'
sys.path.insert(0,str(base/'tools'))
from glb import GLB
out=root/'overview'
out.mkdir(exist_ok=True)
scene=json.loads((base/'ASSET_CONTRACT.json').read_bytes())
pos=[];colors=[];indices=[]
def face(points,color):
    offset=len(pos);pos.extend(points);colors.extend([tuple(bytes.fromhex(color))]*len(points))
    for i in range(1,len(points)-1): indices.extend([offset,offset+i,offset+i+1])
def write(name):
    g=GLB()
    g.d['materials']=[{'doubleSided':True,'extensions':{'KHR_materials_unlit':{}}}]
    g.d['extensionsUsed']=['KHR_materials_unlit']
    g.d['meshes']=[{'primitives':[{'attributes':{'POSITION':g.acc(pos,'VEC3'),'COLOR_0':g.acc([[((c/255+.055)/1.055)**2.4 if c>10 else c/3294.6 for c in v] for v in colors],'VEC3')},'indices':g.acc(indices,'SCALAR',5125),'material':0}]}]
    g.d['nodes']=[{'mesh':0}];g.save(out/(name+'.glb'));pos.clear();colors.clear();indices.clear()
def plane(poly,y,col):
    for tri in constrained_delaunay_triangles(poly).geoms:
        face([(x,y,z) for x,z in list(tri.exterior.coords)[:-1]],col)
def box(x,y,z,w,h,d,col):
    p=[(x+i*w*.5,y+j*h,z+k*d*.5) for j in (0,1) for k in (-1,1) for i in (-1,1)]
    for order in [(0,1,5,4),(1,3,7,5),(3,2,6,7),(2,0,4,6),(4,5,7,6)]:
        face([p[i] for i in order],col)
m=scene['mapBindings']
water=shape(m['water']).buffer(0)
roads=unary_union([shape(p) for p in m['roadBands'].values()]).difference(water)
plane(shape(m['dryBoundary']).difference(unary_union([water,roads])),.015,'a4ad83')
plane(water,.015,'71a3a1')
plane(roads,.015,'a99e87')
for id,b in scene['buildings'].items():
    footprint=list(shape(b['footprint']).exterior.coords)[:4]
    top=b['WHD'][1];eaves=top*.72
    for i,p in enumerate(footprint):
        q=footprint[(i+1)%4]
        face([(p[0],0,p[1]),(q[0],0,q[1]),(q[0],eaves,q[1]),(p[0],eaves,p[1])],'bdb4a0' if i%2 else 'd9d1b9')
    a,b1,c,d=footprint
    if math.dist(a,b1)>math.dist(b1,c):a,b1,c,d=b1,c,d,a
    left=((a[0]+b1[0])/2,top,(a[1]+b1[1])/2);right=((c[0]+d[0])/2,top,(c[1]+d[1])/2)
    r=[(p[0],eaves,p[1]) for p in [a,b1,c,d]]
    face([r[0],r[3],right,left],'575a55');face([r[1],r[2],right,left],'424d4b')
    face([r[0],r[1],left],'cfc5aa');face([r[2],r[3],right],'cfc5aa')
write('town')
for j in range(32):
    a=math.tau*j/32;b=math.tau*(j+1)/32
    for inner,outer,color in [(1.8,1.90,'d8a157'),(2.02,2.08,'f1cc8e')]:
        face([(math.cos(t)*rad,.025,math.sin(t)*rad) for t,rad in [(a,inner),(a,outer),(b,outer),(b,inner)]],color)
for j in range(4):
    a=j*math.pi/2
    box(2*math.cos(a),0,2*math.sin(a),.11,.82,.11,'dcae68')
write('zone-beacon')
for j in range(8):
    box(0,.04,(j+.5)/8-.5,.27,2.29,.122,['714530','855537','79503a','815338'][j%4])
for side in (-1,1):
    for y in (.32,1.11,1.94):
        box(side*.147,y,0,.05,.105,.99,'503a2b')
        for j in range(4):
            box(side*.179,y+.027,(j+.5)/4-.5,.025,.048,.036,'bf9558')
write('gate-leaf')
for kind,col in enumerate(['4d6872','786844','985744','6e7754','974e41','883f37'],1):
    for count in range(1,9):
        for i in range(count):
            x=(i%4-(min(count,4)-1)/2)*.48;z=(i//4-(count>4)*.5)*.53
            box(x,0,z,.26,.33,.20,'493e34');box(x,.31,z,.36,.38,.23,col);box(x,.68,z,.22,.22,.21,'bea181')
            if kind in (2,3,6):box(x+.20,.15,z,.05,.83,.05,'71614c')
        write(f'u{kind}-{count}')
