"""Author the courtyard bed and three distinct crop growth sets."""

import argparse
import json
import math
from pathlib import Path

import numpy as np

from build_props import Asset, finish, maps, surface, write_bbmodel
from build_road_props import cord, join_rings, pack_charts, spin


surface.MATERIALS.update({
    "court-soil": ((110, 83, 58), .98, "stone"),
    "court-loam": ((124, 94, 70), .97, "stone"),
    "court-wet": ((95, 82, 62), .93, "stone"),
    "court-wood": ((128, 94, 62), .93, "wood"),
    "court-wood-end": ((103, 77, 51), .94, "wood"),
    "court-stem": ((100, 126, 68), .87, "wood"),
    "court-green-dark": ((73, 107, 52), .89, "cloth"),
    "court-green": ((95, 135, 64), .87, "cloth"),
    "court-green-light": ((132, 156, 82), .88, "cloth"),
    "court-rice": ((113, 140, 73), .88, "cloth"),
    "court-rice-shoot": ((134, 154, 73), .90, "cloth"),
    "court-rice-grain": ((171, 145, 86), .91, "cloth"),
    "court-citrus-wood": ((105, 85, 56), .90, "wood"),
    "court-citrus-leaf": ((72, 106, 59), .79, "cloth"),
    "court-citrus-fruit": ((197, 117, 52), .71, "wood"),
})


def bed():
    asset=Asset("courtyard-bed",(1.08,.185,.94))
    asset.box("Soil contained inside the edging",(0,.057,0),(1.080,.136,.956),"court-soil")
    for s in (-1,1):
        for y in (.043,.122):
            asset.box("Lengthwise weathered board",(s*.554,y,0),(.062,.072,1.010),"court-wood")
            asset.box("End board",(0,y,s*.486),(1.050,.072,.058),"court-wood")
        for z in (-.483,.483):
            spin(asset,"Chamfered corner stake",(s*.552,0,z),
                 [(.003,.025,.025),(.159,.035,.035),(.185,.027,.027)],
                 "court-wood-end",8,offset=math.pi/8)
    for x in (-.302,0,.302):
        spin(asset,"Rounded hand-raked soil row",(x,.102,0),
             [(-.452,.11,.022),(-.389,.127,.028),(.375,.127,.027),(.450,.092,.023)],
             "court-loam",8,"Z")
    # Preserve bed centers, but give the player's .54 H footprint room in both aisles.
    for part in asset.parts:
        part["vertices"]=[(x*(1.08/1.18),y,z*(.94/1.05)) for x,y,z in part["vertices"]]
    return asset


def blade(asset,name,base,yaw,reach,rise,width,role,stations=5):
    """A closed faceted ribbon with a raised central vein and tapered ends."""
    radial=np.array((math.cos(yaw),0,math.sin(yaw)))
    lateral=np.array((-math.sin(yaw),0,math.cos(yaw)))
    up=np.array((0,1,0))
    base=np.asarray(base)
    rings=[]
    for t in np.linspace(0,1,stations):
        half=width*(.10+.90*math.sin(math.pi*t)**.72)*.5
        center=base+radial*reach*t+up*(rise*math.sin(t*1.85))
        ridge=.003+half*.14
        rings.append([center-lateral*half,center+up*ridge,
                      center+lateral*half,center-up*.003])
    join_rings(asset,name,rings,role)


def greens(key,stage):
    asset=Asset(key,(.94,.34,.76))
    colors=("court-green-dark","court-green","court-green-light")
    for row,x in enumerate((-.300,0,.300)):
        for z in (-.236,.236):
            count=2+stage
            for leaf in range(count):
                phase=leaf*math.tau/count+row*.47+(z>.0)*.76
                blade(asset,"Petiolate leaf",(x,.125,z),phase,.063+stage*.028,
                      .029+stage*.037+(leaf%2)*.012,.030+stage*.022,
                      colors[(leaf+row)%len(colors)],4 if stage==1 else 5)
    return asset


def rice(key,stage):
    asset=Asset(key,(.94,.68,.83))
    if stage>=2:
        for x in (-.15,.15):
            spin(asset,"Damp furrow between planted rows",(x,.124,0),
                 [(-.423,.033,.004),(-.352,.061,.007),(.278,.064,.006),(.422,.042,.003)],
                 "court-wet",8,"Z")
    for row,x in enumerate((-.304,0,.304)):
        for z in (-.226,.226):
            for side in range(3):
                angle=side*2.30+row*.35+(z>0)*.58
                blade(asset,"Narrow rice flag leaf",(x,.126,z),angle,.081+.019*stage,
                      .075+.056*stage,.012+.005*stage,
                      "court-rice-shoot" if stage==1 or side%2 else "court-rice",4)
            if stage==3:
                for side in (-1,1):
                    lower=(x+side*.018,.127,z)
                    elbow=(x+side*.041,.452+row*.012,z+side*.012)
                    neck=(x+side*.071,.506+row*.012,z+side*.034)
                    arch=(x+side*.102,.495+row*.012,z+side*.052)
                    tip=(x+side*.137,.434+row*.012,z+side*.070)
                    cord(asset,"Rice culm",lower,elbow,.0071,.0041,"court-stem",6)
                    cord(asset,"Panicle stem",elbow,neck,.0044,.004,"court-rice",6)
                    cord(asset,"Curved panicle spine",neck,arch,.006,.004,"court-rice-grain",5)
                    cord(asset,"Curved panicle spine",arch,tip,.005,.0025,"court-rice-grain",5)
                    for p,t in enumerate((0,.36,.72)):
                        origin=np.asarray(arch)*(1-t)+np.asarray(tip)*t
                        end=origin+[side*.012,-.030+p*.006,(p%2-.5)*.023]
                        cord(asset,"Hanging grains",origin,end,.010-p*.0016,.0055,"court-rice-grain",5)
    return asset


def citrus(key,stage):
    asset=Asset(key,(.86,.75,.78))
    crown=.25+stage*.127
    fork=(.014,crown-.124-.016*stage,.016)
    cord(asset,"Citrus trunk",(.012,.126,-.007),fork,.023+.002*stage,.017,"court-citrus-wood",8)
    for j in range(3+stage):
        angle=j*math.tau/(3+stage)+.36
        radial=np.array((math.cos(angle),0,math.sin(angle)))
        twig=np.array(fork)+radial*(.099+.046*stage)+[0,.043+(j%3)*.031,0]
        cord(asset,"Open scaffold branch",fork,twig,.011,.005,"court-citrus-wood",7)
        for i in range((2,4,5)[stage-1]):
            start=np.array(fork)+(twig-np.array(fork))*(.50+i*.105)
            turn=(-.96,.82,.26,-.42,1.27)[i]
            blade(asset,"Layered oval citrus foliage",start,angle+turn,
                  .115+.009*stage,.061+(i%2)*.021,.063+.011*stage,
                  "court-citrus-leaf" if i%3 else "court-green",4)
        if stage==3 and j!=4:
            fruit=twig-radial*.016+[0,-.062,0]
            cord(asset,"Fruit stalk",twig,fruit+[0,.025,0],.0046,.0039,"court-stem",6)
            spin(asset,"Faceted ripe orange",tuple(fruit),
                 [(-.039,.015,.015),(-.031,.034,.034),(-.005,.042,.041),
                  (.022,.033,.034),(.036,.014,.014)],"court-citrus-fruit",8)
    return asset


CROPS={"greens":greens,"rice":rice,"citrus":citrus}
KEYS=("courtyard-bed",*(f"{kind}-{stage}" for kind in CROPS for stage in range(1,4)))
PATHS={key:f"scene_new/garden/{key}.glb" for key in KEYS}


def white(work):
    (work.parent/"white-assets/scene_new/garden").mkdir(parents=True,exist_ok=True)
    for key in KEYS:
        if key=="courtyard-bed":
            asset=bed()
        else:
            kind,stage=key.split("-")
            asset=CROPS[kind](key,int(stage))
        folder=work/key
        folder.mkdir(parents=True,exist_ok=True)
        write_bbmodel(asset,folder/"white.bbmodel")
        data={"id":key,"size":asset.size,"parts":asset.parts,
              "bakeProfile":(.00105,.00045,.017,.0027,.0058)}
        (folder/"white-mesh.json").write_text(json.dumps(data),encoding="utf-8")


if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("stage",choices=("white","maps","finish"))
    parser.add_argument("--work",type=Path,required=True)
    args=parser.parse_args()
    if args.stage=="white":
        white(args.work)
    elif args.stage=="maps":
        densities=(570,490,420,365,310,270,230,195,160,130,112,96,82,70)
        maps(args.work,KEYS,PATHS,{key:(1024 if key=="rice-3" else 512,densities) for key in KEYS},
             lambda source,base:None,pack_charts)
    else:
        finish(args.work,KEYS,PATHS)
