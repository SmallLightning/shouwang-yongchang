"""Bake the stationary lotus, suspended pierced bi disc and sparse boundary planting."""
from pathlib import Path
import sys, math, random
root=Path(__file__).resolve().parent
sys.path.insert(0,str(root.parents[2]/'YC-012A/tools'))
from glb import GLB
out=root/'overview'
vertices=[]; colors=[]; indices=[]
def face(points,color):
    k=len(vertices)
    vertices.extend(points)
    rgb=[((v/255+.055)/1.055)**2.4 if v>10 else v/3294.6 for v in bytes.fromhex(color)]
    colors.extend([rgb]*len(points))
    for j in range(1,len(points)-1): indices.extend([k,k+j,k+j+1])
def save(name):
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
surface([(0,0),(.44,0),(.44,.065),(.39,.09),(.37,.17),(.40,.19),(.32,.235),(0,.235)],['637873','80928a','738a81'],12)
for i in range(12):
    a=math.tau*i/12
    def pt(r,off,h):return (r*math.cos(a+off),h,r*math.sin(a+off))
    l,r,tip,mid=pt(.22,-.25,.19),pt(.22,.25,.19),pt(.40,0,.31),pt(.31,0,.28)
    face([l,mid,tip],'abc0ad');face([mid,r,tip],'879f92')
surface([(.225,.251),(.213,.254)],['a9d6c0','86beac'],32)
save('echo-lotus')
surface([(.13,-.035),(.24,-.035),(.265,-.012),(.265,.014),(.242,.037),(.135,.037),(.115,.017),(.115,-.018),(.13,-.035)],['77ad96','609b8b','9bcbb0','599585'],32,True)
for r in (.146,.237):
    surface([(r,.038),(r+.008,.038)],['cdac66','ebcf89'],32,True)
for i in range(8):
    a=i*math.pi/4
    face([(r*math.cos(a+t),r*math.sin(a+t),.040) for r,t in ((.161,-.09),(.176,-.09),(.203,.10),(.224,.10),(.224,.15),(.196,.15))],'d7c68c')
for i in range(5):
    x=(i-2)*.013
    face([(x-.009,-.25,.0),(x+.009,-.25,.0),(x+.016,-.385-.012*(i%3),.012),(x-.010,-.377,.012)],'9a493a' if i%2 else '79392f')
save('echo-jade-bi')
rng=random.Random(63)
for side in range(4):
    for j in range(90):
        t=rng.random();offset=rng.uniform(-.65,4)
        x,z=[(-offset,111.612*t),(170.355+offset,111.612*t),(170.355*t,-offset),(170.355*t,111.612+offset)][side]
        if (side==0 and 65<z<90) or (side==1 and 40<z<66):continue
        for blade in range(4):
            xx=x+rng.uniform(-.25,.25);zz=z+rng.uniform(-.25,.25)
            face([(xx-.12,-.02,zz),(xx+.12,-.02,zz),(xx+.06,rng.uniform(.13,.42),zz+.08)],rng.choice(['8e9c71','a5ac7d','99a67e']))
save('field-margin')
