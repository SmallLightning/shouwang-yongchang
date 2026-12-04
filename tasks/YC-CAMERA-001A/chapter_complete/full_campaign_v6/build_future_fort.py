"""Build the future-fort set in local H. CamStage places the gate at X=90."""
import argparse
import json
import math
from pathlib import Path
import random
import sys

from PIL import Image

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT.parents[2] / "YC-012A" / "tools"))
from glb import GLB

PALETTE = (
    "64615a", "746f63", "817b6f", "8a8477", "918c7f", "75746d",
    "918e84", "9f9b8e", "5e5c54", "9e998b", "6d7364", "838878",
    "71664f", "887656", "97815f", "3f3429", "513e30", "644b36",
    "71543f", "826449", "af9d83", "c5b293", "373e40", "475054",
    "525b5d", "5a605f", "2b2c2c", "6b6553", "646c53", "7e8065",
    "8c856d", "59524a", "b3a68c", "8f9690",
    "666f69", "6e7670", "647068", "788184", "798185", "838a8b",
    "5a4131", "6f513b", "71533c", "604936", "523b2c", "352f2c", "514844",
)
DECK, RADIUS, SPRING, RISE = 3.45, 1.72, 2.44, .72
INSIDE, OUTSIDE = -1.96, -4.35
GATE_X, GATE_Y, GATE_Z = 90, .04, -3.60
GATE_HALF_HINGES = 1.63


def cross(a, b, c):
    u, v = (tuple(b[i]-a[i] for i in range(3)), tuple(c[i]-a[i] for i in range(3)))
    return (u[1]*v[2]-u[2]*v[1], u[2]*v[0]-u[0]*v[2], u[0]*v[1]-u[1]*v[0])


class ScenicMesh:
    def __init__(self):
        self.positions, self.normals, self.uv, self.indices = [], [], [], []
        self.bounds = []

    def face(self, vertices, color):
        n = cross(*vertices[:3])
        length = math.sqrt(sum(x*x for x in n))
        if length < 1e-8:
            return
        first = len(self.positions)
        self.positions.extend(vertices)
        self.normals.extend([tuple(x/length for x in n)]*len(vertices))
        self.uv.extend([((color+.5)/len(PALETTE), .5)]*len(vertices))
        for i in range(1, len(vertices)-1):
            self.indices.extend((first, first+i, first+i+1))

    def solid(self, a, b, color, label=None, edge_colors=None):
        """Join two matching rings and wind faces outward from the solid."""
        vertices = a+b
        center = tuple(sum(v[i] for v in vertices)/len(vertices) for i in range(3))
        faces = [a,b]
        for i in range(len(a)):
            j = (i+1)%len(a)
            faces.append([a[i],a[j],b[j],b[i]])
        for i, face in enumerate(faces):
            n = cross(*face[:3])
            outward = tuple(sum(p[i] for p in face)/len(face)-center[i] for i in range(3))
            shade = edge_colors.get(i-2, color) if edge_colors else color
            self.face(face[::-1] if sum(x*y for x,y in zip(n,outward))<0 else face, shade)
        if label:
            self.bounds.append({
                "name": label,
                "min": [round(min(v[i] for v in vertices),6) for i in range(3)],
                "max": [round(max(v[i] for v in vertices),6) for i in range(3)],
            })

    def box(self,x0,x1,y0,y1,z0,z1,color,label=None):
        self.xy([(x0,y0),(x1,y0),(x1,y1),(x0,y1)],z0,z1,color,label)

    def xy(self,points,z0,z1,color,label=None,edge_colors=None):
        self.solid([(x,y,z0) for x,y in points],[(x,y,z1) for x,y in points],color,label,edge_colors)

    def write(self,path, *, generator="YC V6 future fort", node_name="FutureFort"):
        glb=GLB()
        glb.d["asset"]["generator"]=generator
        palette=Image.new("RGB",(len(PALETTE),1))
        palette.putdata([tuple(bytes.fromhex(c)) for c in PALETTE])
        glb.texture(palette)
        glb.d["samplers"][0].update(magFilter=9728,minFilter=9728,wrapS=33071,wrapT=33071)
        glb.d["nodes"]=[{"mesh":0,"name":node_name}]
        glb.d["meshes"]=[{"primitives":[{
            "attributes":{
                "POSITION":glb.acc(self.positions,"VEC3"),
                "NORMAL":glb.acc(self.normals,"VEC3"),
                "TEXCOORD_0":glb.acc(self.uv,"VEC2"),
            },
            "indices":glb.acc(self.indices,"SCALAR",5125 if len(self.positions)>65535 else 5123),
            "material":0,
        }]}]
        path.parent.mkdir(parents=True,exist_ok=True)
        glb.save(path)
        return len(self.indices)//3


def wall_faces(y):
    return OUTSIDE+.16*y/DECK, INSIDE-.10*y/DECK


def stone_course(scene,rng,x0,x1,y0,y1,surface,outside,row,nominal):
    """Stone faces sit over an unbroken mortar bed."""
    x=x0
    while x<x1-.04:
        width=nominal*rng.uniform(.73,1.33)
        if x==x0 and row%2:
            width*=.56
        end=min(x+width,x1)
        a,b=x+.012,end-.012
        if b>a+.03:
            low,high=y0+.011,y1-.012
            bevel=min(.047,(b-a)*.13,(high-low)*.23)
            depth=rng.uniform(.004,.029)
            base=rng.choice((0,1,2,3,3,4,5,6,7) if row>0 else (0,1,1,2,5,8))
            if low<.55 and rng.random()<.18:
                base=rng.choice((5,10,11))
            if not outside and row >= 10:
                base=(8,0,1,2,3,0,3,4)[base]
            profile=[(a,low+bevel),(a+bevel,low),(b-bevel,low),(b,low+bevel),
                     (b,high-bevel),(b-bevel,high),(a+bevel,high),(a,high-bevel)]
            inset=[(max(a+bevel*.55,min(b-bevel*.55,px)),
                    max(low+bevel*.59,min(high-bevel*.59,py))) for px,py in profile]
            front=[(px,py,surface(py,depth)) for px,py in inset]
            lip=[(px,py,surface(py,depth+.026)) for px,py in profile]
            scene.face(front[::-1] if outside else front,base)
            for i in range(8):
                j=(i+1)%8
                rim=[lip[i],lip[j],front[j],front[i]]
                shade = base
                if rng.random() < .65:
                    shade = 8 if i < 4 else 7
                # Keep the contact shade legible on undersides smaller than a shadow texel.
                if not outside and i <= 2:
                    shade = 8
                scene.face(rim[::-1] if outside else rim,shade)
        x=end


def wall_flanks(scene,rng):
    cap_base=DECK-.11
    levels=[0,.26,.59,.91,1.21,1.51,1.80,2.09,2.38,2.68,2.99,3.23,cap_base]
    for side in (-1,1):
        l,r=sorted((side*RADIUS,side*22))
        face_lo,back_lo=wall_faces(0)
        face_hi,back_hi=wall_faces(cap_base)
        front_top,back_top=wall_faces(DECK)
        mortar=.068
        scene.solid([(l,0,face_lo+mortar),(r,0,face_lo+mortar),
                     (r,cap_base,face_hi+mortar),(l,cap_base,face_hi+mortar)],
                    [(l,0,back_lo-mortar),(r,0,back_lo-mortar),
                     (r,cap_base,back_hi-mortar),(l,cap_base,back_hi-mortar)],
                    0,"wall core")
        for i,(low,high) in enumerate(zip(levels,levels[1:])):
            for outside in (False,True):
                def surface(y,depth):
                    face=wall_faces(y)[0 if outside else 1]
                    return face+depth if outside else face-depth
                stone_course(scene,rng,l,r,low,high,surface,outside,i,1.23 if i<2 else .93)
        scene.box(l,r,cap_base,DECK,front_top,back_top,9,"walkway covering")
        for curb in (front_top,back_top-.16):
            scene.box(l,r,DECK,DECK+.14,curb,curb+.16,6,"walkway curb")
        z=front_top+.045
        scene.box(l,r,DECK,DECK+.33,z,z+.3,2,"outer parapet")
        count=math.floor((r-l)/1.36)
        for i in range(count):
            x=l+.16+(i+.5)*(r-l-.32)/count
            scene.box(x-.38,x+.38,DECK+.31,DECK+.58,z-.025,z+.315,1+(i*3)%5,"merlon")
            scene.box(x-.41,x+.41,DECK+.58,DECK+.65,z-.043,z+.333,7,"merlon cap")
    for side in (-1,1):
        l,r=sorted((side*20.2,side*22))
        scene.box(l,r,0,DECK,-4.24,5.45,2,"return wall")
        for row in range(11):
            y0,y1=row*DECK/11+.012,(row+1)*DECK/11-.013
            x0,x1=(l-.027,l+.008) if side>0 else (r-.008,r+.027)
            for j in range(9):
                start=-4.21+j*1.08-(row%2)*.31
                a,b=max(-4.21,start),min(5.45,start+1.05)
                if a+.02<b:
                    scene.box(x0,x1,y0,y1,a,b,1+(row*5+j*3)%6)
        scene.box(l,r,DECK-.11,DECK,-4.27,5.51,9,"return coping")
        edge=r-.18 if side>0 else l+.18
        scene.box(edge-.17,edge+.17,DECK,DECK+.32,-4.20,5.47,3,"return parapet")
        for i in range(7):
            z=-3.42+i*1.29
            scene.box(edge-.19,edge+.19,DECK+.32,DECK+.62,z-.37,z+.36,4,"return merlon")


def gateway(scene):
    z0,z1=wall_faces(DECK)
    arc=[(RADIUS*math.cos(math.pi-i*math.pi/28),
          SPRING+RISE*math.sin(math.pi-i*math.pi/28)) for i in range(29)]
    for i,(a,b) in enumerate(zip(arc,arc[1:])):
        scene.xy([a,b,(b[0],DECK),(a[0],DECK)],z0,z1,3,"vault masonry",edge_colors={0:8})
        def outside(p):
            return p[0]*1.094,SPRING+(p[1]-SPRING)*1.23
        wedge=[a,b,outside(b),outside(a)]
        scene.xy(wedge,z0-.014,z0+.001,6+i//2%2,"exterior arch trim")
        scene.xy(wedge,z1-.001,z1+.025,6+i//2%2,"courtyard arch trim",edge_colors={0:8})
    for side in (-1,1):
        l,r=sorted((side*RADIUS,side*(RADIUS+.22)))
        for i in range(8):
            low,high=i*SPRING/8,(i+1)*SPRING/8-.011
            scene.box(l,r,low,high,z0-.03,z0+.12,6+i%2,"exterior jamb")
            scene.box(l,r,low,high,z1-.12,z1+.030,3+i%4,"courtyard jamb")
    scene.box(-RADIUS,RADIUS,0,.017,z0,z1,5,"gate threshold")
    gate_frame(scene,arc)
    scene.box(-2.52,2.52,DECK,DECK+.046,z0-.04,z1+.03,9,"gatehouse footing")


def gate_frame(scene,arc):
    # The fixed timber head closes the space above the rectangular swinging leaves.
    for i,(a,b) in enumerate(zip(arc,arc[1:])):
        a,b=(a[0]*.992,a[1]-.012),(b[0]*.992,b[1]-.012)
        scene.xy([(a[0],2.38),(b[0],2.38),b,a],
                 GATE_Z-.082,GATE_Z+.068,40+i//2%4,"fixed gate head")
    for side in (-1,1):
        lo,hi=sorted((side*1.625,side*1.72))
        scene.box(lo,hi,.04,2.38,GATE_Z-.216,GATE_Z-.093,44,"gate jamb stop")
        for y in (.34,1.95):
            # Keep the iron seat behind the swept volume of the leaf.
            scene.box(lo,hi,y-.09,y+.09,GATE_Z-.205,GATE_Z-.092,45,"fixed hinge seat")


def gate_leaf():
    leaf=ScenicMesh()
    # Local +X points inward from the hinge. The right-hand instance turns 180 degrees.
    x0,x1=.020,1.618
    top=2.31
    leaf.box(x0,x1,0,top,-.048,.048,44)
    colors=(42,40,43,41,40,42,43,41)
    for i,color in enumerate(colors):
        a=x0+(x1-x0)*i/len(colors)
        b=x0+(x1-x0)*(i+1)/len(colors)
        leaf.box(a+.006,b-.006,.05,top-.05,-.056,.056,color)
    for a,b in ((x0,x0+.088),(x1-.087,x1)):
        leaf.box(a,b,.021,top-.021,-.063,.063,43)
    for y in (.078,.57,1.56,2.23):
        leaf.box(x0,x1,y-.042,y+.042,-.066,.066,44)
    for side in (-1,1):
        lo,hi=sorted((side*.065,side*.071))
        for y in (.30,1.91):
            leaf.box(x0,.31,y-.058,y+.058,lo,hi,45)
        a,b=sorted((side*.063,side*.069))
        leaf.box(1.415,1.525,.99,1.17,a,b,45)
        leaf.box(1.439,1.502,1.037,1.092,lo,hi,46)
    return leaf


def platforms(scene,rng):
    for center in (-10.65,10.65):
        l,r=center-2.27,center+2.27
        outside=-6.09
        scene.box(l,r,0,DECK+.24,outside,-4.09,1,"platform core")
        scene.box(l-.10,r+.10,0,.26,outside-.14,-4.10,4,"platform footing")
        for i in range(12):
            stone_course(scene,rng,l,r,i*.299,(i+1)*.299,lambda y,d:outside-.038+d,True,i,1.05)
        for x in (l,r-.16):
            scene.box(x-.035,x+.195,.26,DECK+.30,outside-.055,-4.09,6,"platform corner stones")
        scene.box(l-.12,r+.12,DECK+.15,DECK+.24,outside-.11,-3.89,9,"platform coping")
        z=outside+.025
        scene.box(l,r,DECK+.24,DECK+.51,z,z+.27,4,"platform parapet")
        for i in range(4):
            x=l+.54+i*1.13
            scene.box(x-.37,x+.37,DECK+.49,DECK+.84,z-.045,z+.30,6,"platform merlon")
        for x in (l,r-.29):
            scene.box(x,x+.29,DECK+.24,DECK+.60,outside,-4.29,4,"platform side parapet")
        for x in (center-.88,center+.88):
            scene.face([(x-.095,1.12,outside-.045),(x-.095,1.53,outside-.045),
                        (x+.095,1.53,outside-.045),(x+.095,1.12,outside-.045)],31)
            scene.box(x-.16,x+.16,1.54,1.63,outside-.075,outside+.04,7)
    for i in range(18):
        x=12.12+i*.268
        scene.box(x,x+.268,0,(i+1)*DECK/18,-1.91,-.58,2+i%4,"wall stair")
    scene.box(16.944,18.09,0,DECK,-2.30,-.58,6,"wall stair landing")


def gatehouse(scene):
    l,r=-2.56,2.56
    z0,z1=-4.04,-2.16
    for x in (l,-.84,.84,r):
        for z in (z0,z1):
            scene.box(x-.16,x+.16,DECK,DECK+.13,z-.15,z+.15,9,"column foot")
            scene.box(x-.105,x+.105,DECK+.13,4.84,z-.107,z+.107,16,"wood column")
    for z in (z0,z1):
        scene.box(l-.22,r+.22,4.58,4.79,z-.132,z+.132,17,"lintel beam")
        for x in (-1.70,1.70):
            scene.box(x-.72,x+.72,DECK+.19,4.55,z-.055,z+.055,20,"gatehouse screen")
            for offset in (-.47,-.24,0,.24,.47):
                scene.box(x+offset-.024,x+offset+.024,3.98,4.53,z-.089,z+.089,18)
            scene.box(x-.73,x+.73,3.94,4.01,z-.09,z+.09,17)
        scene.box(-.66,.66,3.97,4.55,z-.018,z+.018,15,"shaded lookout")
        for j in range(6):
            x=-.51+j*.201
            scene.box(x-.024,x+.024,4.00,4.49,z-.072,z+.072,18)
    for x in (l,r):
        scene.box(x-.09,x+.09,3.58,4.66,z0+.10,z1-.10,21,"timber gable panel")
    middle,half_depth=-3.10,1.60
    sections=[-3.09,-2.82,-2.55,2.55,2.82,3.09]
    def ridge_height(x,t):
        return 5.7-.88*t**.86+max(0,(abs(x)-2.54)/.55)*.115*t*t
    for side in (-1,1):
        for row in range(12):
            t0,t1=row/12,(row+1)/12
            u,v=middle+side*half_depth*t0,middle+side*half_depth*t1
            for j,(a,b) in enumerate(zip(sections,sections[1:])):
                top=[(a,ridge_height(a,t0),u),(b,ridge_height(b,t0),u),
                     (b,ridge_height(b,t1),v),(a,ridge_height(a,t1),v)]
                scene.solid([(x,y-.06,z) for x,y,z in top],top,23+(row+j)%3,"roof tile course")
            for j in range(25):
                x=-2.94+j*.245
                h0,h1=ridge_height(x,t0),ridge_height(x,t1)
                seam=[(x-.022,h0+.024,u),(x+.022,h0+.024,u),
                      (x+.022,h1+.026,v),(x-.022,h1+.026,v)]
                scene.face(seam[::-1] if side>0 else seam,22+(j+row)%3)
        for j in range(20):
            x=-2.86+j*.30
            h=ridge_height(x,1)
            z=middle+side*(half_depth-.026)
            scene.box(x-.042,x+.042,h-.17,h-.027,z-.047,z+.047,17)
    scene.box(-3.04,3.04,5.65,5.74,middle-.075,middle+.075,22,"roof ridge")
    for side in (-1,1):
        x=side*3.05
        scene.box(x-.12,x+.12,5.69,5.83,middle-.065,middle+.065,24,"ridge end")


def ground(scene,rng):
    scene.box(-34,34,-.25,-.018,-36,24,27)
    # Low coastal ridges sit well behind the wall and give the wide shot a horizon.
    for layer,(z,base,phase) in enumerate(((-42,4.3,.4),(-33,2.7,1.6))):
        previous=None
        for j in range(19):
            x=-47+j*5.2
            h=base+1.20*math.sin(j*.84+phase)+.56*math.sin(j*1.75+.8)
            top=(x,h,z+math.sin(j*.64+phase)*2.1)
            foot=(x,-.03,z+7.3+math.sin(j*.89+phase)*2)
            if previous:
                a,b=previous
                c=37+j%3 if layer==0 else 34+j%3
                scene.face([a,b,foot],c)
                scene.face([a,foot,top],c)
            previous=(top,foot)
    scene.box(-12,12,-.018,-.005,-4.34,8.76,8)
    for j in range(24):
        z=-4.30+j*.54
        for i in range(-13,13):
            x=i*.87+(j%2)*.41
            scene.box(x+.026,x+.847,-.016,rng.uniform(-.004,.008),z,z+.516,rng.choice((0,1,2,3,5)))
    for side in (-1,1):
        for x in range(2,23):
            a,b=sorted((side*x,side*(x+1)))
            scene.box(a+.019,b-.013,-.014,.012,-1.94,-1.49,6+x%2)
    for _ in range(32):
        x=rng.uniform(-21,21)
        z=rng.choice((-1,1))*rng.uniform(1.3,2.7)-1.65
        if abs(x)<1.8 and z>-.95:
            continue
        w=rng.uniform(.10,.33)
        scene.box(x,x+w,0,rng.uniform(.026,.086),z,z+.13+rng.uniform(.02,.14),rng.choice((5,8,10,11,12)))
    # Quiet outer silhouettes and lateral yards behind the fighting.
    for x,z in ((-18,-11.5),(-12.5,-14.5),(-8,-17),(11.1,-16),(17.5,-11.8),(23,-12),(-26,9),(26.4,10.8)):
        span=rng.uniform(2.45,3.35)
        base=rng.uniform(1.35,2.16)
        a,b=x-span/2,x+span/2
        scene.box(a,b,0,base,z-.92,z+.92,20)
        for side in (-1,1):
            edge=z+1.15*side
            roof=[(a-.23,base+.65,z),(b+.23,base+.65,z),
                  (b+.23,base-.04,edge),(a-.23,base-.04,edge)]
            scene.face(roof[::-1] if side>0 else roof,23)
        scene.box(a,b,.43,.49,z+.916,z+.96,17)


def write_runtime_bounds(path,scene,leaf):
    hinges=[(GATE_X-GATE_HALF_HINGES,GATE_Y,GATE_Z),(GATE_X+GATE_HALF_HINGES,GATE_Y,GATE_Z)]
    boxes=[]
    for part in scene.bounds:
        lo,hi=part["min"][:],part["max"][:]
        lo[0]+=GATE_X
        hi[0]+=GATE_X
        if part["name"]=="wall core":
            # Include the independently faceted face stones.
            lo[2]-=.07
            hi[2]+=.07
        if part["name"]=="roof tile course":
            hi[1]+=.035
        boxes.append(lo+hi)
    for side,(x,y,z) in zip((1,-1),hinges):
        vertices=[(x+side*a,y+b,z+side*c) for a,b,c in leaf.positions]
        boxes.append([fn(p[k] for p in vertices) for fn in (min,max) for k in range(3)])

    def vector(values):
        return "{"+",".join(f"{v:.6f}" for v in values)+"}"

    lines=["-- Generated by build_future_fort.py in world H.",
           "return {hinges={"+",".join(map(vector,hinges))+"},boxes={"]
    lines.extend(" "+vector(b)+"," for b in boxes)
    lines.append("}}")
    path.parent.mkdir(parents=True,exist_ok=True)
    path.write_text("\n".join(lines)+"\n",encoding="ascii",newline="\n")


def build(output,leaf_output,bounds,solids):
    scene=ScenicMesh()
    rng=random.Random(64321)
    wall_flanks(scene,rng)
    gateway(scene)
    platforms(scene,rng)
    gatehouse(scene)
    ground(scene,rng)
    count=scene.write(output)
    assert count<=45_000,count
    leaf=gate_leaf()
    leaf_count=leaf.write(leaf_output)
    write_runtime_bounds(solids,scene,leaf)
    if bounds:
        bounds.parent.mkdir(parents=True,exist_ok=True)
        bounds.write_text(json.dumps({"offsetX":90,"solids":scene.bounds},indent=2)+"\n",encoding="utf-8")
    print(f"{output.name}: {count:,} triangles, {output.stat().st_size:,} bytes, {len(scene.bounds)} measured parts, {leaf_count} leaf triangles")


if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output",type=Path,default=ROOT/"motion"/"future-gate-set.glb")
    parser.add_argument("--leaf-output",type=Path,default=ROOT/"motion"/"future-gate-leaf.glb")
    parser.add_argument("--bounds",type=Path)
    parser.add_argument("--solids-output",type=Path,default=ROOT/"FutureFortSolids.lua")
    args=parser.parse_args()
    build(args.output,args.leaf_output,args.bounds,args.solids_output)
