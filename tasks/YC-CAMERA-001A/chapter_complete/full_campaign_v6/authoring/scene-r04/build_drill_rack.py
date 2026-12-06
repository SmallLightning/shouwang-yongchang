"""Model and fit the drill-yard's wooden rack for blunt trainer props."""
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
from build_props import Asset, GAME, beam_between, finish, maps, surface, write_bbmodel
from build_road_props import join_rings, pack_charts
from build_layout import lua

KEY = "D-RACK"
PATH = Path("scene_new/layout_r02/D-RACK.glb")
BASE = (152.8, -.01185, 38.15)
YAW = -90
PLACEMENT = {KEY: (4, (152.8, 0, 38.15), BASE, YAW)}
POSTS = (-.92, .92)
BEARINGS = (-.236, .236)
STAFFS = ((-.724, 1.116, .020), (-.512, 1.061, -.012), (-.302, .974, .014))
RAIL_Y = 1.192
RAIL_HEIGHT = .110
STAFF_BASE = .212
PADS = ((.230, .198, -.131), (.672, .187, -.164))
surface.MATERIALS.update({
    "drill-post": ((106, 76, 55), .89, "wood"),
    "drill-tray": ((118, 85, 59), .90, "wood"),
    "drill-end": ((147, 108, 72), .91, "wood"),
    "drill-staff": ((147, 107, 70), .83, "wood"),
    "drill-staff-dark": ((119, 92, 64), .86, "wood"),
    "drill-stone": ((137, 134, 119), .96, "stone"),
    "drill-wicker": ((155, 113, 70), .96, "cloth"),
    "drill-wicker-outer": ((103, 76, 52), .96, "cloth"),
    "drill-lash": ((170, 127, 77), .96, "cloth"),
})


def plinth(asset, i, x, z):
    dimensions = ((-.004, .167, .128), (.017, .183, .147), (.061, .172, .137), (.075, .156, .125))
    join_rings(asset, f"Ground stone {i}",
               [ring(x, z, y, w, d, .013) for y, w, d in dimensions], "drill-stone")


def column(asset, side, x):
    rings = ((.12, .128, .131), (.20, .138, .136), (.751, .126, .130), (1.29, .129, .133), (1.32, .110, .113))
    join_rings(asset, f"Chamfered oak post {side}",
               [ring(x, 0, y, w, d, .011) for y, w, d in rings], "drill-post")
    asset.box(f"Wide damp-wood sole {side}", (x, .105, 0), (.143, .072, .600), "drill-tray")
    for end in (-1, 1):
        z = end*.205
        beam_between(asset, f"Diagonal sole brace {side}/{end}", (x, .123, z), (x, .347, end*.052),
                     .052, .052, "drill-post")
        asset.box(f"Visible brace tenon {side}/{end}", (x, .119, end*.288), (.031, .038, .022), "drill-end")
    beam_between(asset, f"Pegged upper corner brace {side}", (x, .934, 0),
                 (x*.784, 1.190, 0), .065, .064, "drill-post")
    for y, z in ((1.192, .070), (.192, .139)):
        asset.box(f"Shown tenon {side}/{y}", (x, y, z), (.046, .051, .026), "drill-end")


def stave(asset, idx, x, top, slant):
    low = STAFF_BASE
    assert top < RAIL_Y-RAIL_HEIGHT/2-.015
    depth = .030
    shape = ((low, .022), (low+.019, .034), (.43, .035), (.84, .032), (top-.024, .030), (top, .017))
    rings = []
    for y, radius in shape:
        xx = x + slant*(y-low)/(top-low)
        rings.append([(xx+radius*math.cos(j*math.tau/8), y, depth+radius*math.sin(j*math.tau/8))
                      for j in range(8)])
    join_rings(asset, f"Rounded wooden practice staff {idx}", rings, "drill-staff" if idx != 2 else "drill-staff-dark")
    for f, z in ((0, -.017), (1, .080)):
        asset.box(f"Lower staff stop {idx}/{f}", (x, .254, z), (.089, .078, .030), "drill-end")
    grip_x = x + slant*(.855-low)/(top-low)
    asset.box(f"Upper comb separating peg {idx}", (grip_x+.049, .855, .024), (.027, .060, .139), "drill-end")


def pad(asset, idx, x, radius, tilt):
    depth = .073
    cosine, sine = math.cos(tilt), math.sin(tilt)
    y0 = .212+radius*cosine
    def points(r, z):
        return [(x+math.cos(j*math.tau/16)*radius*r,
                 y0+math.sin(j*math.tau/16)*radius*r*cosine-z*sine,
                 depth+math.sin(j*math.tau/16)*radius*r*sine+z*cosine) for j in range(16)]
    rib = ((.74, -.034), (.96, -.026), (1., -.010), (1., .018), (.93, .035),
           (.85, .038), (.72, .038), (.59, .045), (.43, .047), (.27, .045), (.12, .051))
    join_rings(asset, f"Closed wicker practice cushion {idx}",
               [points(r, z) for r, z in rib], "drill-wicker")
    edge = ((.972, -.022), (1.018, -.013), (1.018, .022), (.971, .029))
    join_rings(asset, f"Dark woven edge binding {idx}",
               [points(r, z) for r,z in edge], "drill-wicker-outer", closed=True)
    for xoff in (-.081, .081):
        beam_between(asset, f"Chocked bottom support {idx}/{xoff}", (x+xoff, .203, .153),
                     (x+xoff, .277, .114), .049, .047, "drill-tray")
    asset.box(f"Back pad cleat {idx}", (x, .375, .015), (.258, .051, .069), "drill-end")


def model():
    asset = Asset(KEY, (2.20, 1.32, .64))
    for side, x in enumerate(POSTS, 1):
        column(asset, side, x)
        for end, z in enumerate(BEARINGS, 1):
            plinth(asset, f"{side}/{end}", x, z)
    asset.box("Pegged upper carrying rail", (0, RAIL_Y, 0), (2.20, RAIL_HEIGHT, .117), "drill-post")
    asset.box("Supported lower tray beam", (0, .170, 0), (2.03, .112, .159), "drill-post")
    for i,(z,width) in enumerate(((-.110,.088),(-.017,.088),(.077,.088),(.164,.082)), 1):
        asset.box(f"Independent tray plank {i}", (0, .204, z), (1.94, .027, width), "drill-tray")
    asset.box("Raised front tray keeper", (0, .246, .164), (1.87, .049, .052), "drill-end")
    asset.box("Back rest for lightweight pads", (.430, .371, -.011), (.931, .067, .058), "drill-post")
    asset.box("Short dividing upright", (-.052, .695, .006), (.079, .955, .095), "drill-post")
    asset.box("Back cheek of upper comb", (-.502, .853, -.034), (.776, .061, .052), "drill-tray")
    for idx, (x, top, slant) in enumerate(STAFFS, 1):
        stave(asset, idx, x, top, slant)
    for idx, (x, radius, lean) in enumerate(PADS, 1):
        pad(asset, idx, x, radius, lean)
    bent(asset, "Short restraining line", [(-.052,.460,.063),(.082,.456,.129),(.229,.450,.132),
         (.436,.446,.127),(.665,.448,.131),(.818,.454,.127),(.927,.460,.064)], .010, "drill-lash")
    for post, reach, span in ((-.052,.057,.061),(.92,.087,.080)):
        for turn in (-1, 1):
            points=[(post+reach*math.cos(i*math.tau/8),.451+turn*.012+.008*math.sin(i*math.tau/8),
                     span*math.sin(i*math.tau/8)) for i in range(8)]
            bent(asset, f"Wrapped keeper line {post}/{turn}", points, .010, "drill-lash", 5, closed=True)
    return asset


def white(work):
    asset = model()
    directory = work/KEY
    directory.mkdir(parents=True, exist_ok=True)
    blockbench = directory/"white.bbmodel"
    editable=copy(asset)
    editable.parts=[]
    for part in asset.parts:
        faces=[]
        for face in part['faces']:
            if len(face)<=4:
                faces.append(face)
            else:
                faces.extend((face[0],face[i],face[i+1]) for i in range(1,len(face)-1))
        editable.parts.append({**part,'faces':faces})
    write_bbmodel(editable, blockbench)
    doc = json.loads(blockbench.read_text(encoding="utf8"))
    pixels=io.BytesIO()
    Image.new("RGB",(16,16),(215,212,203)).save(pixels,"PNG")
    doc["textures"]=[{"name":"Clay","id":"0","uuid":"2d944ade-c35f-50ef-9812-63b35a7685f6",
        "width":16,"height":16,"uv_width":16,"uv_height":16,"mode":"bitmap","saved":True,
        "source":"data:image/png;base64,"+base64.b64encode(pixels.getvalue()).decode("ascii")}]
    for el in doc["elements"]:
        for face in el["faces"].values():
            face["texture"]=0
    blockbench.write_text(json.dumps(doc,ensure_ascii=False),encoding="utf8")
    spec={"id":KEY,"parts":asset.parts,"size":asset.size,"bakeProfile":(.0032,.00085,.014,.0065,.014)}
    (directory/"white-mesh.json").write_text(json.dumps(spec,ensure_ascii=False),encoding="utf8")


def paint(work):
    (work.parent/"white-assets"/PATH).parent.mkdir(parents=True, exist_ok=True)
    surface.PAD=2
    maps(work,(KEY,),{KEY:PATH.as_posix()},settings={KEY:(512,(135,122,110,100,90,82,74,66,58,50,42,34,27))},
         details=lambda *_:None,packer=pack_charts)


def collision_boxes():
    boxes=[[x,.094,0,.173,.196,.618] for x in POSTS]
    boxes.extend([x,.707,0,.134,1.176,.136] for x in POSTS)
    boxes.extend([[0,RAIL_Y,0,2.20,RAIL_HEIGHT,.117],[0,.199,.019,1.972,.119,.359],
                 [0,.248,.161,1.872,.054,.055],[-.505,.856,.007,.783,.070,.145],
                 [-.052,.695,.006,.079,.955,.095],
                 [.230,.421,.066,.317,.349,.104],[.672,.414,.063,.298,.336,.103]])
    boxes.extend([x+slant/2,(STAFF_BASE+top)/2,.030,.074+abs(slant),top-STAFF_BASE,.074]
                 for x,top,slant in STAFFS)
    return [[round(item,7) for item in box] for box in boxes]


def install_source(baseline,candidate):
    spec={"id":KEY,"pos":list(BASE),"yaw":YAW,"zone":"village","scale":1,
          "path":PATH.as_posix(),"boxes":collision_boxes()}
    layout=(baseline/MAP).read_text(encoding="utf8")
    lo=layout.index('{["id"]="D-RACK"')
    hi=layout.index(',{["id"]="E-BENCH"',lo)
    (candidate/MAP).write_text(layout[:lo]+lua(spec)+layout[hi:],encoding="utf8")
    plan=(baseline/PLAN).read_text(encoding="utf8")
    src,=[p for p in json.loads(plan)["placements"] if p["id"]==KEY]
    src.update(base_y=BASE[1],collision=collision_boxes())
    rows=plan.splitlines()
    i,=[i for i,v in enumerate(rows) if '"id":"D-RACK"' in v]
    rows[i]="    "+json.dumps(src,ensure_ascii=False,separators=(",",":"))+","
    path=candidate/PLAN
    path.parent.mkdir(parents=True,exist_ok=True)
    path.write_text("\n".join(rows)+"\n",encoding="utf8")
    previous=(baseline/COLLISION).read_bytes()
    marker=b'["C-SCREEN"]=true}'
    assert previous.count(marker)==1
    (candidate/COLLISION).write_bytes(previous.replace(marker,b'["C-SCREEN"]=true,["D-RACK"]=true}'))


def ground_triangles(file):
    item=surface.GLB(file)
    passes=[]
    for node in item.d["nodes"]:
        if "mesh" not in node:
            continue
        assert not any(name in node for name in ("matrix","translation","rotation","scale"))
        for prim in item.d["meshes"][node["mesh"]]["primitives"]:
            xyz=item.read(prim["attributes"]["POSITION"])
            points=xyz[item.read(prim["indices"]).reshape(-1,3)] if "indices" in prim else xyz.reshape(-1,3,3)
            xy=points[:,:,[0,2]]
            relevant=((xy.min(1)<[154,40])&(xy.max(1)>[151,37])).all(1)
            if relevant.any():
                passes.append(points[relevant])
    return np.concatenate(passes) if passes else np.empty((0,3,3))


def contact(world):
    near=world.reshape(-1,3,3)
    mask=((near[:,:,[0,2]].min(1)<[154,40])&(near[:,:,[0,2]].max(1)>[151,37])).all(1)
    candidates=np.concatenate((ground_triangles(GAME/"quality_models/land.glb"),
                               ground_triangles(GAME/"scene_new/static-terrain.glb"),near[mask]))
    a=candidates[:,0]
    u,v=candidates[:,1]-a,candidates[:,2]-a
    determinant=u[:,0]*v[:,2]-v[:,0]*u[:,2]
    use = np.abs(determinant)>1e-9
    a,u,v,determinant=a[use],u[use],v[use],determinant[use]
    values=[]
    for x in POSTS:
        for z in BEARINGS:
            footprint=np.array([(x+dx,-.004,z+dz) for dx in np.linspace(-.083,.083,9)
                                for dz in np.linspace(-.063,.063,9)])@rotation(YAW)+BASE
            for px,py,pz in footprint:
                det_a=((px-a[:,0])*v[:,2]-(pz-a[:,2])*v[:,0])/determinant
                det_b=(u[:,0]*(pz-a[:,2])-u[:,2]*(px-a[:,0]))/determinant
                hit=(det_a>=-1e-6)&(det_b>=-1e-6)&(det_a+det_b<=1+1e-6)
                assert hit.any()
                y=np.max((a[:,1]+det_a*u[:,1]+det_b*v[:,1])[hit])
                assert 0<=y-py<.005, (px,py,pz,y)
                values.append(float(y))
    return {KEY:{"ground_range_H":[min(values),max(values)],"stone_sole_H":BASE[1]-.004,
                 "sampled_foot_points":len(values)}}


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
        paint(args.work)
    else:
        assert args.output and args.baseline.resolve()!=args.output.resolve()
        finish(args.work,(KEY,),{KEY:PATH.as_posix()},runtime_sizes=(512,256,256))
        assemble(args.work,args.baseline,args.output,asset_id=KEY,placements=PLACEMENT,
                 measure=contact,revision="yongchangDrillRack")
        install_source(args.baseline,args.output)
