"""Make the market side-wall counter a grounded, furnished, editable mesh."""
import argparse
import base64
from copy import copy
import io
import json
import math
from pathlib import Path

import numpy as np
from PIL import Image

from build_field_tool_rack import BATCH, COLLISION, MAP, PLAN, assemble, bent, rotation
from build_market_stall_frames import ring
from build_props import Asset, GAME, finish, maps, surface, write_bbmodel
from build_road_props import join_rings, pack_charts, spin
from build_layout import lua
from plant_north_courtyards import floor_height

KEY = "B-SHELF"
PATH = Path("scene_new/layout_r02/B-SHELF.glb")
BASE = (65.31, 0, 74.67)
YAW = -90
PLACEMENT = {KEY: (1, BASE, BASE, YAW)}
POSTS = (-.462, .462)
BEARINGS = (-.205, .205)
SIZE = (1.15, 1.05, .60)
TOP = .773
LOWER = .217
STONE_CROWN = .056
STONE_HALF_X, STONE_HALF_Z = .058, .054
SURFACES = {
    "side-counter-oak": ((116, 85, 58), .88, "wood"),
    "side-counter-board": ((139, 102, 69), .87, "wood"),
    "side-counter-end": ((125, 96, 73), .90, "wood"),
    "side-counter-stone": ((129, 127, 113), .96, "stone"),
    "side-counter-glaze": ((100, 106, 69), .58, "stone"),
    "side-counter-brownware": ((134, 104, 75), .86, "stone"),
    "side-counter-wicker": ((165, 128, 80), .94, "cloth"),
    "side-counter-bound": ((117, 91, 59), .96, "cloth"),
    "side-counter-linen": ((164, 153, 130), .96, "cloth"),
    "side-counter-indigo": ((87, 105, 125), .95, "cloth"),
    "side-counter-parcel": ((138, 117, 83), .96, "cloth"),
}
surface.MATERIALS.update(SURFACES)


def supports():
    land=surface.GLB(GAME/"quality_models/land.glb")
    indices=land.d["meshes"][0]["primitives"][0]
    vertices=land.read(indices["attributes"]["POSITION"])
    triangles=vertices[land.read(indices["indices"]).reshape(-1,3)] if "indices" in indices else vertices.reshape(-1,3,3)
    xy=triangles[:,:,[0,2]]
    around=((xy.min(1)<[65.8,75.4])&(xy.max(1)>[64.9,73.9])).all(1)
    triangles=triangles[around]
    a,b,c=triangles.transpose(1,0,2)
    u,v=b-a,c-a
    planar=abs(u[:,0]*v[:,2]-u[:,2]*v[:,0])>1e-9
    triangles=triangles[planar]
    result={}
    turn=rotation(YAW)
    for x in POSTS:
        for z in BEARINGS:
            footprint=np.array([(x+dx,0,z+dz)
                               for dx in np.linspace(-STONE_HALF_X,STONE_HALF_X,9)
                               for dz in np.linspace(-STONE_HALF_Z,STONE_HALF_Z,9)])@turn+BASE
            height=floor_height(triangles,footprint[:,[0,2]])
            assert np.isfinite(height).all()
            bottom=float(height.min())-.0012
            assert max(height)-bottom<.005
            result[x,z]={"sole":bottom,"ground_min":float(height.min()),"ground_max":float(height.max())}
    return result


def shaped(asset,name,x,z,profile,material,bevel=.009):
    rings=[ring(x,z,y,w,depth,min(bevel,min(w,depth)*.2)) for y,w,depth in profile]
    join_rings(asset,name,rings,material)


def frame(asset,grounds):
    for (x,z),ground in grounds.items():
        k=f"{x:+.3f}/{z:+.3f}"
        shaped(asset,f"Dressed corner footing {k}",x,z,
               ((ground["sole"],.112,.103),(.009,.119,.110),(.047,.109,.101),(STONE_CROWN,.097,.091)),
               "side-counter-stone")
        shaped(asset,f"Tapered oak upright {k}",x,z,
               ((.052,.073,.073),(.082,.087,.084),(.271,.085,.081),(.720,.084,.085),(.760,.070,.078)),
               "side-counter-oak",.006)
        if z < 0:
            for y in (.219,.676):
                asset.box(f"Visible oak peg {k}/{y}",(x,y,z-.042),(.025,.035,.015),"side-counter-end")
    for i,(z,depth) in enumerate(((-.202,.184),(-.011,.191),(.188,.193)),1):
        shaped(asset,f"Independent top board {i}",0,z,
               ((TOP-.056,1.125,depth-.010),(TOP-.047,1.150,depth),
                (TOP-.009,1.150,depth),(TOP,1.135,depth-.008)),"side-counter-board")
    for i,z in enumerate((-.145,0,.145),1):
        shaped(asset,f"Lower stock board {i}",0,z,
               ((LOWER-.034,.952,.141),(LOWER-.028,.964,.143),(LOWER,.957,.139)),"side-counter-end")
    for z in BEARINGS:
        asset.box(f"Long upper apron {z}",(0,.683,z),(1.010,.079,.060),"side-counter-oak")
        asset.box(f"Lower plank bearer {z}",(0,.176,z*.79),(1.008,.049,.051),"side-counter-oak")
    for x in POSTS:
        asset.box(f"Cross brace below counter {x}",(x,.680,0),(.061,.072,.356),"side-counter-oak")
        asset.box(f"Rear edge bow stop {x}",(x,.800,.252),(.051,.093,.056),"side-counter-end")
    asset.box("Back raised edge behind goods",(0,.802,.251),(1.047,.068,.047),"side-counter-oak")
    asset.box("Lower plank rear stop",(0,.240,.215),(.928,.058,.047),"side-counter-oak")


def merchandise(asset):
    spin(asset,"Hand-thrown tea jar",(-.370,TOP-.001,.034),
         [(0,.083,.082),(.011,.093,.090),(.065,.112,.107),(.139,.122,.116),
          (.185,.112,.108),(.221,.086,.083),(.236,.074,.072)],"side-counter-glaze",14)
    spin(asset,"Wooden jar lid",(-.370,TOP+.231,.034),
         [(0,.080,.077),(.008,.088,.084),(.024,.084,.082),(.030,.073,.070)],"side-counter-end",14)
    spin(asset,"Shallow woven tray",(.013,TOP-.001,-.021),
         [(0,.147,.114),(.012,.191,.142),(.036,.208,.153),(.058,.216,.154),
          (.061,.203,.144),(.040,.183,.129),(.018,.158,.106)],"side-counter-wicker",16)
    spin(asset,"Dark tray lip with folded binding",(.013,TOP-.001,-.021),
         [(.040,.208,.150),(.051,.217,.155),(.061,.212,.155),(.064,.200,.146)],
         "side-counter-bound",16,closed=True)
    for i,(x,offset,w,d,material) in enumerate((
        (.016,.021,.268,.154,"side-counter-linen"),
        (.009,.047,.235,.141,"side-counter-indigo"),
        (-.011,.062,.209,.110,"side-counter-indigo"),
    ),1):
        floor=TOP+offset
        shaped(asset,f"Folded cloth {i}",x,-.039+.010*i,
               ((floor-.006,w*.94,d*.95),(floor+.004,w,d),(floor+.021,w*.94,d*.91)),
               material,.018)
    bowl=[(0,.049,.047),(.012,.057,.055),(.041,.083,.080),(.055,.089,.086),
          (.057,.080,.077),(.042,.072,.069),(.019,.042,.040)]
    spin(asset,"Small hollow measuring bowl",(.396,TOP-.001,-.122),bowl,"side-counter-brownware",14)
    shaped(asset,"Lower tied market parcel",.263,-.032,
           ((LOWER-.001,.224,.150),(LOWER+.018,.243,.174),(LOWER+.111,.228,.159),(LOWER+.124,.197,.139)),
           "side-counter-parcel",.020)
    for pts in (
        ((.263,.238,-.124),(.263,.325,-.120),(.262,.346,-.100),(.263,.347,.034),(.263,.328,.058),(.263,.239,.058)),
        ((.146,.239,-.030),(.148,.324,-.030),(.165,.344,-.030),(.354,.343,-.030),(.380,.325,-.030),(.382,.239,-.030)),
    ):
        bent(asset,"Parcel cord",pts,.006,"side-counter-bound",5)
    bent(asset,"Tied parcel lay",[(.247,.344,-.028),(.247,.366,-.052),(.271,.365,-.053),
         (.279,.348,-.023),(.264,.344,-.022)],.006,"side-counter-bound",5,closed=True)


def model():
    asset=Asset(KEY,SIZE)
    frame(asset,supports())
    merchandise(asset)
    return asset


def white(work):
    asset=model()
    root=work/KEY
    root.mkdir(parents=True,exist_ok=True)
    path=root/"white.bbmodel"
    editable=copy(asset)
    editable.parts=[]
    for part in asset.parts:
        faces=[]
        for face in part["faces"]:
            if len(face)<=4:
                faces.append(face)
            else:
                faces.extend((face[0],face[i],face[i+1]) for i in range(1,len(face)-1))
        editable.parts.append({**part,"faces":faces})
    write_bbmodel(editable,path)
    data=json.loads(path.read_bytes())
    buff=io.BytesIO()
    Image.new("RGB",(16,16),(218,214,205)).save(buff,"PNG")
    data["textures"]=[{"name":"Clay","id":"0","uuid":"2d944ade-c35f-50ef-9812-63b35a7685f6",
        "width":16,"height":16,"uv_width":16,"uv_height":16,"mode":"bitmap","saved":True,
        "source":"data:image/png;base64,"+base64.b64encode(buff.getvalue()).decode("ascii")}]
    for entry in data["elements"]:
        for face in entry["faces"].values():
            face["texture"]=0
    path.write_text(json.dumps(data,ensure_ascii=False),encoding="utf8")
    parts={"id":KEY,"size":asset.size,"parts":asset.parts,"bakeProfile":(.0031,.00065,.012,.0058,.012)}
    (root/"white-mesh.json").write_text(json.dumps(parts,ensure_ascii=False),encoding="utf8")


def contact(_):
    ground=supports()
    return {KEY:{
        "support_points":324,
        "stone_soles_H":[v["sole"] for v in ground.values()],
        "ground_range_H":[min(v["ground_min"] for v in ground.values()),max(v["ground_max"] for v in ground.values())],
        "layout_center":list(BASE),"body_width_H":1.15,"body_depth_H":.588,"counter_height_H":TOP,
    }}


def install_source(baseline,target):
    boxes=([x,.352,z,.114,.726,.113] for x in POSTS for z in BEARINGS)
    shapes=[*boxes,[0,.185,0,.965,.062,.428],[0,.716,0,1.148,.113,.570],
           [0,.800,.251,1.048,.077,.056],[.260,.282,-.033,.239,.131,.179],
           [-.370,.904,.034,.224,.266,.218],[.013,.812,-.020,.425,.082,.310],
           [.396,.800,-.122,.178,.057,.170]]
    spec={"id":KEY,"pos":list(BASE),"yaw":YAW,"zone":"village","scale":1,
          "path":PATH.as_posix(),"boxes":shapes}
    layout=(baseline/MAP).read_text(encoding="utf8")
    lo=layout.index('{["id"]="B-SHELF"')
    hi=layout.index(',{["id"]="C-SHED"',lo)
    (target/MAP).write_text(layout[:lo]+lua(spec)+layout[hi:],encoding="utf8")
    plan=(baseline/PLAN).read_text(encoding="utf8")
    src,=[p for p in json.loads(plan)["placements"] if p["id"]==KEY]
    src.update(base_y=BASE[1],size=list(SIZE),collision=shapes)
    rows=plan.splitlines()
    i,=[i for i,v in enumerate(rows) if '"id":"B-SHELF"' in v]
    rows[i]="    "+json.dumps(src,ensure_ascii=False,separators=(",",":"))+","
    path=target/PLAN
    path.parent.mkdir(parents=True,exist_ok=True)
    path.write_text("\n".join(rows)+"\n",encoding="utf8")
    old=(baseline/COLLISION).read_bytes()
    marker=b'["D-RACK"]=true}'
    assert old.count(marker)==1
    (target/COLLISION).write_bytes(old.replace(marker,b'["D-RACK"]=true,["B-SHELF"]=true}'))


if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("stage",choices=("white","maps","finish"))
    parser.add_argument("--work",type=Path,required=True)
    parser.add_argument("--baseline",type=Path,default=GAME)
    parser.add_argument("--output",type=Path)
    args=parser.parse_args()
    if args.stage=="white":
        white(args.work)
    elif args.stage=="maps":
        (args.work.parent/"white-assets"/PATH).parent.mkdir(parents=True,exist_ok=True)
        surface.PAD=2
        maps(args.work,(KEY,),{KEY:PATH.as_posix()},
             settings={KEY:(512,(154,142,128,114,102,90,80,70,61,53,45,35,27))},
             details=lambda *_:None,packer=pack_charts)
    else:
        assert args.output and args.baseline.resolve()!=args.output.resolve()
        finish(args.work,(KEY,),{KEY:PATH.as_posix()},runtime_sizes=(512,256,256))
        assemble(args.work,args.baseline,args.output,asset_id=KEY,placements=PLACEMENT,
                 measure=contact,revision="yongchangMarketSideCounter")
        install_source(args.baseline,args.output)
