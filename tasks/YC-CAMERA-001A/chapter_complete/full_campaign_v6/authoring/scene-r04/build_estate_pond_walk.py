"""Model and texture the fixed estate basin and stepping stones."""
import argparse
from collections import Counter
import json
import math
from pathlib import Path
import re

import numpy as np

from build_estate_and_range_details import blockbench_white
from build_estate_furnishings import profile, taper
from build_props import Asset, GAME, finish, maps, surface
from build_road_props import pack_charts

POND, PATH = "estate-pond", "estate-path"
PATHS = {name: f"scene_new/garden/{name}.glb" for name in (POND, PATH)}
SURFACES = {
    "coping": ((119, 113, 100), .92, "stone"),
    "coping-warm": ((131, 121, 105), .91, "stone"),
    "coping-damp": ((106, 108, 93), .95, "stone"),
    "pond-bed": ((87, 94, 74), .97, "stone"),
    "pond-water": ((57, 91, 81), .33, "water"),
    "pond-leaf": ((87, 112, 60), .90, "leaf"),
    "pond-old-leaf": ((91, 106, 58), .92, "leaf"),
    "pond-young-leaf": ((101, 122, 67), .87, "leaf"),
    "pond-stalk": ((82, 101, 56), .94, "wood"),
    "pond-petal": ((190, 127, 127), .88, "petal"),
    "pond-heart-petal": ((223, 160, 141), .89, "petal"),
    "pond-seed": ((181, 148, 76), .93, "stone"),
    "paver-gray": ((132, 131, 120), .92, "stone"),
    "paver-ivory": ((146, 139, 121), .91, "stone"),
    "paver-cool": ((126, 131, 126), .94, "stone"),
    "paver-damp": ((127, 128, 111), .94, "stone"),
}
surface.MATERIALS.update(SURFACES)
PACK = {
    POND: (768, (220, 198, 176, 152, 128, 108, 90, 76)),
    PATH: (640, (215, 196, 174, 155, 136, 120, 100, 86, 72)),
}
BAKE = {
    POND: (.0024, .0011, .022, .006, .015),
    PATH: (.0055, .0028, .034, .011, .024),
}


def fields(layout, key):
    body = re.search(rf"L\.{key}=\{{([^}}]+)\}}", layout)[1]
    return {name.strip(): float(value) for name, value in (entry.split("=") for entry in body.split(","))}


def slab(asset, name, bounds, cuts, role, bevel, join=False):
    left, right, near, far, bottom, top = bounds
    vertices = []
    for y, inset in ((bottom, 0), (top-bevel, 0), (top, bevel)):
        x0, x1, z0, z1 = left+inset, right-inset, near+(0 if join else inset), far-inset
        a,b,c,d = cuts
        vertices.extend(((x0+a,y,z0),(x1-b,y,z0),(x1,y,z0+b),(x1,y,z1-c),
                         (x1-c,y,z1),(x0+d,y,z1),(x0,y,z1-d),(x0,y,z0+a)))
    faces = [tuple(range(8)), tuple(reversed(range(16,24)))]
    for ring in (0,8):
        for i in range(8):
            j=(i+1)%8
            face=(ring+i,ring+i+8,ring+j+8,ring+j)
            if join and ring==8:
                faces.extend((face[:3], (face[0],face[2],face[3])))
            else:
                faces.append(face)
    asset.add(name, vertices, faces, role)


def pavers(layout):
    dims=fields(layout,"path")
    width=dims["right"]-dims["left"]
    depth=dims["far"]-dims["near"]
    center=(dims["far"]+dims["near"])*.5
    result=Asset(PATH,(width,dims["top"],depth))
    roles=("paver-gray","paver-cool","paver-ivory","paver-gray","paver-damp")
    for i in range(int(dims["count"])):
        far=dims["firstEnd"]+i*dims["spacing"]
        near=max(far-dims["slab"],dims["near"])
        bounds=(-width*.5,width*.5,near-center,far-center,0,dims["top"])
        cuts=(.015+i%4*.004,.022-i%3*.003,.013+i%3*.005,.026-i%3*.003)
        slab(result,f"Worked flagstone {i+1:02d}",bounds,cuts,roles[i%len(roles)],.009,i==0)
    assert math.isclose(far,dims["far"])
    return result


def leaf(asset,name,x,y,z,r,phase,role):
    # The cleft is part of the modeled silhouette; the lip curls off the water.
    n=12
    rim=[]
    for j in range(n+1):
        a=phase+j*(math.tau-.49)/n
        radial=r*(1+.055*math.cos(j*2.36))
        rim.append((x+radial*math.cos(a),y+.010+.011*math.sin(j*1.51+phase),
                    z+radial*.91*math.sin(a)))
    top=[(x,y,z)]+rim
    k=len(top)
    vertices=top+[(u,v-.009,w) for u,v,w in top]
    faces=[]
    for j in range(1,k-1):
        faces.extend(((0,j+1,j),(k,k+j,k+j+1)))
    for j in range(k):
        p=(j+1)%k
        faces.append((j,p,k+p,k+j))
    asset.add(name,vertices,faces,role)


def petal(asset,name,x,y,z,a,rise,radius,width,role):
    u,v=math.cos(a),math.sin(a)
    def point(r,off,dy):
        return x+u*r-v*off,y+dy,z+v*r+u*off
    top=[point(.012,0,0),point(.58*radius,width,.35*rise),
         point(radius,0,rise),point(.60*radius,-width,.40*rise)]
    vertices=top+[(px,py-.007,pz) for px,py,pz in top]
    faces=[(0,1,2),(0,2,3),(4,6,5),(4,7,6)]
    faces.extend((i,i+4,(i+1)%4+4,(i+1)%4) for i in range(4))
    asset.add(name,vertices,faces,role)


def bloom(asset,index,x,z,water,height,angle,size):
    cx,cz=x+.026,z+.016
    taper(asset,f"Blossom {index} growing stalk",(x,water-.020,z),(cx,height+.013,cz),
          .011,.007,"pond-stalk",6)
    profile(asset,f"Blossom {index} calyx",(cx,height,cz),[(0,.017),(.015,.035),(.022,.031)],"pond-stalk",10)
    for row, (count,rise,radius,width,role) in enumerate((
            (8,.050,.104,.033,"pond-petal"),(6,.069,.076,.025,"pond-heart-petal"))):
        for j in range(count):
            petal(asset,f"Blossom {index} petal {row}:{j}",cx,height+.020+row*.009,cz,
                  angle+math.tau*(j+row*.4)/count,rise*size,radius*size,width*size,role)
    profile(asset,f"Blossom {index} exposed seed cup",(cx,height+.037,cz),
            [(0,.019),(.018,.029),(.024,.024)],"pond-seed",8)


def pond(layout):
    x0,x1,z0,z1=map(float,re.search(r"L\.garden=\{([^}]+)\}",layout)[1].split(","))
    a,b=(x1-x0)*.5,(z1-z0)*.5
    wall=fields(layout,"pond")
    end,side,rim,water=(wall[key] for key in ("endWidth","sideWidth","rim","water"))
    result=Asset(POND,(2*a,.398,2*b))
    result.box("Sealed masonry basin bed",(0,.019,0),(2*a-.013,.038,2*b-.013),"pond-bed")
    result.box("Calm inset water sheet",(0,water-.005,0),
               (2*(a-end+.006),.010,2*(b-side+.006)),"pond-water")
    cuts=(.011,.009,.010,.012)
    for s in (-1,1):
        xx=s*(a-end*.5)
        slab(result,f"End coping {s}",(xx-end*.5,xx+end*.5,-b,b,.012,rim),cuts,"coping-warm",.007)
        length=2*(a-end)/5
        zz=s*(b-side*.5)
        result.box(f"Dark watertight mortar course {s}",(0,.064,zz),(2*(a-end)+.007,.108,side-.012),"pond-bed")
        for i in range(5):
            x=-a+end+i*length
            bounds=(x+.002,x+length-.002,zz-side*.5,zz+side*.5,.012,rim-(i%3)*.0015)
            role=("coping","coping-damp","coping-warm")[(i+(s+1)//2)%3]
            slab(result,f"Long coping {s}:{i+1}",bounds,cuts,role,.007)
    plants=(
        (-1.092,.210,.139,.52,.3),(-.794,-.104,.197,.79,1.6),(-.382,.121,.213,.45,2.8),
        (-.060,-.188,.153,.31,3.6),(.219,.186,.150,.35,4.7),(.638,-.202,.137,.21,1.2),
        (.871,.161,.102,.16,3.4),
    )
    for i,(x,z,r,lift,phase) in enumerate(plants):
        y=water+lift*.24
        base=(x+.030,water-.010,z+.016)
        taper(result,f"Leaf stalk {i+1}",base,(x,y,z),.009,.006,"pond-stalk",6)
        leaf(result,f"Notched lotus leaf {i+1}",x,y,z,r,phase,
             ("pond-leaf","pond-old-leaf","pond-young-leaf")[i%3])
    bloom(result,1,-.93,.025,water,.23,.26,.83)
    bloom(result,2,-.19,-.112,water,.281,.64,1.02)
    x,z=.331,-.009
    taper(result,"Upright bud stalk",(x,water-.013,z),(x,.275,z),.010,.006,"pond-stalk",7)
    profile(result,"Nested green bud sepals",(x,.264,z),[(0,.012),(.020,.025),(.038,.021)],"pond-stalk",9)
    profile(result,"Closed pink bud",(x,.288,z),[(0,.018),(.013,.022),(.037,.015),(.054,.005)],"pond-petal",9)
    return result


def write_closed_white(asset,work,relative_path,bake_profile):
    folder=work/asset.name
    folder.mkdir(parents=True,exist_ok=True)
    editor=Asset(asset.name,asset.size)
    model=surface.Geometry()
    for part in asset.parts:
        edges=Counter((face[i-1],v) for face in part["faces"] for i,v in enumerate(face))
        assert all(n==1 and edges[b,a]==1 for (a,b),n in edges.items()),part["name"]
        faces=[]
        for face in part["faces"]:
            model.face([part["vertices"][i] for i in face],"c3bcac")
            if len(face)<=4:
                faces.append(face)
            else:
                faces.extend((face[0],face[j],face[j+1]) for j in range(1,len(face)-1))
        editor.parts.append(dict(part,faces=faces))
    blockbench_white(editor,folder/"white.bbmodel")
    path=work.parent/"white-assets"/relative_path
    path.parent.mkdir(parents=True,exist_ok=True)
    model.export(path)
    data={"id":asset.name,"size":asset.size,"parts":asset.parts,"bakeProfile":bake_profile}
    (folder/"white-mesh.json").write_text(json.dumps(data),encoding="utf-8")


def white(work):
    layout=(GAME/"HomeLayout.lua").read_text(encoding="utf-8")
    for asset in (pond(layout),pavers(layout)):
        write_closed_white(asset,work,PATHS[asset.name],BAKE[asset.name])


base_paint=surface.paint


def courtyard_paint(role,w,h,density,seed):
    base,orm,relief=base_paint(role,w,h,density,seed)
    py,px=np.indices((h,w),dtype=np.float32)/density
    if role=="pond-water":
        mid_x,mid_y=px.max()*.62,py.max()*.53
        radial=np.hypot((px-mid_x)*.71,(py-mid_y)*1.10)
        wave=np.cos(36*radial+1.1*np.sin(px*3-py*5))
        edge=np.minimum.reduce([px,py,px.max()-px,py.max()-py])
        shallows=np.exp(-np.maximum(edge-.030,0)*11)
        glints=(np.sin(px*5+py*3)+np.cos(px*3-py*7))*.25+.45
        spread=np.exp(-((px-mid_x)**2*.9+(py-mid_y)**2*1.4))
        soft_ripple=np.maximum(wave-.57,0)**2 * glints * spread
        tone=np.sin(px*3-py*4)*2.7+soft_ripple*13-shallows*9
        mixed=np.array((59,94,83))+tone[...,None]+shallows[...,None]*np.array((8,5,-1))
        base=np.clip(mixed,0,255).astype(np.uint8)
        orm[:,:,1]=np.clip(74+shallows*23-soft_ripple*7,0,255).astype(np.uint8)
        relief=wave*.15*spread+np.sin(py*14-px*3)*.06
    elif role.startswith(("paver","coping")):
        broad=np.sin(px*24+2*np.cos(py*19+seed*.81))*np.cos(py*16+px*14)
        grain=np.sin(px*129+py*21+seed)*np.cos(py*134+px*19)
        worn=np.exp(-((px-px.max()*.47)**2+(py-py.max()*.54)**2)*9)
        aggregate=np.maximum(broad+.31*grain-.46,0)
        tint=(broad*3.1+aggregate*12+grain*1.5+worn*3.3)
        base=np.clip(base.astype(np.float32)+tint[...,None],0,255).astype(np.uint8)
        relief+=grain*.12+broad*.23+aggregate*.23
    return base,orm,relief


def paint_leaf_veins(source,base):
    for part in source["parts"]:
        if not part["role"].endswith("leaf"):
            continue
        for face,uv in zip(part["faces"],part["uvs"]):
            if len(face)!=3 or face[0]!=0:
                continue
            root,a,b=np.asarray(uv)*source["atlasSize"]
            vein=((.47*a+.53*b)-root)
            end=.71+.1*(face[1]%3)
            x,y=np.unique(np.rint(root+np.linspace(.16,end,14)[:,None]*vein).astype(int),axis=0).T
            base[y,x]=np.clip(base[y,x].astype(int)+(13,11,4),0,255).astype(np.uint8)


def unwrap(work):
    surface.paint=courtyard_paint
    for name,rel in PATHS.items():
        white_path=work.parent/"white-assets"/rel
        white_data=white_path.read_bytes()
        maps(work,(name,),PATHS,PACK,details=paint_leaf_veins,packer=pack_charts)
        checker=work.parent/"checker-assets"/rel
        checker.parent.mkdir(parents=True,exist_ok=True)
        white_path.replace(checker)
        white_path.write_bytes(white_data)


if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("stage",choices=("white","maps","finish"))
    parser.add_argument("--work",type=Path,required=True)
    args=parser.parse_args()
    work=args.work
    if args.stage=="white":
        white(work)
    elif args.stage=="maps":
        unwrap(work)
    else:
        for asset,sizes in ((POND,(640,384,512)),(PATH,(512,256,384))):
            finish(work,(asset,),PATHS,sizes)
