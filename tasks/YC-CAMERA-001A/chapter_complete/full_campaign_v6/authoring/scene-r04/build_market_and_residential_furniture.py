"""Rebuild the market display, woven room partitions and domestic stoves."""
import argparse
from collections import Counter
import json
from pathlib import Path

import numpy as np
from PIL import Image

from build_hall_and_dock_joinery import batch_asset
from build_props import Asset, GAME, finish, maps, surface, write_bbmodel
from build_quality_props import pin
from build_road_props import pack_charts
from install_farm_terraces import compact


DISPLAY, SHORT, LONG, STOVE = "market-display","bamboo-divider-short","bamboo-divider-long","domestic-cookstove"
DISPLAY_ID = "market-stall-01-display"
NORTH, SOUTH = "north-house-01","south-house-01"
PATHS = {key:f"furniture-source/{key}.glb" for key in (DISPLAY,SHORT,LONG,STOVE)}
PLACEMENTS = {DISPLAY_ID:(DISPLAY,(66.77036,.06,78.73642))}
SCALES = {}
for house,x,z in ((NORTH,58.89003,29.37158),(SOUTH,81.21243,82.24044)):
    for suffix,dx,dz,length,source in (
        ("e-front",1.35,1.12,1.02,SHORT),("w-front",-1.35,1.125,1.01,SHORT),
        ("e-rear",1.35,-1.405,1.67,LONG),("w-rear",-1.35,-1.40,1.68,LONG)
    ):
        key = f"{house}-divider-{suffix}"
        PLACEMENTS[key] = source,(x+dx,.18,z+dz)
        SCALES[key] = np.array([1,1,length/(1.015 if source==SHORT else 1.675)])
    PLACEMENTS[f"{house}-cookstove"] = STOVE,(x+2.45,.18,z-1.395)
BATCHES = {
    "tactical-scene":(tuple(PLACEMENTS),64),
    "explore-market":((DISPLAY_ID,),120),
    "explore-north-homes":(tuple(key for key in PLACEMENTS if key.startswith(NORTH)),112),
    "explore-south-homes":(tuple(key for key in PLACEMENTS if key.startswith(SOUTH)),112),
}
MARKER = "ycMarketHomeFurniture"
PROFILE = {
    DISPLAY:(.0047,.0019,.041,.011,.020),
    SHORT:(.0039,.0016,.027,.010,.018),
    LONG:(.0039,.0016,.027,.010,.018),
    STOVE:(.0062,.0024,.036,.014,.025),
}
PACK = {name:(512,(150,135,120,105,94,86,78,70,62,56,48,42,36)) for name in PATHS}
PACK[SHORT] = (512,(190,180,170,160,150,135,120))
surface.MATERIALS.update({
    "stall-wood":((135,96,63),.89,"wood"),
    "stall-worn":((152,111,73),.84,"wood"),
    "stall-shadow":((109,73,45),.92,"wood"),
    "furniture-peg":((99,61,35),.92,"wood"),
    "divider-frame":((119,82,51),.91,"wood"),
    "divider-dark":((101,72,45),.94,"wood"),
    "woven-rush":((168,142,100),.95,"cloth"),
    "stove-clay":((134,106,84),.96,"stone"),
    "stove-earth":((114,88,67),.96,"stone"),
    "stove-light":((147,122,94),.96,"stone"),
    "stove-plaster":((164,142,111),.91,"stone"),
    "stove-soot":((76,63,51),.97,"stone"),
    "stove-iron":((73,66,57),.75,"stone"),
})
BOX = [(0,1,2,3),(4,7,6,5),(0,4,5,1),(1,5,6,2),(2,6,7,3),(3,7,4,0)]


def display():
    a = Asset(DISPLAY,(1.82,.51,.46))
    for z,role in ((-.116,"stall-wood"),(.116,"stall-worn")):
        a.box(f"Long top board at {z:+.3f}",(0,.483,z),(1.82,.054,.228),role)
    for x in (-1,1):
        for z in (-1,1):
            points = [(x*xx+dx,y,z*zz+dz) for xx,zz,y in ((.812,.161,0),(.757,.145,.462))
                      for dx,dz in ((-.034,-.032),(.034,-.032),(.034,.032),(-.034,.032))]
            label = f"{x:+d}:{z:+d}"
            a.add("Splayed grounded leg "+label,points,BOX,"stall-wood")
            a.box("Pinned apron joint "+label,(x*.775,.431,z*.177),(.019,.021,.014),"furniture-peg")
        a.box(f"Shelf end bearer {x:+d}",(x*.792,.125,0),(.068,.043,.298),"stall-shadow")
        a.box(f"Apron end return {x:+d}",(x*.759,.427,0),(.04,.065,.288),"stall-wood")
    for z in (-.147,.147):
        a.box(f"Long apron {z:+.3f}",(0,.425,z),(1.56,.061,.045),"stall-wood")
        a.box(f"Shelf runner {z:+.3f}",(0,.138,z),(1.62,.034,.039),"stall-shadow")
    a.box("Central under-top bearer",(0,.438,0),(.067,.062,.322),"stall-shadow")
    for i in range(9):
        a.box(f"Lower rack plank {i+1}",((i-4)*.175,.158,0),(.172,.028,.342),
              ("stall-wood","stall-shadow","stall-worn")[i%3])
    return a


def divider(name,length):
    a = Asset(name,(.10,.88,length))
    z = length/2-.038
    a.box("Worn full-length head rail",(0,.850,0),(.100,.060,length),"divider-frame")
    a.box("Raised bottom rail",(0,.112,0),(.083,.080,length-.083),"divider-dark")
    for sign in (-1,1):
        a.box(f"Grounded end stile {sign}",(0,.418,sign*z),(.086,.836,.076),"divider-frame")
        a.box(f"Woven split bamboo bay {sign}",(0,.485,sign*(length/4-.017)),
              (.035,.672,length/2-.087),"woven-rush")
        for y in (.125,.819):
            for x in (-1,1):
                a.box(f"Peg end {sign}:{x}:{y}",(x*.044,y,sign*z),(.010,.023,.022),"furniture-peg")
    a.box("Smaller middle stile",(0,.487,0),(.069,.682,.046),"divider-frame")
    return a


def stove():
    a = Asset(STOVE,(.66,.47,.99))
    a.box("Grounded dressed plinth",(0,.025,0),(.660,.050,.990),"stove-plaster")
    a.box("Recessed firebrick floor",(0,.064,.102),(.377,.032,.770),"stove-soot")
    a.box("Sooted chamber back",(0,.154,-.321),(.355,.199,.239),"stove-soot")
    for sign in (-1,1):
        a.box(f"Load bearing side core {sign}",(sign*.247,.161,-.009),(.159,.224,.951),"stove-earth")
        a.box(f"Sooted inner return {sign}",(sign*.168,.161,.089),(.017,.199,.638),"stove-soot")
        for i in range(4):
            y = .077+i*.054
            joins = (-.484,-.211,.098,.484) if i%2 else (-.484,-.114,.255,.484)
            for j,(lo,hi) in enumerate(zip(joins,joins[1:])):
                a.box(f"Side {sign} brick course {i+1}:{j+1}",(sign*.319,y,(lo+hi)/2),
                      (.022,.051,hi-lo-.008),("stove-clay","stove-light","stove-earth")[(i+j)%3])
            a.box(f"Front exposed jamb {sign}:{i+1}",(sign*.248,y,.483),
                  (.151,.051,.024),("stove-clay","stove-earth","stove-light")[i%3])
    a.box("Stone lintel across firebox",(0,.281,.444),(.634,.072,.101),"stove-soot")
    a.box("Pale cooktop slab",(0,.334,-.011),(.654,.052,.946),"stove-plaster")
    pin(a,"Cast iron pot-seat ring",(0,.361,.097),.221,.010,"stove-iron",24)
    pin(a,"Removable seated iron disk",(0,.370,.097),.194,.009,"stove-soot",24)
    a.box("Low brick fireback inner bed",(0,.408,-.414),(.615,.104,.126),"stove-earth")
    for i,span in enumerate(((-.324,-.112,.123,.324),(-.324,-.165,.036,.238,.324))):
        for j,(left,right) in enumerate(zip(span,span[1:])):
            a.box(f"Fireback face brick {i+1}:{j+1}",((left+right)/2,.396+i*.047,-.421),
                  (right-left-.005,.046,.143),("stove-clay","stove-earth","stove-light")[(i+j)%3])
    a.box("Continuous fireback cap",(0,.460,-.421),(.648,.020,.147),"stove-plaster")
    return a


def forms():
    return (display(),divider(SHORT,1.015),divider(LONG,1.675),stove())


def white(work):
    for form in forms():
        folder = work/form.name
        folder.mkdir(parents=True,exist_ok=True)
        write_bbmodel(form,folder/"white.bbmodel")
        source = {"id":form.name,"size":form.size,"parts":form.parts,"bakeProfile":PROFILE[form.name]}
        model = surface.Geometry()
        for part in form.parts:
            edges = Counter(tuple(sorted((face[i-1],v))) for face in part["faces"] for i,v in enumerate(face))
            assert all(n==2 for n in edges.values()),part["name"]
            for face in part["faces"]:
                model.face([part["vertices"][i] for i in face],"bdb6a9")
        relative = Path(PATHS[form.name])
        path = work.parent/"white-assets"/relative
        path.parent.mkdir(parents=True,exist_ok=True)
        model.export(path)
        (folder/"white-mesh.json").write_text(json.dumps(source),encoding="utf-8")


def unwrap(work):
    for key,relative in PATHS.items():
        preview = work.parent/"white-assets"/relative
        white_bytes = preview.read_bytes()
        maps(work,(key,),PATHS,PACK,lambda *_:None,pack_charts)
        checker = work.parent/"checker-assets"/relative
        checker.parent.mkdir(parents=True,exist_ok=True)
        checker.write_bytes(preview.read_bytes())
        preview.write_bytes(white_bytes)


def scale_part(model,scale):
    for mesh in model.d["meshes"]:
        for primitive in mesh["primitives"]:
            for key,factors in (("POSITION",scale),("NORMAL",1/scale),("TANGENT",scale)):
                attrs = primitive["attributes"]
                if key not in attrs:
                    continue
                value = model.read(attrs[key])
                value[:,:3] *= factors
                if key!="POSITION":
                    value[:,:3] /= np.linalg.norm(value[:,:3],axis=1)[:,None]
                attrs[key] = model.acc(value,f"VEC{value.shape[1]}")
    compact(model)


def render_attributes(source):
    return {key:np.asarray(values,dtype=np.float32)
            for key,values in surface.attributes(surface.prop_faces(source)).items()}


def distant_divider(name,length):
    """Transfer the rails and weave onto the projected high-overview surface."""
    a = Asset(name,(.10,.88,length))
    a.box("Projected wood frame and weave",(0,.44,0),a.size,"woven-rush")
    surface.PROP_ATLAS = 192
    base,orm,relief,_ = surface.prop_uvs(a,(110,94,84,74,64,56,48),pack_charts)
    part, = a.parts
    xyz = np.asarray(part["vertices"])
    wood = np.asarray(surface.MATERIALS["divider-frame"][0])
    for f,chart in zip(part["faces"],part["uvs"],strict=True):
        f = np.asarray(f)
        uv = np.asarray(chart)*surface.PROP_ATLAS
        lo = np.maximum(np.floor(uv.min(0)).astype(int)-2,0)
        hi = np.minimum(np.ceil(uv.max(0)).astype(int)+2,surface.PROP_ATLAS)
        xx,yy = np.meshgrid(np.arange(lo[0],hi[0])+.5,np.arange(lo[1],hi[1])+.5)
        if np.ptp(xyz[f,0])<.001:
            p = xyz[f][:,[1,2]]
            fit = np.linalg.lstsq(np.column_stack((uv,np.ones(len(uv)))),p,rcond=None)[0]
            y,z = np.moveaxis(np.stack((xx,yy,np.ones_like(xx)),axis=-1)@fit,-1,0)
            frame = (y<.149)|(y>.817)|(abs(z)<.024)|(length/2-abs(z)<.066)
        else:
            frame = np.ones_like(xx,dtype=bool)
        region = np.s_[lo[1]:hi[1],lo[0]:hi[0]]
        colors = base[region]
        texture = colors[frame].mean(axis=-1)
        colors[frame] = np.clip(wood+(texture-texture.mean())[:,None]*.27,0,255).astype(np.uint8)
        relief[region][frame] *= .35
    normal = surface.encoded_normal(relief,.31)
    return {"attributes":render_attributes({"id":name,"parts":a.parts}),
            "size":a.size,"old_triangles":10,"pictures":[Image.fromarray(x) for x in (base,orm,normal)]}


def finalize(work,baseline):
    finish(work,tuple(PATHS),PATHS)
    for stage in ("white-assets","checker-assets","candidate-assets"):
        folder = work.parent/stage
        originals = {name:(folder/relative).read_bytes() for name,relative in PATHS.items()}
        for key,(name,_) in PLACEMENTS.items():
            path = folder/"models"/(key+".glb")
            path.parent.mkdir(parents=True,exist_ok=True)
            path.write_bytes(originals[name])
            if key in SCALES:
                model = surface.GLB(path)
                scale_part(model,SCALES[key])
                model.save(path)
    data = {}
    for form in forms():
        folder = work/form.name
        record = json.loads((folder/"mesh.json").read_bytes())
        record["parts"] = [part for part in record["parts"] if part["role"]!="furniture-peg"]
        data[form.name] = {
            "attributes":render_attributes(record),
            "size":form.size,"old_triangles":48 if form.name==STOVE else 10,
            "pictures":[Image.open(folder/f"{name}.png").convert("RGB") for name in ("basecolor","orm","normal")]}
        if form.name==STOVE:
            # The overview shows the opening, outer cookplate and raised back.
            # Side brick relief and the inner disk are subpixel there.
            record["parts"] = [part for part in record["parts"]
                               if not part["name"].startswith(("Side ","Removable seated iron disk",
                                   "Front exposed jamb ","Fireback face brick ","Sooted inner return "))]
            distant_stove = dict(data[STOVE],attributes=render_attributes(record))
    output = work.parent/"candidate-assets"
    for batch,(slots,tile) in BATCHES.items():
        relative = Path("scene_new")/(batch+".glb")
        scene = surface.GLB(baseline/relative)
        assert MARKER not in scene.d["asset"].get("extras",{}),relative
        inputs = dict(data)
        if batch=="tactical-scene":
            inputs.update({STOVE:distant_stove,SHORT:distant_divider(SHORT,1.015),
                           LONG:distant_divider(LONG,1.675)})
        batch_asset(scene,slots,inputs,tile,PLACEMENTS,SCALES,MARKER)
        path = output/relative
        path.parent.mkdir(parents=True,exist_ok=True)
        scene.save(path)


if __name__=="__main__":
    cli=argparse.ArgumentParser(description=__doc__)
    cli.add_argument("stage",choices=("white","maps","finish"))
    cli.add_argument("--work",type=Path,required=True)
    cli.add_argument("--baseline",type=Path,default=GAME)
    options=cli.parse_args()
    if options.stage=="finish":
        finalize(options.work,options.baseline)
    else:
        {"white":white,"maps":unwrap}[options.stage](options.work)
