"""Make the two irrigated beds and the existing F1 channel on surveyed boundaries."""
import argparse
import json
import math
from pathlib import Path

from PIL import Image

from build_props import GAME, Asset, finish, maps, np, surface, write_bbmodel
from build_road_props import pack_charts


WEST,EAST,DITCH,RICE=("paddy-west","paddy-east","paddy-channel","paddy-rice")
KEYS=(WEST,EAST,DITCH,RICE)
PATHS={key:f"scene_new/props_r04/{key}.glb" for key in KEYS}
ATLAS={
    WEST:(1024,(70,60,50,44,36,32,26,22)),
    EAST:(1024,(64,54,48,40,34,30,24,20)),
    DITCH:(1024,(84,74,64,56,48,40,36,30)),
    RICE:(512,(1000,900,800,700,600,500,400)),
}
ORIGIN=np.array((143,0,93),dtype=float)
surface.MATERIALS.update({
    "paddy-damp":((111,94,65),.93,"stone"),
    "paddy-wall":((128,108,76),.94,"stone"),
    "paddy-coping":((142,141,123),.91,"stone"),
    "paddy-mud":((91,83,56),.83,"stone"),
    "paddy-water":((93,109,77),.57,"stone"),
    "paddy-drain-water":((84,103,82),.48,"stone"),
    "rice-leaf":((124,138,66),.91,"cloth"),
    "rice-shade":((101,116,57),.92,"cloth"),
    "rice-tip":((142,142,68),.88,"cloth"),
    "rice-panicle":((165,138,71),.91,"wood"),
})
original_paint=surface.paint


def paint(role,w,h,density,seed):
    base,orm,relief=original_paint(role,w,h,density,seed)
    y,x=np.indices((h,w),dtype=np.float32)/density
    if "water" in role:
        wash=np.sin(x*7.1+y*3.6+np.cos(y*5.3))*.6+np.cos(y*3.2-x*1.4)*.4
        base=np.rint(np.clip(base.astype(float)*.55+.45*base.mean(axis=(0,1))+
                             (wash*7)[...,None],0,255)).astype("uint8")
        relief=wash*.14
    elif role.startswith("paddy-"):
        stain=np.sin(x*5.1+y*7.8+seed*.39)*np.cos(y*12.4-seed)
        base=np.rint(np.clip(base.astype(float)+(stain*7)[...,None],0,255)).astype("uint8")
        relief+=stain*.26
    return base,orm,relief


surface.paint=paint


def polygon(points):
    return np.asarray(points,dtype=float)-ORIGIN[[0,2]]


def inset(points,width):
    edges=np.roll(points,-1,axis=0)-points
    normals=np.column_stack((-edges[:,1],edges[:,0]))
    if np.sum(points[:,0]*np.roll(points[:,1],-1)-np.roll(points[:,0],-1)*points[:,1])<0:
        normals*=-1
    normals/=np.linalg.norm(normals,axis=1,keepdims=True)
    previous=np.roll(normals,1,axis=0)
    d=(1+(previous*normals).sum(axis=1))[:,None]
    return points+width*(previous+normals)/d


def solid_strip(asset,label,sections,role,physics):
    """A closed strip with a top profile. Keep its visible triangles as contact data."""
    top=[point for section in sections for point in section]
    width=len(sections[0])
    n=len(top)
    faces=[]
    for j in range(len(sections)-1):
        for k in range(width-1):
            i=j*width+k
            face=(i,i+width,i+width+1,i+1)
            if np.cross(np.asarray(top[face[1]])-top[face[0]],
                        np.asarray(top[face[2]])-top[face[0]])[1]<0:
                face=face[::-1]
            faces.extend(((face[0],face[1],face[2]),(face[0],face[2],face[3])))
    if physics is not None:
        physics.extend([top[i] for i in f] for f in faces)
    boundary={}
    for f in faces:
        for a,b in zip(f,f[1:]+f[:1]):
            if (b,a) in boundary:
                boundary.pop((b,a))
            else:
                boundary[a,b]=True
    faces.extend(tuple(i+n for i in f[::-1]) for f in faces[:])
    faces.extend((b,a,a+n,b+n) for a,b in boundary)
    bottom=[(x,-.018,z) for x,_,z in top]
    asset.add(label,top+bottom,faces,role)


def ground(asset,label,points,y,role,physics=None):
    vertices=[(x,y,z) for x,z in points]
    center=np.asarray(vertices).mean(0).tolist()
    n=len(vertices)
    cap=[(n,i,(i+1)%n) for i in range(n)]
    if np.cross(np.array(vertices[0])-center,np.array(vertices[1])-center)[1]<0:
        cap=[f[::-1] for f in cap]
    asset.add(label,vertices+[center],cap,role)
    if physics is not None:
        physics.extend([asset.parts[-1]["vertices"][i] for i in f] for f in cap)


def x_span(poly,x):
    a,b=poly,np.roll(poly,-1,axis=0)
    z=[]
    for p,q in zip(a,b):
        if min(p[0],q[0])<=x<=max(p[0],q[0]) and abs(p[0]-q[0])>1e-7:
            z.append(p[1]+(q[1]-p[1])*(x-p[0])/(q[0]-p[0]))
    return min(z),max(z)


def field(key,points,seed):
    extent=np.ptp(points,axis=0)
    asset=Asset(key,(float(extent[0]),.14,float(extent[1])))
    physics=[]
    inner=inset(points,.32)
    shoulder=inset(points,.13)
    ground(asset,"Irrigated silt floor",points,.008,"paddy-mud",physics)
    ground(asset,"Standing water inside the banks",inset(points,.275),.027,"paddy-water")
    for i,j in zip(range(len(points)),np.roll(np.arange(len(points)),-1)):
        bands=(points,shoulder,inner)
        heights=(.010,.091,.021)
        lengths=np.linalg.norm(points[i]-points[j])
        steps=math.ceil(lengths/.96)
        stations=[]
        for t in np.linspace(0,1,steps+1):
            stations.append([(float(p[0]),height,float(p[1]))
                             for band,height in zip(bands,heights)
                             for p in [band[i]+(band[j]-band[i])*t]])
        solid_strip(asset,f"Packed earthen bank {i+1}",stations,"paddy-wall",physics)
    rng=np.random.default_rng(seed)
    placements=[]
    for row,x in enumerate(np.arange(float(inner[:,0].min())+.42,float(inner[:,0].max())-.34,.73)):
        spans=[x_span(inner,x+d) for d in (-.19,0,.19)]
        low=max(a for a,_ in spans)+.08
        high=min(b for _,b in spans)-.08
        if high-low<.42:
            continue
        tops=(.028,.053,.028)
        stations=[[(x+d,h,z) for d,h in zip((-.19,0,.19),tops)]
                  for z in np.linspace(low,high,math.ceil((high-low)/.96)+1)]
        solid_strip(asset,f"Planting ridge {row+1}",stations,"paddy-damp",physics)
        for z in np.arange(low+.21+(row%2)*.09,high-.16,.53):
            offset=float(rng.uniform(-.095,.095))
            root=.053-abs(offset)*(.025/.19)-.007
            placements.append((float(x+offset),root,float(z+rng.uniform(-.065,.065)),
                               float(rng.uniform(-math.pi,math.pi)),float(rng.uniform(.80,1.15))))
    return asset,physics,placements


def channel(source):
    edge=polygon(source)
    side1=list(edge[:5])
    side2=list(edge[5:][::-1])
    side2.insert(3,side2[2]+(side2[3]-side2[2])*.82)
    asset=Asset(DITCH,(38,.17,5))
    physics=[]
    stations=[]
    rng=np.random.default_rng(1560)
    for a,b,c,d in zip(side1,side1[1:],side2,side2[1:]):
        n=math.ceil(max(np.linalg.norm(a-b),np.linalg.norm(c-d))/.96)
        for t in np.linspace(0,1,n+1):
            p=a+(b-a)*t
            q=c+(d-c)*t
            if stations and np.linalg.norm(p-stations[-1][0])<1e-7:
                continue
            stations.append((p,q))
    def section(t,h):
        return [(float(s[0]),h,float(s[1])) for p,q in stations for s in [p+(q-p)*t]]
    banks=((0,.011),(.14,.123),(.30,.032),(.70,.032),(.86,.123),(1,.011))
    coordinates=[section(t,h) for t,h in banks]
    solid_strip(asset,"North compacted shoulder",[list(b) for b in zip(*coordinates[:3])],"paddy-wall",physics)
    solid_strip(asset,"South compacted shoulder",[list(b) for b in zip(*coordinates[-3:])],"paddy-wall",physics)
    canal=[]
    solid_strip(asset,"Muted water in the shallow channel",
                [list(b) for b in zip(section(.22,.048),section(.78,.048))],"paddy-drain-water",canal)
    physics.extend([(x,y-.020,z) for x,y,z in face] for face in canal)
    def stone(name,x,z,w,h,d):
        asset.box(name,(x,.06,z),(w,h,d),"paddy-coping")
        crown=asset.parts[-1]["vertices"][4:]
        physics.extend(([crown[0],crown[3],crown[2]],[crown[0],crown[2],crown[1]]))
    for i in (1,len(stations)-3):
        p,q=stations[i]
        at=p+(q-p)*.5
        stone(f"Recessed end sill {i}",float(at[0]),float(at[1]),
              .15,.104,float(np.linalg.norm(q-p)*.80))
    for i in range(4,len(stations)-4,6):
        p,q=stations[i]
        at=p+(q-p)*(.245 if i%4 else .77)
        width=float(rng.uniform(.11,.17))
        stone(f"Set bank stone {i}",float(at[0]),float(at[1]),.14,.075,width)
    return asset,physics


def rice():
    asset=Asset(RICE,(.43,.52,.43))
    for blade in range(6):
        angle=blade*math.tau/6+.20*math.sin(blade)
        d=np.array((math.cos(angle),math.sin(angle)))
        side=np.array((-d[1],d[0]))
        reach=.125+(blade%3)*.037
        height=.30+(blade%3)*.045
        points=[]
        for radius,y,width in ((.015,0,.015),(.055,height*.65,.027),(reach,height,.012)):
            for p in (d*radius-side*width*.5,d*radius+side*width*.5):
                points.append((float(p[0]),y,float(p[1])))
        tip=d*(reach*1.19)
        points.append((float(tip[0]),height-.068,float(tip[1])))
        asset.add(f"Bent leaf {blade+1}",points,
                  [(0,1,3,2),(2,3,5,4),(4,5,6)],
                  ("rice-leaf","rice-shade","rice-tip")[blade%3])
    for i,angle in enumerate((1.2,3.65)):
        d=np.array((math.cos(angle),math.sin(angle)))
        side=np.array((-d[1],d[0]))
        points=[]
        for reach,y,w in ((.024,.21,.008),(.065,.421,.024),(.132,.438,.029),(.178,.349,.021)):
            for p in (d*reach-side*w*.5,d*reach+side*w*.5):
                points.append((float(p[0]),y,float(p[1])))
        asset.add(f"Drooping rice panicle {i+1}",points,
                  [(0,1,3,2),(2,3,5,4),(4,5,7,6)],"rice-panicle")
    return asset


def inputs():
    source=json.loads((GAME.parents[2]/"YC-012A/source/MAP007.json").read_bytes())
    addition=json.loads((GAME/"authoring/map-r02/layout-r02-additions.json").read_bytes())
    plots=[]
    for i,key in enumerate((WEST,EAST),1):
        coordinates=source["openLots"][f"farm-fields-0{i}"]["shapeH"]["coordinates"][0][:-1]
        plots.append((key,polygon(coordinates)))
    ditch=next(row["polygon"] for row in addition["surfaces"] if row["id"]=="F1")
    return plots,ditch


def white_images(asset,filename):
    positions,normals=[],[]
    for part in asset.parts:
        v=np.asarray(part["vertices"])
        for face in part["faces"]:
            for i in range(1,len(face)-1):
                a,b,c=v[[face[0],face[i],face[i+1]]]
                norm=surface.unit(np.cross(b-a,c-a))
                positions.extend((a,b,c))
                normals.extend([norm]*3)
    model=surface.GLB()
    model.d["nodes"]=[{"mesh":0}]
    model.d["materials"]=[{"doubleSided":asset.name==RICE,
        "pbrMetallicRoughness":{"baseColorFactor":[.66,.63,.57,1],"roughnessFactor":.92,"metallicFactor":0}}]
    attrs={key:model.acc(values,"VEC3") for key,values in (("POSITION",positions),("NORMAL",normals))}
    model.d["meshes"]=[{"primitives":[{"attributes":attrs,"material":0}]}]
    model.save(filename)


def emit_parts(work):
    plots,ditch=inputs()
    data={"origin":ORIGIN.tolist(),"surfaces":[],"plantings":[]}
    assets=[]
    for i,(key,points) in enumerate(plots):
        asset,walk,crops=field(key,points,1556+i)
        data["surfaces"].extend(walk)
        data["plantings"].extend(crops)
        assets.append(asset)
    asset,walk=channel(ditch)
    data["surfaces"].extend(walk)
    assets.extend((asset,rice()))
    (work.parent/"field-geometry.json").write_text(json.dumps(data),encoding="utf8")
    for asset in assets:
        out=work/asset.name
        out.mkdir(parents=True,exist_ok=True)
        preview=work.parent/"white-assets"/PATHS[asset.name]
        preview.parent.mkdir(parents=True,exist_ok=True)
        write_bbmodel(asset,out/"white.bbmodel")
        white_images(asset,preview)
        profile=(.002,.00035,.014,.005,.013) if asset.name==RICE else (.006,.0031,.030,.017,.035)
        (out/"white-mesh.json").write_text(json.dumps({
            "id":asset.name,"size":asset.size,"parts":asset.parts,"bakeProfile":profile
        }),encoding="utf8")


def set_double_sided(path):
    model=surface.GLB(path)
    model.d["materials"][0]["doubleSided"]=True
    model.save(path)


def unwrap(work):
    root=work.parent
    neutral={path:(root/"white-assets"/path).read_bytes() for path in PATHS.values()}
    maps(work,KEYS,PATHS,ATLAS,lambda source,pixels: None,pack_charts)
    for path,original in neutral.items():
        checker=root/"checker-assets"/path
        checker.parent.mkdir(parents=True,exist_ok=True)
        preview=root/"white-assets"/path
        checker.write_bytes(preview.read_bytes())
        preview.write_bytes(original)
    set_double_sided(root/"checker-assets"/PATHS[RICE])


if __name__=="__main__":
    cli=argparse.ArgumentParser(description=__doc__)
    cli.add_argument("stage",choices=("white","maps","finish"))
    cli.add_argument("--work",type=Path,required=True)
    args=cli.parse_args()
    if args.stage=="white":
        emit_parts(args.work)
    elif args.stage=="maps":
        unwrap(args.work)
    else:
        finish(args.work,KEYS,PATHS)
        set_double_sided(args.work.parent/"candidate-assets"/PATHS[RICE])
