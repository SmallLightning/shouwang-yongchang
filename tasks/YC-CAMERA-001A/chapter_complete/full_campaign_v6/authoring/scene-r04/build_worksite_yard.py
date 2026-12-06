"""Survey marker, timber barricade and drill notice fitted to existing anchors."""

import argparse
import json
from pathlib import Path

import numpy as np

from build_estate_pond_walk import write_closed_white
from build_field_supplies import loft
from build_props import Asset, beam_between, finish, maps, surface
from build_road_props import pack_charts
from restore_gable_panels import indices


SURVEY = "survey-marker"
BARRIER = "construction-barricade"
DRILL = "drill-notice"
PATHS = {
    SURVEY: "scene_new/59-survey-pole-color.glb",
    BARRIER: "scene_new/58-barricade-color.glb",
    DRILL: "v2models/MIL-DRILL-POST-01.glb",
}
PACK = {
    SURVEY: (768, (300, 268, 246, 220, 198, 178, 160, 138, 118)),
    BARRIER: (1024, (210, 190, 168, 148, 130, 112, 94, 80)),
    DRILL: (1024, (255, 228, 203, 178, 154, 132, 114, 96)),
}
BAKE = {
    SURVEY: (.0018, .0007, .024, .003, .0075),
    BARRIER: (.0035, .0016, .028, .008, .018),
    DRILL: (.0028, .0013, .028, .006, .014),
}
ENVELOPES = {
    SURVEY: ((-.06, 0, -.0475), (.06, 1.96, .0475)),
    BARRIER: ((-.82, 0, -.308), (.82, .961, .203)),
    DRILL: ((-.35, 0, -.09), (.35, 1.60, .12)),
}

surface.MATERIALS.update({
    "survey-cedar": ((141, 108, 69), .9, "wood"),
    "survey-cut": ((162, 132, 88), .89, "wood"),
    "survey-seal": ((152, 76, 56), .93, "wood"),
    "survey-lime": ((195, 175, 135), .96, "wood"),
    "yard-oak": ((131, 93, 62), .91, "wood"),
    "yard-end": ((159, 116, 78), .92, "wood"),
    "yard-cut": ((162, 132, 88), .89, "wood"),
    "yard-damp": ((102, 77, 54), .97, "wood"),
    "yard-jute": ((105, 74, 49), .96, "cloth"),
    "yard-iron": ((78, 76, 67), .83, "metal"),
    "yard-roof": ((102, 74, 54), .94, "wood"),
    "yard-pale-stone": ((152, 142, 121), .96, "stone"),
    "yard-weave": ((169, 136, 81), .96, "cloth"),
    "yard-paper": ((211, 189, 147), .96, "cloth"),
    "yard-ink": ((110, 82, 49), .97, "cloth"),
})


def vertical(asset, name, sections, role):
    rings = []
    for x, y, z, width, depth, bevel in sections:
        a, b = width / 2, depth / 2
        contour = ((-a+bevel,-b),(a-bevel,-b),(a,-b+bevel),(a,b-bevel),
                   (a-bevel,b),(-a+bevel,b),(-a,b-bevel),(-a,-b+bevel))
        rings.append([(x+dx,y,z+dz) for dx,dz in contour])
    loft(asset, name, rings, role)


def slab(asset, name, center, size, bevel, role):
    x,y,z = center
    w,h,d = size
    bevel = min(bevel,w*.17,h*.30,d*.17)
    sections = [
        (x,y-h/2,z,w-bevel,d-bevel,bevel),
        (x,y-h/2+bevel,z,w,d,bevel),
        (x,y+h/2-bevel,z,w,d,bevel),
        (x,y+h/2,z,w-bevel,d-bevel,bevel),
    ]
    vertical(asset,name,sections,role)


def survey_marker():
    asset = Asset(SURVEY,(.12,1.96,.095))
    vertical(asset,"Marked timber shaft",[(0,0,0,.071,.066,.006),(0,.07,0,.073,.067,.006),
             (0,1.78,0,.071,.065,.008),(0,1.88,0,.066,.060,.009)],"survey-cedar")
    vertical(asset,"Cut crown",[(0,1.86,0,.070,.061,.008),(0,1.91,0,.067,.060,.008),
             (0,1.96,0,.040,.039,.007)],"survey-cut")
    slab(asset,"Planted iron shoe",(0,.049,0),(.098,.098,.091),.008,"yard-iron")
    for y in (.034,.074):
        for x in (-.025,.025):
            asset.box(f"Shoe rivet {x} {y}",(x,y,.043),(.012,.012,.006),"survey-cut")
    for i,y in enumerate((.220,.444,.668,.892,1.116,1.340,1.564,1.716)):
        slab(asset,f"Inset mark {i+1}",(0,y,.032),(.058,.022,.018),.004,
             "survey-seal" if i%2 else "survey-lime")
    slab(asset,"Upper witness collar",(0,1.711,0),(.111,.047,.087),.006,"survey-cut")
    for i,y in enumerate(np.linspace(.29,1.67,16)):
        width=.024 if i%4 else .040
        asset.box(f"Chalk graduation {i+1}",(-.010,float(y),.033),(width,.005,.006),"survey-lime")
    return asset


def barricade():
    asset = Asset(BARRIER,(1.64,.961,.51))
    for station,x in enumerate((-.566,.566),1):
        for side,z in (("back",-.247),("front",.147)):
            slab(asset,f"Seat {station} {side}",(x,.049,z),(.172,.098,.107),.015,"yard-damp")
            vertical(asset,f"Trestle {station} {side}",[(x,.052,z,.128,.091,.012),
                     (x,.110,z*.94,.127,.091,.012),(x,.804,-.061+(z+.050)*.10,.111,.098,.012),
                     (x,.928,-.061+(z+.050)*.10,.108,.091,.011)],"yard-oak")
        slab(asset,f"Trestle tie {station}",(x,.324,-.053),(.104,.071,.287),.010,"yard-end")
        for y in (.813,.853,.895):
            slab(asset,f"Lashing loop {station} {y}",(x,y,-.054),(.147,.017,.201),.008,"yard-jute")
        for a,b in ((x-.068,x+.070),(x+.068,x-.070)):
            beam_between(asset,f"Cross lashing {station} {a}",(a,.797,.045),(b,.910,.044),.017,.016,"yard-jute")
    slab(asset,"Upper crossbar",(0,.865,-.052),(1.618,.139,.135),.018,"yard-oak")
    slab(asset,"Lower crossbar",(0,.365,-.041),(1.318,.102,.078),.011,"yard-damp")
    for i,x in enumerate((-.433,-.216,0,.216,.433),1):
        upper=.730-(i%3)*.016
        vertical(asset,f"Picket {i}",[(x,.187,.012,.098,.061,.008),(x,upper-.081,.012,.104,.061,.008),
                 (x,upper-.019,.012,.090,.061,.014),(x,upper,.012,.058,.052,.013)],"yard-end")
        asset.box(f"Dowel {i}",(x,.364,.045),(.030,.028,.018),"yard-damp")
    return asset


def drill_notice():
    asset = Asset(DRILL,(.70,1.60,.21))
    for i,x in enumerate((-.25,.25),1):
        slab(asset,f"Set stone {i}",(x,.052,.002),(.154,.104,.176),.010,"yard-pale-stone")
        slab(asset,f"Upright {i}",(x,.798,-.006),(.094,1.42,.100),.008,"yard-oak")
        beam_between(asset,f"Back brace {i}",(x*.43,1.008,-.040),(x,1.400,-.063),
                     .042,.030,"yard-damp")
    for i,y in enumerate((1.00,1.488),1):
        slab(asset,f"Tenoned cross rail {i}",(0,y,-.001),(.582,.072,.114),.008,"yard-end")
        for x in (-.171,.171):
            slab(asset,f"Peg {i} {x}",(x,y,.058),(.036,.047,.021),.004,"yard-cut")
    slab(asset,"Woven infill",(0,1.241,.005),(.459,.436,.052),.006,"yard-weave")
    slab(asset,"Notice paper",(0,1.257,.035),(.253,.281,.014),.002,"yard-paper")
    for i,(x,y) in enumerate(((-.108,1.379),(.108,1.379),(-.108,1.133),(.108,1.133)),1):
        asset.box(f"Paper tack {i}",(x,y,.046),(.016,.015,.010),"yard-iron")
    for i,x in enumerate((-.065,0,.065),1):
        for j,y in enumerate((1.328,1.267,1.203),1):
            asset.box(f"Ink mark {i}.{j}",(x,y,.043),(.027,.013,.002),"yard-ink")
    slab(asset,"Cap body",(0,1.544,.010),(.684,.087,.194),.013,"yard-roof")
    slab(asset,"Raised rear cap",(0,1.575,-.027),(.650,.050,.118),.010,"yard-end")
    return asset


LAYOUT = (survey_marker, barricade, drill_notice)
base_paint = surface.paint


def paint(role, w, h, density, seed):
    base,orm,relief=base_paint(role,w,h,density,seed)
    if role!="yard-weave":
        return base,orm,relief
    v,u=np.indices((h,w),dtype=np.float32)/density
    bands=np.cos(u*260)*np.cos(v*245)
    crossings=np.sign(np.cos(u*130))*np.sin(v*250)+np.sign(np.cos(v*122))*np.sin(u*250)
    gain=bands*5+crossings*3
    base=np.rint(np.clip(base.astype(float)+gain[...,None],0,255)).astype(np.uint8)
    return base,orm,relief*.40+bands*.30+crossings*.17


def white(work):
    for builder in LAYOUT:
        asset=builder()
        write_closed_white(asset,work,PATHS[asset.name],BAKE[asset.name])


def unwrap(work):
    surface.paint=paint
    root=work.parent
    white_files={p:(root/"white-assets"/p).read_bytes() for p in PATHS.values()}
    maps(work,tuple(PATHS),PATHS,PACK,details=lambda *_:None,packer=pack_charts)
    for rel,data in white_files.items():
        painted=root/"white-assets"/rel
        checker=root/"checker-assets"/rel
        checker.parent.mkdir(parents=True,exist_ok=True)
        checker.write_bytes(painted.read_bytes())
        painted.write_bytes(data)


def fitted_boxes(asset):
    keep={
        SURVEY: ("Marked timber","Cut crown","Planted iron","Upper witness"),
        BARRIER: ("Upper crossbar","Lower crossbar","Picket","Seat","Trestle"),
        DRILL: ("Set stone","Upright","Tenoned cross rail","Woven infill","Cap body","Raised rear cap"),
    }
    boxes=[]
    for part in asset.parts:
        if not part["name"].startswith(keep[asset.name]):
            continue
        xyz=np.asarray(part["vertices"])
        bounds=[]
        if asset.name==BARRIER and part["name"].startswith("Trestle ") and "tie" not in part["name"]:
            sections=xyz.reshape(-1,8,3)
            for a,b in zip(sections,sections[1:]):
                for low,high in ((0,.5),(.5,1)):
                    patch=np.vstack((a+(b-a)*low,a+(b-a)*high))
                    bounds.append((patch.min(0),patch.max(0)))
        else:
            bounds.append((xyz.min(0),xyz.max(0)))
        for lo,hi in bounds:
            boxes.append([*((lo+hi)*.5),*(hi-lo)])
    return boxes


def final(work):
    finish(work,tuple(PATHS),PATHS,(640,384,512))
    out=work.parent/"candidate-assets"
    report={}
    lua=["-- Fitted to the asset source by build_worksite_yard.py.","return {"]
    for builder,key in zip(LAYOUT,("survey","barricade","drill"),strict=True):
        asset=builder()
        glb=surface.GLB(out/PATHS[asset.name])
        primitive=glb.d["meshes"][0]["primitives"][0]
        xyz=glb.read(primitive["attributes"]["POSITION"])
        lo,hi=xyz.min(0),xyz.max(0)
        first,last=np.asarray(ENVELOPES[asset.name])
        assert abs(lo[1])<1e-6 and (lo>=first-.0003).all() and (hi<=last+.0003).all(),(asset.name,lo,hi)
        boxes=fitted_boxes(asset)
        report[asset.name]={"bounds_local_H":[lo.tolist(),hi.tolist()],
                            "triangles":len(indices(glb,primitive,len(xyz)))//3,"boxes":len(boxes)}
        lua.append(f" {key}={{")
        lua.extend("  {"+",".join(f"{v:.6f}" for v in b)+"}," for b in boxes)
        lua.append(" },")
    lua.extend(("}",""))
    (out/"WorksiteYardCollision.lua").write_text("\n".join(lua),encoding="utf8")
    (work.parent/"geometry.json").write_text(json.dumps(report,indent=2)+"\n",encoding="utf8")


if __name__=="__main__":
    cli=argparse.ArgumentParser(description=__doc__)
    cli.add_argument("stage",choices=("white","maps","finish"))
    cli.add_argument("--work",required=True,type=Path)
    args=cli.parse_args()
    {"white":white,"maps":unwrap,"finish":final}[args.stage](args.work)
