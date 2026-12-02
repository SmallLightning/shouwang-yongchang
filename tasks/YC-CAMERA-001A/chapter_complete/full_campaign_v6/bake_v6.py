"""Bake V6 combat, water, lighting and courtyard meshes as single-primitive GLBs."""
from pathlib import Path
import sys, math, random
root=Path(__file__).resolve().parent
sys.path.insert(0,str(root.parents[2]/'YC-012A/tools'))
from glb import GLB
out=root/'v6models'
out.mkdir(exist_ok=True)
vertices=[]; colors=[]; indices=[]
def face(points,color):
    k=len(vertices)
    vertices.extend(points)
    rgb=[((v/255+.055)/1.055)**2.4 if v>10 else v/3294.6 for v in bytes.fromhex(color)]
    colors.extend([rgb]*len(points))
    for j in range(1,len(points)-1): indices.extend([k,k+j,k+j+1])
shapes={}
def save(name):
    shapes[name]=(vertices.copy(),colors.copy(),indices.copy())
    g=GLB()
    g.d['materials']=[dict(doubleSided=True,extensions={'KHR_materials_unlit':{}})]
    g.d['extensionsUsed']=['KHR_materials_unlit']
    g.d['meshes']=[{'primitives':[dict(attributes={'POSITION':g.acc(vertices,'VEC3'),'COLOR_0':g.acc(colors,'VEC3')},indices=g.acc(indices,'SCALAR',5125),material=0)]}]
    g.d['nodes']=[{'mesh':0}];g.save(out/(name+'.glb'))
    vertices.clear();colors.clear();indices.clear()
def surface(rings,palette,n=24,vertical=False,poles=(0,0,0)):
    def vertex(r,h,i):
        a=math.tau*i/n; x=r*math.cos(a); y=r*math.sin(a)
        return (poles[0]+x,poles[1]+(y if vertical else h),poles[2]+(h if vertical else y))
    for j,((r,h),(rr,hh)) in enumerate(zip(rings,rings[1:])):
        for i in range(n):
            face([vertex(r,h,i),vertex(r,h,i+1),vertex(rr,hh,i+1),vertex(rr,hh,i)],palette[(j+i//4)%len(palette)])
def box(x,y,z,w,h,d,c):
    p=[(x+a*w/2,y+b*h/2,z+t*d/2) for a,b,t in ((-1,-1,-1),(1,-1,-1),(1,1,-1),(-1,1,-1),(-1,-1,1),(1,-1,1),(1,1,1),(-1,1,1))]
    for ids in ((0,1,2,3),(4,7,6,5),(0,4,5,1),(3,2,6,7),(0,3,7,4),(1,5,6,2)):
        face([p[i] for i in ids],c)
def ring(radius,width,c,start=0,end=math.tau,n=42):
    for i in range(n):
        a=start+(end-start)*i/n;b=start+(end-start)*(i+1)/n
        face([(r*math.sin(t),.004,r*math.cos(t)) for r,t in ((radius,a),(radius,b),(radius-width,b),(radius-width,a))],c)
# Shallow bevels give the water crests a non-zero bounding volume for 3D culling.
surface([(1,0),(.97,.028),(.90,.014),(.885,0)],['d3f4e8','b8eade','9bded6'],48)
surface([(.80,0),(.78,.020),(.754,0)],['95ddd5','b3e9e0'],48)
save('ripple')
ring(1,.045,'d4a755');ring(.84,.025,'c16b49');save('beat')
for i in range(9):
    a=i*2.39;box(math.sin(a)*.32,i*.09,math.cos(a)*.24,.052,.073,.052,'9ee2b3')
save('remedy')
ring(2.05,.12,'d64d40',-.92,.92)
for a in [-.92,.92]:
    dx,dz=math.sin(a),math.cos(a);face([(0,.005,0),(.045,.005,0),(2.05*dx+.04,.005,2.05*dz),(2.05*dx,.005,2.05*dz)],'f38c55')
for i in range(12):
    a=-.92+i*.153;face([(0,.002,0),(2*math.sin(a),.002,2*math.cos(a)),(2*math.sin(a+.126),.002,2*math.cos(a+.126))],'863f39')
save('warning')
box(0,0,-.085,.046,.046,.25,'523d36');box(0,0,.054,.13,.1,.026,'cf9a57')
for i in range(9):
    z=i*.095+.07;y=(i/8)**2*.10;w=.052-i*.002
    face([(-.009,y-w,z),(-.009,y+w,z),(-.009,y+w+.008,z+.097),(-.009,y-w+.008,z+.097)],'bac9cb')
    face([(.011,y-w,z),(-.009,y-w,z),(-.009,y-w+.008,z+.097),(.011,y-w+.008,z+.097)],'f5e6c5')
save('sabre')
surface([(0,0),(.12,.03),(.15,.15),(.09,.23),(.05,.24)],['916548','ba7945','cf8a4a'],8);box(0,.27,0,.055,.15,.055,'ffad41');save('oil')
for i in range(7):
    a=i*.9;box(math.sin(a)*.14,i*.12,math.cos(a)*.12,.22+i*.035,.13,.21+i*.032,['a49c8e','918b84','ada49b'][i%3])
save('smoke')
for s in [-1,1]:
    face([(0,0,0),(s*.37,.12,-.06),(s*.57,.095,.10),(s*.22,.043,.08)],'435259')
save('bird')
for i in range(6):
    a=i*1.47
    face([(0,0,0),(.24*math.cos(a),0,.24*math.sin(a)),(.24*math.cos(a+1.03),0,.24*math.sin(a+1.03))],'679573')
for i in range(5):box(.04*math.sin(i*1.26),.036,.04*math.cos(i*1.26),.039,.068,.038,'dec1ae')
save('lotus')
for i in range(9):
    a=i*2.399;x=.32*math.sin(a);z=.3*math.cos(a);h=.55+.31*math.cos(a*2)
    face([(x-.03,0,z),(x+.026,0,z),(x+.13,h,z+.03)],'849764')
    box(x+.12,h,z+.025,.026,.13,.027,'99724a')
save('reeds')
for i in range(7):box(math.sin(i*2)*.64,0,i*.18,.12+.22*(i%2),.006,.026,'b9d6ca')
save('glints')
box(0,.05,0,.18,.25,.16,'ffe4a0');box(0,.21,0,.21,.027,.2,'965631');box(0,-.10,0,.21,.027,.20,'9d5931');save('lantern')
for i in range(4):
    box((i%2)*.06,.18*i,0,.14-i*.021,.27-i*.033,.14-i*.022,['d75d3c','e87f43','ffab52','ffcf76'][i])
save('torch')

for j in range(36):
    a=math.tau*j/36;b=math.tau*(j+1)/36
    for y,r,yy,rr,c in [(0,255,13,257,'dde2df'),(13,257,29,265,'e5e9e7'),(29,265,70,275,'f3f5f4')]:
        face([(r*math.sin(a),y,r*math.cos(a)),(r*math.sin(b),y,r*math.cos(b)),(rr*math.sin(b),yy,rr*math.cos(b)),(rr*math.sin(a),yy,rr*math.cos(a))],c)
save('haze')

box(0,.04,0,.38,.08,.38,'6f5143');box(0,.46,0,.064,.84,.064,'82563c')
surface([(.12,.68),(.22,.76),(.22,1.06),(.12,1.14)],['d69b52','e9c989','b97a49'],8)
for i in range(8):
    a=math.tau*i/8;box(.202*math.cos(a),.92,.202*math.sin(a),.018,.33,.018,'84653e')
box(0,1.17,0,.30,.045,.30,'6d5340');save('palace-lamp')

# Lit paper casement with a central wooden mullion and stepped eaves.
box(0,0,0,.65,.45,.045,'ffc773')
for x in [-.33,-.15,0,.15,.33]:box(x,0,.035,.028,.49,.03,'78543d')
for y in [-.235,.025,.235]:box(0,y,.04,.68,.028,.035,'70523f')
save('casement')

# Camera-facing warm bloom. Vertex alpha decreases to zero at the edge;
# depth test remains enabled, including when the home roof is present.
g=GLB();v=[(0,0,0)];cols=[(1,.72,.28,.8)];idx=[]
for r,a in [(.13,.57),(.27,.21),(.46,.07),(.64,0)]:
    for i in range(24):
        t=math.tau*i/24;v.append((r*math.cos(t),r*math.sin(t),0));cols.append((1,.52,.12,a))
for i in range(24):
    j=(i+1)%24;idx.extend((0,i+1,j+1))
    for ring_index in range(3):
        k=1+24*ring_index;idx.extend((k+i,k+24+i,k+24+j,k+i,k+24+j,k+j))
g.d['materials']=[dict(doubleSided=True,alphaMode='BLEND',extensions={'KHR_materials_unlit':{}})]
g.d['extensionsUsed']=['KHR_materials_unlit']
g.d['meshes']=[{'primitives':[dict(attributes={'POSITION':g.acc(v,'VEC3'),'COLOR_0':g.acc(cols,'VEC4')},indices=g.acc(idx,'SCALAR',5125),material=0)]}]
g.d['nodes']=[{'mesh':0}];g.save(out/'lamplight.glb')

surface([(0,0),(.30,.025),(.32,.045),(.29,.065),(0,.065)],['a1b9ad','bfc9b5'],16)
for x,z in [(-.08,-.05),(.09,.06),(-.05,.12)]:
    surface([(.055,.065),(.084,.083),(.073,.14),(.036,.157),(0,.157)],['be783c','e1ac60','ca8546'],10,poles=(x,0,z))
save('cake')
surface([(0,0),(.29,.024),(.31,.052),(.27,.07),(0,.07)],['a1b9ad','c6cab3'],16)
for i in range(5):
    a=i*math.tau/5;box(.13*math.cos(a),.091,.13*math.sin(a),.092,.048,.067,'af7961')
for i in range(4):box(-.09+.05*i,.126,.018*i,.016,.008,.06,'719461')
save('crab')

# Distant river dressing retains every leaf, reed and glint in one draw.
import re
layout=(root.parents[2]/'YC-012A/village_data.lua').read_text(encoding='utf-8')
line=next(l for l in layout.splitlines() if '["riverLine"]=' in l)
points=[(float(x),float(z)) for x,z in re.findall(r'\{([-\d.]+),([-\d.]+)\}',line)]
assert len(points)>45
for j in range(4,len(points)-3,9):
    x,z=points[j]
    for name,px,py,pz,scale in [('lotus',x+.32,.10,z-1.6,1.6),('reeds',x-.7,-.06,z+2.7,1.25),('glints',x,.085,z,.88)]:
        verts,cols,idx=shapes[name];offset=len(vertices)
        vertices.extend((px+scale*vx,py+scale*vy,pz+scale*vz) for vx,vy,vz in verts)
        colors.extend(cols);indices.extend(i+offset for i in idx)
save('river-far')
