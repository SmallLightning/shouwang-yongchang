"""Build an open handcart at the existing granary unloading slot."""
import argparse
from collections import Counter
import json
import math
from pathlib import Path

from PIL import Image

from build_props import Asset, finish, maps, np, surface, write_bbmodel
from build_quality_props import sack
from build_road_props import pack_charts
from build_roof_flues import export_white


KEY="granary-handcart"
ASSET="scene_new/props_r04/granary-handcart.glb"
BATCH=Path("scene_new/static-decor.glb")
PATHS={KEY:ASSET}
old_paint=surface.paint
surface.MATERIALS.update({
    "cart-board":((134,99,65),.86,"wood"),
    "cart-rail":((116,84,51),.89,"wood"),
    "cart-axle":((87,65,46),.90,"wood"),
    "cart-end-grain":((151,114,75),.88,"wood"),
    "cart-iron":((73,76,72),.75,"stone"),
    "cart-rubbed-iron":((107,106,94),.77,"stone"),
    "cart-rope":((155,129,84),.94,"cloth"),
})


def paint(role,w,h,density,seed):
    color,orm,relief=old_paint(role,w,h,density,seed)
    if role in ("cart-iron","cart-rubbed-iron"):
        orm[:,:,2]=128
    if role in ("cart-board","cart-rail","cart-end-grain"):
        y,x=np.indices((h,w))/density
        season=np.sin(9*x+.9*np.sin(14*y+seed))*.55
        fibers=np.sin(72*y+2.1*np.sin(x*6.2)+seed*1.9)*.45
        stains=3*np.sin(x*13.3+seed*.71)*np.cos(y*9.1)
        tint=7*(season+fibers)+stains
        color=np.rint(np.clip(color.astype(float)+tint[...,None],0,255)).astype("uint8")
        relief+=(season+fibers)*.24
    return color,orm,relief


surface.paint=paint


def beam(asset,name,a,b,w,d,role):
    a,b=np.asarray(a),np.asarray(b)
    f=surface.unit(b-a)
    sideways=np.array((0,0,1.))
    side=surface.unit(sideways-f*np.dot(sideways,f))
    across=surface.unit(np.cross(side,f))
    points=[]
    for end in (a,b):
        points.extend(tuple(end+side*s*d*.5+across*u*w*.5)
                      for s,u in ((-1,-1),(-1,1),(1,1),(1,-1)))
    faces=[(3,2,1,0),(4,5,6,7)]
    faces.extend((i,(i+1)%4,(i+1)%4+4,i+4) for i in range(4))
    asset.add(name,points,faces,role)


def wheel_part(asset,name,x,y,z,inner,outer,depth,role,sections=20):
    vertices=[]
    for face in (-1,1):
        for radius in (outer,inner):
            vertices.extend((x+radius*math.cos(t),y+radius*math.sin(t),z+face*depth*.5)
                            for t in (i*math.tau/sections for i in range(sections)))
    faces=[]
    n=sections
    for i in range(n):
        j=(i+1)%n
        faces.extend(((i,j,j+2*n,i+2*n),(j+n,i+n,i+3*n,j+3*n),
            (i+2*n,j+2*n,j+3*n,i+3*n),(j,i,i+n,j+n)))
    asset.add(name,vertices,faces,role)


def axle_pin(asset,name,x,y,z,r,depth,role,n=10):
    vertices=[(x+r*math.cos(i*math.tau/n),y+r*math.sin(i*math.tau/n),z+side*depth*.5)
              for side in (-1,1) for i in range(n)]
    faces=[tuple(reversed(range(n))),tuple(range(n,n*2))]
    faces.extend((i,(i+1)%n,(i+1)%n+n,i+n) for i in range(n))
    asset.add(name,vertices,faces,role)


def make(floor):
    asset=Asset(KEY,(1.68,.87,1.02))
    boxes=[]
    pivot_x=.040
    radius=.314
    height=floor+radius
    for j,z in enumerate((-.419,.419)):
        wheel_part(asset,f"Felloe {j+1}",pivot_x,height,z,.245,.302,.084,"cart-rail")
        wheel_part(asset,f"Forged tyre {j+1}",pivot_x,height,z,.300,radius,.095,"cart-iron")
        axle_pin(asset,f"Main wheel hub {j+1}",pivot_x,height,z,.095,.146,"cart-end-grain")
        axle_pin(asset,f"Locking washer {j+1}",pivot_x,height,z+math.copysign(.076,z),.059,.022,"cart-rubbed-iron")
        for i in range(8):
            theta=i*math.tau/8
            def spoke(r):
                return (pivot_x+r*math.cos(theta),height+r*math.sin(theta),z)
            beam(asset,f"Wheel {j+1} keyed spoke {i+1}",spoke(.079),spoke(.253),.047,.051,"cart-board")
        boxes.append((pivot_x,height,z,.61,.628,.115))
    axle_pin(asset,"Continuous axle beam",pivot_x,height,0,.061,.96,"cart-axle")
    for z in (-.250,.250):
        asset.box("Longitudinal underframe",(0,.370,z),(1.016,.12,.108),"cart-rail")
        asset.box("Axle cradle",(pivot_x,.337,z),(.25,.132,.121),"cart-axle")
    for i,z in enumerate((-.256,-.128,0,.128,.256)):
        asset.box(f"Loading bed plank {i+1}",(-.022,.439,z),(.957,.052,.120),"cart-board")
    for x in (-.461,.454):
        asset.box("Cross frame under the load",(x,.379,0),(.093,.119,.666),"cart-rail")
        for z in (-.288,.288):
            asset.box("Corner mortise post",(x,.574,z),(.081,.318,.076),"cart-rail")
            asset.box("Visible capped end grain",(x,.733,z),(.083,.024,.079),"cart-end-grain")
    for z in (-.302,.302):
        for y in (.530,.644):
            asset.box("Long slatted side rail",(-.001,y,z),(.963,.059,.052),"cart-rail")
        asset.box("Middle rail support",(.011,.569,z),(.054,.233,.048),"cart-board")
    for x in (-.471,.467):
        for y in (.530,.644):
            asset.box("Slatted end gate",(x,y,0),(.055,.055,.575),"cart-rail")
    boxes.append((-.012,.549,0,.994,.40,.656))
    for sign in (-1,1):
        track=[(.300,.402,sign*.234),(.694,.481,sign*.216),(1.122,.551,sign*.235)]
        for j,(a,b) in enumerate(zip(track,track[1:])):
            beam(asset,"Scarfed handle shaft",a,b,.066,.073,"cart-board" if j else "cart-rail")
            ax,ay,az=a; bx,by,bz=b
            planar=math.hypot(bx-ax,bz-az)
            yaw=math.degrees(math.atan2(az-bz,bx-ax))
            boxes.append(((ax+bx)/2,(ay+by)/2,(az+bz)/2,planar+.010,.064,.074,yaw,(by-ay)/planar))
        for x,y in ((.441,.433),(.480,.441),(.515,.448)):
            asset.box("Lashing over handle joint",(x,y,sign*.223),(.018,.089,.087),"cart-rope")
        asset.box("Handle end shoe",(1.101,.549,sign*.235),(.054,.073,.080),"cart-end-grain")
    beam(asset,"Parked kickstand",(.406,.360,0),(.522,floor+.031,0),.078,.095,"cart-rail")
    asset.box("Foot on the unloading apron",(.540,floor+.019,0),(.134,.038,.169),"cart-end-grain")
    beam(asset,"Kickstand seat brace",(.288,.360,0),(.482,.145,0),.051,.058,"cart-axle")
    boxes.append((.467,(.35+floor)*.5,0,.157,.35-floor,.155))
    sack(asset,"Tied canvas grain sack",(-.069,.645,-.015),.649,.377,.459,-.095,"sack-flax")
    for x in (-.453,.459):
        for z in (-.304,.304):
            asset.box("Capped joinery pin",(x,.653,z),(.038,.035,.064),"cart-rubbed-iron")
    for part in asset.parts:
        edges=Counter(tuple(sorted((face[i-1],val))) for face in part["faces"] for i,val in enumerate(face))
        assert set(edges.values())=={2},part["name"]
    return asset,boxes


def triangles(path):
    model=surface.GLB(path)
    for mesh in model.d["meshes"]:
        for primitive in mesh["primitives"]:
            v=model.read(primitive["attributes"]["POSITION"])
            if "indices" in primitive:
                yield v[model.read(primitive["indices"]).reshape(-1,3)]
            else:
                yield v.reshape(-1,3,3)


def site_floor(baseline):
    from build_roof_flues import height_at
    files=("scene_new/layout_r02/map-batch.glb","scene_new/static-terrain.glb","quality_models/land.glb")
    ground=np.concatenate([t for path in files for t in triangles(baseline/path)])
    ground=ground[ground[:,:,1].max(1)<.15]
    # The placed cart rotates local +X toward world -Z, and local +Z toward +X.
    marks=[(.040,-.419),(.040,.419),(.540,0)]
    levels=[height_at(ground,103.45+.88*z,93.18-.88*x) for x,z in marks]
    assert max(levels)-min(levels)<.005
    local_y=(min(levels)-.062)/.88
    return local_y,levels


def prepare(work):
    base=work.parent/"before-assets"
    white=work.parent/"white-assets"
    local_y,levels=site_floor(base)
    asset,boxes=make(local_y)
    folder=work/KEY
    folder.mkdir(parents=True,exist_ok=True)
    path=white/ASSET
    path.parent.mkdir(parents=True,exist_ok=True)
    (folder/"white-mesh.json").write_text(json.dumps({"id":KEY,"size":asset.size,
        "parts":asset.parts,"bakeProfile":(.0048,.0019,.028,.016,.033)}),encoding="utf-8")
    write_bbmodel(asset,folder/"white.bbmodel")
    export_white(asset,path)
    src=["-- Fitted local boxes for the granary handcart. Row 7 is yaw, row 8 is grade.","return {"]
    for row in boxes:
        src.append(" {"+",".join(f"{v:.7f}" for v in row)+"},")
    (white/"GranaryCartCollision.lua").write_text("\n".join(src+["}",""]),encoding="utf-8")
    from install_farm_terraces import strip_batched
    removed=strip_batched(base,white,BATCH,("granary-stocks",))
    (work.parent/"geometry-fit.json").write_text(json.dumps({"floor_world_H":levels,
        "wheel_and_stand_base_local_H":local_y,"archive_stock_meshes_removed":removed,
        "colliders":len(boxes),"same_mount_xyz":[103.45,.062,93.18],"yaw":90,"scale":.88},indent=2),encoding="utf-8")


def unwrap(work):
    root=work.parent
    neutral=root/"white-assets"/ASSET
    data=neutral.read_bytes()
    maps(work,(KEY,),PATHS,{KEY:(1024,(220,200,176,150,130,108,96,80))},lambda a,b:None,pack_charts)
    checker=root/"checker-assets"/ASSET
    checker.parent.mkdir(parents=True,exist_ok=True)
    checker.write_bytes(neutral.read_bytes())
    neutral.write_bytes(data)


def export_finished(work):
    finish(work,(KEY,),PATHS)
    folder=work/KEY
    data=json.loads((folder/"mesh.json").read_text(encoding="utf-8"))
    pictures=[]
    for name,size in (("basecolor",768),("orm",512),("normal",512)):
        with Image.open(folder/(name+".png")) as picture:
            result=np.asarray(picture.convert("RGB").resize((size,size),Image.Resampling.LANCZOS))
        if name=="normal":
            normal=result.astype(np.float32)/127.5-1
            normal/=np.maximum(np.linalg.norm(normal,axis=2,keepdims=True),1e-6)
            result=np.rint(np.clip((normal*.5+.5)*255,0,255)).astype("uint8")
        pictures.append(result)
    surface.export(work.parent/"candidate-assets"/ASSET,
                   [(surface.attributes(surface.prop_faces(data)),pictures)])


if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("stage",choices=("white","maps","finish"))
    parser.add_argument("--work",type=Path,required=True)
    args=parser.parse_args()
    {"white":prepare,"maps":unwrap,"finish":export_finished}[args.stage](args.work)
