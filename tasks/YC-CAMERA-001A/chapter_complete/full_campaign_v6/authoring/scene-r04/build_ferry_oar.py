"""Create the sweep oar and its fitted seat, rowlock and foot blocks."""
import argparse
import json
from pathlib import Path

import numpy as np
from PIL import Image

from build_props import Asset, finish, maps, surface, write_bbmodel
from build_heritage_wayfinding import material_maps
from build_road_props import spin, cord, pack_charts


surface.MATERIALS.update({
    "ferry-timber":((136,91,51),.90,"wood"),
    "ferry-grip":((167,121,71),.88,"wood"),
    "ferry-clamp":((79,58,41),.95,"cloth"),
    "ferry-pin":((103,75,54),.90,"wood"),
    "ferry-blade":((157,106,61),.89,"wood"),
    "ferry-wet":((100,71,47),.89,"wood"),
})


def sweep():
    a=Asset("ferry-oar",(1.78,.067,.176))
    spin(a,"Continuous tapered shaft and grip",(0,0,0),
         [(-.680,.013,.015),(-.664,.020,.020),(-.587,.018,.018),(-.33,.015,.016),
          (-.04,.022,.022),(.14,.020,.021),(.42,.018,.022),(.51,.014,.027)],
         "ferry-grip",8,"X")
    spin(a,"Chamfered blade and neck",(0,0,0),
         [(.435,.015,.020),(.497,.013,.024),(.563,.015,.035),(.660,.014,.065),
          (.761,.012,.082),(.87,.009,.085),(.96,.008,.077)],
         "ferry-blade",10,"X")
    spin(a,"Water-darkened rounded blade edge",(0,0,0),
         [(.954,.0082,.078),(.997,.008,.070),(1.044,.006,.058),
          (1.070,.004,.039),(1.083,.0035,.022)],"ferry-wet",10,"X")
    spin(a,"Leather chafe sleeve at fulcrum",(0,0,0),
         [(-.073,.024,.024),(-.067,.028,.029),(.058,.028,.029),(.067,.023,.024)],
         "ferry-clamp",8,"X")
    for x in (-.059,.054):
        spin(a,f"Bound sleeve edge {x}",(x,0,0),
             [(-.004,.028,.028),(-.003,.031,.031),(.003,.031,.031),(.004,.028,.028)],
             "road-rope",8,"X")
    return a


def seat():
    a=Asset("ferry-row-seat",(1.13,.472,.505))
    a.box("Bevel edged transverse steering bench",(0,.290,-1.085),(.742,.055,.218),"ferry-timber")
    for x in (-.294,.294):
        a.box(f"Bench knee {x}",(x,.209,-1.09),(.066,.133,.138),"ferry-timber")
        a.box(f"Bench top pin {x}",(x,.317,-1.09),(.025,.013,.030),"ferry-pin")
    a.box("Raised grip for both heels",(0,.090,-.690),(.511,.044,.106),"ferry-timber")
    a.box("Oarlock bearing base",(.492,.242,-.950),(.121,.079,.187),"ferry-timber")
    for z in (-1.006,-.894):
        cord(a,f"Oarlock fork {z}",(.500,.270,z),(.523,.475,z),.026,.020,"ferry-timber",8)
        spin(a,f"Fork rope key {z}",(.522,0,z),
             [(.391,.018,.021),(.395,.023,.023),(.420,.023,.023),(.424,.019,.020)],"road-rope",8)
    a.box("Oarlock saddle",(.515,.394,-.950),(.081,.031,.138),"ferry-clamp")
    return a


BUILDERS={"ferry-oar":sweep,"ferry-row-seat":seat}
PATHS={k:f"v3models/water/{k}.glb" for k in BUILDERS}


def white(work):
    (work.parent/"white-assets/v3models/water").mkdir(parents=True,exist_ok=True)
    for key,builder in BUILDERS.items():
        a=builder()
        folder=work/key
        folder.mkdir(parents=True,exist_ok=True)
        write_bbmodel(a,folder/"white.bbmodel")
        data={"id":key,"size":a.size,"parts":a.parts,"bakeProfile":(.0018,.00077,.024,.004,.009)}
        (folder/"white-mesh.json").write_text(json.dumps(data),encoding="utf-8")


def runtime(work):
    finish(work,BUILDERS,PATHS)
    for key in BUILDERS:
        folder=work/key
        src=json.loads((folder/"mesh.json").read_text(encoding="utf-8"))
        geometry=surface.attributes(surface.prop_faces(src))
        color=np.asarray(Image.open(folder/"basecolor.png").convert("RGB"))
        surface.export(work.parent/"candidate-assets"/PATHS[key],[(geometry,(color,*material_maps(folder,256)))])


if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("stage",choices=("white","maps","finish"))
    parser.add_argument("--work",type=Path,required=True)
    args=parser.parse_args()
    if args.stage=="white":
        white(args.work)
    elif args.stage=="maps":
        densities=(560,480,420,360,310,270,230,185,145,115,90)
        maps(args.work,BUILDERS,PATHS,{k:(512,densities) for k in BUILDERS},lambda data,base:None,pack_charts)
    else:
        runtime(args.work)
