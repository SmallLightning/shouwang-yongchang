"""Produce the separate lantern assemblies and loaded trestle for the Ningcun scene."""

import argparse
from collections import Counter
import json
import math
from pathlib import Path

import numpy as np

from build_props import Asset, beam_between, finish, maps, surface, write_bbmodel
from build_quality_props import pin


HEAD="dragon-lantern-head"
BODY="dragon-lantern-body"
TAIL="dragon-lantern-tail"
LINK="dragon-silk-link"
TABLE="feast-trestle"
LANTERN="feast-lantern"
PATHS={
    HEAD:"stages/dragonhead.glb", BODY:"stages/dragon.glb", TAIL:"stages/dragon-tail.glb",
    LINK:"stages/dragon-link.glb", TABLE:"stages/table.glb", LANTERN:"stages/feast-lantern.glb",
}
SETTINGS={id:(size,(180,150,128,108,96,85,72,64,56,48,40,32,24))
          for id,size in ((HEAD,1024),(BODY,768),(TAIL,768),(LINK,512),(TABLE,1536),(LANTERN,512))}
BAKE={HEAD:(.008,.0018,.038,.014,.032),BODY:(.004,.0013,.026,.011,.026),
      TAIL:(.004,.0015,.031,.011,.028),LINK:(.004,.001,.025,.009,.020),
      TABLE:(.0034,.0012,.029,.008,.018),LANTERN:(.0035,.0009,.029,.008,.017)}
surface.MATERIALS.update({
    "lamp-silk":((184,61,43),.92,"cloth"),
    "lamp-ochre":((179,116,58),.89,"cloth"),
    "lamp-vermillion":((156,46,43),.91,"cloth"),
    "lamp-crease":((116,44,42),.93,"cloth"),
    "lamp-crown":((100,64,49),.91,"cloth"),
    "lamp-green":((80,106,81),.91,"cloth"),
    "lamp-paper":((210,184,127),.93,"cloth"),
    "lamp-eye":((47,38,38),.83,"stone"),
    "lamp-bamboo":((146,113,69),.90,"wood"),
    "lamp-grip":((81,69,56),.93,"cloth"),
    "table-oak":((133,99,66),.88,"wood"),
    "table-edge":((112,81,54),.9,"wood"),
    "table-endgrain":((151,110,67),.89,"wood"),
    "celadon":((168,176,145),.64,"stone"),
    "bowl-rim":((203,198,156),.61,"stone"),
    "stoneware":((112,96,74),.82,"stone"),
    "rice":((203,189,150),.97,"stone"),
    "greens":((105,131,68),.91,"stone"),
    "leaf-green":((83,111,59),.94,"stone"),
    "braised":((138,76,50),.86,"stone"),
    "lamp-amber":((199,117,55),.92,"cloth"),
    "lamp-shell-tan":((163,103,62),.94,"cloth"),
})


def loft(asset,name,stations,role,sides=10):
    vertices=[]
    for z,h,x,radius,rise in stations:
        vertices.extend((x+radius*math.cos(2*math.pi*j/sides),
                         h+rise*math.sin(2*math.pi*j/sides),z) for j in range(sides))
    faces=[tuple(reversed(range(sides)))]
    for k in range(len(stations)-1):
        for i in range(sides):
            j=(i+1)%sides
            a,b=k*sides+i,k*sides+j
            c,d=a+sides,b+sides
            faces.extend(((a,b,d),(a,d,c)))
    faces.append(tuple(range((len(stations)-1)*sides,len(stations)*sides)))
    asset.add(name,vertices,faces,role)


def ring(asset,name,center,radius,rise,depth,role):
    x,y,z=center
    loft(asset,name,[(z-depth*.5,y,x,radius,rise),(z+depth*.5,y,x,radius,rise)],role)


def pole(asset,y):
    for i,(lo,hi,r) in enumerate(((0,.30,.020),(.30,.65,.023),(.65,y,.017))):
        pin(asset,f"Bamboo shaft {i+1}",(0,(lo+hi)/2,0),r,hi-lo,"lamp-bamboo",8)
    pin(asset,"Woven palm binding",(0,.285,0),.029,.144,"lamp-grip",8)
    pin(asset,"Lower bamboo stop",(0,.034,0),.025,.068,"lamp-grip",8)
    pin(asset,"Top lashing",(0,y-.044,0),.031,.10,"lamp-grip",8)


def head():
    asset=Asset(HEAD,(.96,2.04,1.12))
    pole(asset,1.14)
    beam_between(asset,"Braced head support",(-.145,1.175,-.108),(.145,1.175,-.108),.04,.034,"lamp-bamboo")
    loft(asset,"Painted skull and rear frame",[
        (-.327,1.400,0,.143,.164),(-.225,1.487,0,.215,.245),(-.046,1.463,0,.250,.232),
        (.088,1.436,0,.230,.204),(.208,1.42,0,.183,.105),
    ],"lamp-silk",12)
    loft(asset,"Broad upper snout",[
        (.046,1.436,0,.228,.117),(.220,1.465,0,.192,.075),
        (.466,1.423,0,.206,.087),(.522,1.407,0,.152,.064),
    ],"lamp-vermillion",10)
    loft(asset,"Open lower jaw rim",[
        (-.050,1.267,0,.164,.095),(.097,1.213,0,.216,.082),
        (.445,1.226,0,.190,.054),(.53,1.247,0,.118,.044),
    ],"lamp-silk",10)
    loft(asset,"Open-mouth rear cloth",[
        (-.035,1.313,0,.159,.087),(.089,1.318,0,.144,.069),
    ],"lamp-eye",8)
    loft(asset,"Tongue panel",[(.062,1.264,0,.094,.019),(.388,1.273,0,.104,.020),
                              (.466,1.283,0,.063,.012)],"lamp-ochre",8)
    for sign in (-1,1):
        for side in (1,2,3):
            z=.17+side*.090
            pin(asset,f"Rolled paper tooth {sign} {side}",(sign*(.119+side*.014),1.341,z),
                .021,.067,"lamp-paper",6)
        ring(asset,f"Side cheek silk {sign}",(sign*.146,1.394,.002),.104,.137,.10,"lamp-ochre")
        # Lateral eyes are shallow stacked prisms with the black pupils facing forward.
        loft(asset,f"Eye casing {sign}",[(-.067,1.535,sign*.195,.066,.070),
                                         (.037,1.535,sign*.210,.070,.070)],"lamp-crown",8)
        loft(asset,f"Paper eye {sign}",[(.037,1.540,sign*.211,.064,.060),
                                        (.073,1.540,sign*.213,.057,.051)],"lamp-paper",8)
        loft(asset,f"Raised pupil {sign}",[(.072,1.541,sign*.221,.029,.036),
                                           (.087,1.545,sign*.224,.024,.030)],"lamp-eye",8)
        ring(asset,f"Raised painted nostril {sign}",(sign*.100,1.450,.505),.033,.027,.039,"lamp-crown")
        beam_between(asset,f"Ochre brow {sign}",(sign*.129,1.635,.037),
                     (sign*.265,1.618,.030),.037,.055,"lamp-ochre")
        beam_between(asset,f"Red silk eyebrow tip {sign}",(sign*.252,1.616,.030),
                     (sign*.325,1.66,-.053),.053,.037,"lamp-vermillion")
        beam_between(asset,f"Green paper ear {sign}",(sign*.181,1.584,-.13),
                     (sign*.358,1.658,-.201),.096,.047,"lamp-green")
        beam_between(asset,f"Primary bamboo horn {sign}",(sign*.145,1.658,-.184),
                     (sign*.198,1.928,-.268),.055,.043,"lamp-paper")
        beam_between(asset,f"Horn fork {sign}",(sign*.182,1.803,-.219),
                     (sign*.262,1.935,-.155),.029,.035,"lamp-paper")
        beam_between(asset,f"Painted whisker base {sign}",(sign*.149,1.369,.422),
                     (sign*.339,1.327,.515),.022,.021,"lamp-ochre")
        beam_between(asset,f"Painted whisker tip {sign}",(sign*.337,1.326,.514),
                     (sign*.452,1.398,.612),.015,.017,"lamp-ochre")
    ring(asset,"Rear exposed bamboo hoop",(0,1.400,-.315),.154,.172,.030,"lamp-bamboo")
    for i,(z,y) in enumerate(((-.25,1.656),(-.14,1.683),(-.040,1.665))):
        beam_between(asset,f"Paper crest {i+1}",(0,y-.046,z+.053),(0,y+.085,z-.026),
                     .054,.074,"lamp-crease")
    return asset


def body():
    asset=Asset(BODY,(.46,1.55,.53))
    pole(asset,1.05)
    loft(asset,"Painted silk lantern section",[
        (-.246,1.165,0,.130,.128),(-.193,1.185,0,.176,.160),(.0,1.192,0,.190,.174),
        (.180,1.182,0,.171,.163),(.246,1.165,0,.130,.128),
    ],"lamp-silk",10)
    for i,(z,y,r) in enumerate(((-.222,1.170,.142),(-.105,1.192,.183),(.105,1.189,.184),(.222,1.17,.142))):
        ring(asset,f"Bamboo silk frame hoop {i+1}",(0,y,z),r,.97*r,.010,"lamp-ochre")
    for j,z in enumerate((-.155,-.05,.055,.160)):
        beam_between(asset,f"Folded crest fin {j+1}",(0,1.31,z+.052),(0,1.455,z-.034),
                     .060,.089,"lamp-vermillion")
    return asset


def tail():
    asset=Asset(TAIL,(.57,1.94,.97))
    pole(asset,1.14)
    loft(asset,"Sculpted ascending tail lantern",[
        (-.351,1.190,0,.153,.141),(-.101,1.196,0,.183,.165),(.181,1.32,0,.150,.132),
        (.375,1.526,0,.105,.112),(.509,1.686,0,.052,.074),(.583,1.743,0,.023,.034),
    ],"lamp-silk",10)
    for sign in (-1,1):
        beam_between(asset,f"Folded outer flag fin {sign}",(sign*.072,1.51,.39),
                     (sign*.238,1.843,.552),.061,.086,"lamp-vermillion")
        beam_between(asset,f"Gold binding of outer fin {sign}",(sign*.075,1.55,.422),
                     (sign*.221,1.811,.553),.014,.014,"lamp-ochre")
    beam_between(asset,"Central paper flame",(0,1.615,.473),(0,1.929,.621),.085,.114,"lamp-crease")
    ring(asset,"Wrapped tail base collar",(0,1.199,-.302),.168,.154,.023,"lamp-bamboo")
    return asset


def link():
    asset=Asset(LINK,(.322,.28,1.0))
    loft(asset,"Flexible painted joining sleeve",[
        (-.5,0,0,.116,.104),(-.36,0,0,.145,.138),(.0,-.027,0,.122,.105),
        (.34,0,0,.145,.138),(.5,0,0,.116,.104),
    ],"lamp-silk",10)
    return asset


def vessel(asset,name,center,profile,role,sides=10):
    x,z=center
    pts=[(x+r*math.cos(2*math.pi*j/sides),y,z+r*math.sin(2*math.pi*j/sides))
         for y,r in profile for j in range(sides)]
    faces=[tuple(range(sides)),tuple(reversed(range((len(profile)-1)*sides,len(profile)*sides)))]
    for k in range(len(profile)-1):
        for i in range(sides):
            j=(i+1)%sides
            a,b=k*sides+i,k*sides+j
            faces.append((a,a+sides,b+sides,b))
    asset.add(name,pts,faces,role)


def banquet():
    asset=Asset(TABLE,(1.4,1.15,3.2))
    for i,x in enumerate((-.466,0,.466)):
        asset.box(f"Worn table plank {i+1}",(x,.824,0),(.464,.072,3.20),
                  ("table-oak","table-endgrain","table-oak")[i])
    for k,z in enumerate((-1.12,1.12)):
        asset.box(f"Through tenon crossbar {k+1}",(0,.721,z),(1.295,.153,.125),"table-edge")
        for sign in (-1,1):
            beam_between(asset,f"Trestle leg {k+1} {sign}",(sign*.547,.015,z),
                         (sign*.387,.774,z),.105,.111,"table-oak")
            asset.box(f"Footbed {k+1} {sign}",(sign*.548,.029,z),(.148,.058,.245),"table-edge")
            beam_between(asset,f"Trestle sash {k+1} {sign}",(sign*.49,.301,z),
                         (sign*.204,.531,z),.061,.07,"table-edge")
        asset.box(f"Cross-lap brace {k+1}",(0,.307,z),(1.093,.067,.088),"table-edge")
    asset.box("Lengthwise joinery stretcher",(0,.430,0),(.127,.113,2.44),"table-edge")
    for side in (-1,1):
        asset.box(f"Apron rail {side}",(side*.534,.724,0),(.117,.173,2.68),"table-oak")
        for i,z in enumerate((-1.04,-.035,1.02)):
            x=side*.445
            vessel(asset,f"Bowl {side} {i+1}",(x,z),[
                (.86,.055),(.875,.059),(.927,.112),(.960,.120),(.958,.108),(.921,.084),(.878,.042)
            ],"celadon",10)
            pin(asset,f"Rice portion {side} {i+1}",(x,.912,z),.077,.032,"rice",10)
            for dx in (-.013,.013):
                beam_between(asset,f"Chopstick {side} {i+1} {dx}",(x+dx-.042,.865,z+.133),
                             (x+dx-.254*side,.865,z+.135),.010,.010,"table-edge")
    for i,z in enumerate((-.675,.733)):
        vessel(asset,f"Shared celadon plate {i+1}",(0,z),[
            (.860,.103),(.870,.122),(.895,.164),(.909,.178),(.908,.159),(.884,.129),(.873,.062)
        ],"bowl-rim",12)
        for j in range(8):
            theta=j*math.tau/8
            offset=.091 if j%2==0 else .078
            x=offset*math.cos(theta)
            dz=offset*math.sin(theta)
            if i==0:
                asset.box(f"Blanched vegetable {j+1}",(x,.907,z+dz),(.084,.034,.044),
                          "greens" if j%3 else "leaf-green",.07*(-1)**j)
            else:
                asset.box(f"Rice cake serving {j+1}",(x,.907,z+dz),(.063,.040,.056),
                          "rice" if j%3 else "braised",.16*(-1)**j)
        asset.box(f"Central serving {i}",(0,.920,z),(.085,.058,.094),"greens" if i==0 else "rice")
    vessel(asset,"Warm clay serving jar",(0,.02),[
        (.86,.081),(.886,.109),(.972,.128),(1.024,.095),(1.062,.073),(1.080,.089),
        (1.078,.073),(1.023,.098),(.884,.067)
    ],"stoneware",12)
    pin(asset,"Clay lid",(0,1.086,.02),.086,.027,"stoneware",12)
    pin(asset,"Lid knob",(0,1.112,.02),.018,.033,"table-endgrain",8)
    return asset


def courtyard_lantern():
    asset=Asset(LANTERN,(.872,2.115,.38))
    asset.box("Mortised stone pad",(0,.045,0),(.244,.09,.238),"stone-gray")
    asset.box("Cut stone collar",(0,.105,0),(.161,.045,.161),"stone-pale")
    for i,(low,high,radius) in enumerate(((.086,.720,.029),(.720,1.38,.026),(1.38,2.105,.023))):
        pin(asset,f"Bamboo post {i+1}",(0,(low+high)*.5,0),radius,high-low,"lamp-bamboo")
        pin(asset,f"Wrapped bamboo knot {i+1}",(0,low+.014,0),radius+.006,.037,"lamp-grip")
    asset.box("Pegged overhead arm",(.249,2.035,0),(.624,.048,.049),"lamp-bamboo")
    beam_between(asset,"Diagonal timber bracket",(.007,1.743,0),(.341,2.011,0),
                 .047,.038,"table-edge")
    for i,x in enumerate((.0,.356,.533)):
        pin(asset,f"Through-peg {i+1}",(x,2.035,0),.011,.070,"lamp-grip",8)
    beam_between(asset,"Braided hanging cord",(.515,2.012,0),(.517,1.959,0),.013,.013,"lamp-grip")
    pin(asset,"Top binding",(.517,1.949,0),.079,.036,"lamp-grip")
    vessel(asset,"Lit silk case",(.517,0),[
        (1.603,.062),(1.626,.102),(1.698,.148),(1.779,.161),
        (1.858,.142),(1.917,.104),(1.939,.075),
    ],"lamp-amber")
    vessel(asset,"Lower stitched band",(.517,0),[(1.587,.061),(1.602,.072),(1.630,.099)],
           "lamp-shell-tan")
    pin(asset,"Soft tassel",(.517,1.552,0),.017,.073,"lamp-vermillion",8)
    return asset


def paint_scales(source,base):
    for part in source["parts"]:
        if part["role"]!="lamp-silk":
            continue
        for indices,uv in zip(part["faces"],part["uvs"]):
            p=np.array(part["vertices"])[list(indices)]
            if len(indices)!=3 or np.ptp(p[:,2])<.01:
                continue
            uv=np.array(uv)*surface.PROP_ATLAS
            base_xy=np.maximum(np.floor(uv.min(0)).astype(int)-3,0)
            end_xy=np.minimum(np.ceil(uv.max(0)).astype(int)+4,surface.PROP_ATLAS)
            x0,y0=base_xy; x1,y1=end_xy
            y,x=np.indices((y1-y0,x1-x0),dtype=float)
            # Orient the scale stamps along the length of the silk.
            transform=np.linalg.solve(np.column_stack((uv,np.ones(3))),p)
            position=np.stack((x+x0+.5,y+y0+.5,np.ones(x.shape)),axis=-1)@transform
            z=position[:,:,2]
            angle=np.arctan2(position[:,:,0],position[:,:,1]-(1.20 if source["id"]!=LINK else 0))
            row=np.floor(angle*2.5)
            pz=(z/.109+row*.5)%1-.5
            py=(angle*2.5)%1
            shape=np.exp(-((py-(.24+.83*pz**2))/.093)**2)
            pigment=shape[...,None]*np.array([29,24,10])
            base[y0:y1,x0:x1]=np.clip(base[y0:y1,x0:x1].astype(float)+pigment,0,255).astype(np.uint8)


def white(work,assets):
    design={HEAD:head,BODY:body,TAIL:tail,LINK:link,TABLE:banquet,LANTERN:courtyard_lantern}
    for key in assets:
        asset=design[key]()
        out=work/asset.name
        out.mkdir(parents=True,exist_ok=True)
        write_bbmodel(asset,out/"white.bbmodel")
        geometry=surface.Geometry()
        for part in asset.parts:
            edges=Counter(tuple(sorted((face[j-1],v))) for face in part["faces"] for j,v in enumerate(face))
            if any(n!=2 for n in edges.values()):
                raise ValueError((asset.name,part["name"],"open edge"))
            for face in part["faces"]:
                geometry.face([part["vertices"][i] for i in face],"bbb6ad")
        path=work.parent/"white-assets"/PATHS[asset.name]
        path.parent.mkdir(parents=True,exist_ok=True)
        geometry.export(path)
        (out/"white-mesh.json").write_text(json.dumps({"id":asset.name,"parts":asset.parts,
            "size":asset.size,"bakeProfile":BAKE[asset.name]}),encoding="utf-8")


if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("stage",choices=("white","maps","finish"))
    parser.add_argument("--work",type=Path,required=True)
    parser.add_argument("--only",nargs="+",choices=tuple(PATHS))
    args=parser.parse_args()
    assets=args.only or tuple(PATHS)
    if args.stage=="white":
        white(args.work,assets)
    elif args.stage=="maps":
        maps(args.work,assets,PATHS,SETTINGS,paint_scales)
    else:
        finish(args.work,assets,PATHS)
