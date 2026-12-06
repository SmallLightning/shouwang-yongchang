"""Build replacement objects within the V6 navigation and placement envelopes."""

import argparse
from collections import Counter
import json
import math
from pathlib import Path

from PIL import Image, ImageDraw
import numpy as np

from build_props import Asset, finish, maps, surface, write_bbmodel


PATHS = {
    "grain-east": "models/granary-main-grain-east.glb",
    "grain-west": "models/granary-main-grain-west.glb",
    "fort-plank-leaf": "overview/gate-leaf.glb",
    "training-notice": "v2models/MIL-DRILL-POST-01.glb",
}
SETTINGS = {
    "grain-east": (1024, (180, 144, 128, 112, 96, 80, 64, 48)),
    "grain-west": (1024, (180, 144, 128, 112, 96, 80, 64, 48)),
    "fort-plank-leaf": (1024, (220, 180, 144, 128, 112, 96, 80, 64)),
    "training-notice": (512, (240, 200, 168, 144, 128, 112, 96, 80)),
}
BAKE = {
    "grain-east": (.006, .0017, .026, .014, .031),
    "grain-west": (.006, .0017, .026, .014, .031),
    "fort-plank-leaf": (.004, .0010, .037, .010, .019),
    "training-notice": (.0038, .0011, .041, .011, .022),
}

surface.MATERIALS.update({
    "sack-wheat": ((163, 134, 99), .96, "cloth"),
    "sack-flax": ((176, 147, 111), .94, "cloth"),
    "sack-oat": ((145, 120, 89), .95, "cloth"),
    "sack-stitch": ((123, 98, 69), .95, "cloth"),
    "pallet-wood": ((112, 79, 50), .91, "wood"),
    "pallet-skid": ((89, 66, 47), .94, "wood"),
    "gate-plank": ((119, 77, 48), .89, "wood"),
    "gate-weather": ((105, 67, 45), .92, "wood"),
    "gate-plank-light": ((128, 87, 58), .88, "wood"),
    "gate-brace": ((95, 63, 44), .92, "wood"),
    "wrought-strap": ((58, 57, 55), .78, "stone"),
    "wrought-pin": ((83, 78, 66), .74, "stone"),
    "notice-panels": ((139, 109, 71), .90, "wood"),
    "notice-ochre": ((147, 116, 75), .89, "wood"),
    "notice-post": ((110, 78, 50), .92, "wood"),
    "notice-cap": ((84, 66, 49), .92, "wood"),
})


def sack(asset, name, center, width, thickness, depth, yaw, cloth):
    ring_count = 10
    rings = ((-.5,.24),(-.43,.74),(-.31,.91),(0,1),(.28,.935),(.42,.76),(.5,.24))
    x,y,z=center
    co,si=math.cos(yaw),math.sin(yaw)
    vertices=[]
    for j,(axis,volume) in enumerate(rings):
        for i in range(ring_count):
            angle=(i+.5)*2*math.pi/ring_count
            local_z=depth*.5*volume*math.cos(angle)
            local_y=thickness*.5*volume*math.copysign(abs(math.sin(angle))**.64,math.sin(angle))
            local_x=axis*width+(.019 if j>3 else -.007)*math.cos(angle)
            vertices.append((x+co*local_x+si*local_z,y+local_y,z-si*local_x+co*local_z))
    faces=[tuple(range(ring_count))]
    for start in range(0,(len(rings)-1)*ring_count,ring_count):
        for i in range(ring_count):
            j=(i+1)%ring_count
            a,b=start+i,start+j
            c,d=a+ring_count,b+ring_count
            faces.extend(((a,d,b),(a,c,d)))
    faces.append(tuple(reversed(range(len(vertices)-ring_count,len(vertices)))))
    # A face at either end is a panel with a perimeter seam rather than an open tube.
    asset.add(name,vertices,faces,cloth)
    knot_x,knot_z=x+co*width*.5,z-si*width*.5
    asset.box(name+" braided end tie",(knot_x,y,knot_z),(.030,.025,.037),"sack-stitch")


def grain(key, offset):
    asset=Asset(key,(2.87,.67,1.26))
    for i,x in enumerate((-1.10,-.37,.37,1.10)):
        asset.box(f"Grounded pallet skid {i+1}",(x,.023,0),(.109,.046,1.21),"pallet-skid")
    for i,z in enumerate((-.49,-.295,-.098,.108,.31,.507)):
        asset.box(f"Air-gapped pallet slat {i+1}",(0,.061,z),(2.78,.030,.177),"pallet-wood")
    fabrics=("sack-wheat","sack-oat","sack-flax","sack-wheat")
    for row,z in enumerate((-.302,.303)):
        for i,x in enumerate((-1.015,-.342,.352,1.013)):
            stagger=(-1)**(row+i+offset)*.026
            sack(asset,f"Carrying layer {row+1}.{i+1}",(x+stagger,.221,z),.728,.299,.623,
                 stagger*2,fabrics[(row+i+offset)%4])
        for i,x in enumerate((-.713,.005,.703)):
            stagger=(-1)**(row+i+offset)*.024
            sack(asset,f"Top layer {row+1}.{i+1}",(x+stagger,.463+(i%2)*.008,z*.89),
                 .765,.345,.630,stagger*3,fabrics[(row+2*i+offset+2)%4])
    return asset


def pin(asset,name,center,radius,height,role,sides=10):
    x,y,z=center
    points=[(x+radius*math.cos(angle),y+dy,z+radius*math.sin(angle))
            for dy in (-height/2,height/2)
            for angle in (j*2*math.pi/sides for j in range(sides))]
    faces=[tuple(range(sides)),tuple(reversed(range(sides,sides*2)))]
    for i in range(sides):
        j=(i+1)%sides
        faces.append((i,i+sides,j+sides,j))
    asset.add(name,points,faces,role)


def gate():
    asset=Asset("fort-plank-leaf",(.384,2.33,1.045))
    asset.box("Joinery core",(0,1.185,0),(.137,2.265,.982),"gate-brace")
    cuts=(-.498,-.357,-.209,-.062,.078,.219,.361,.498)
    for i,(left,right) in enumerate(zip(cuts,cuts[1:])):
        palette=("gate-plank","gate-weather","gate-plank-light","gate-plank")
        asset.box(f"Vertical rebated plank {i+1}",(0,1.185,(left+right)*.5),
                  (.152+(i%3)*.004,2.29,right-left-.002),palette[i%4])
    for sign in (-1,1):
        # Both faces use the same load-bearing strap positions.
        for band,y in enumerate((.40,1.16,1.93)):
            asset.box(f"Hinge strap {sign} {band}",(sign*.091,y,-.017),(.020,.083,.957),"wrought-strap")
            for i,z in enumerate((-.406,-.282,-.133,.019,.167,.319,.438)):
                asset.box(f"Peened head {sign} {band} {i}",(sign*.103,y,z),(.018,.025,.026),"wrought-pin")
        asset.box(f"Latch receiver seat {sign}",(sign*.091,1.34,.387),(.024,.133,.125),"gate-brace")
        for i,y in enumerate((1.296,1.384)):
            asset.box(f"Latch loop root {sign} {i}",(sign*.112,y,.387),(.040,.024,.069),"wrought-strap")
        asset.box(f"Latch loop bridge {sign}",(sign*.137,1.340,.387),(.017,.111,.065),"wrought-pin")
        asset.box(f"Bottom edge shoe {sign}",(sign*.078,.090,0),(.022,.081,.982),"wrought-strap")
    # These knuckles share the world hinge axis when the leaf rotates.
    for i,y in enumerate((.40,1.16,1.93)):
        pin(asset,f"Axis pin {i+1}",(0,y,-.50),.021,.124,"wrought-pin")
        pin(asset,f"Central hinge knuckle {i+1}",(0,y,-.50),.027,.070,"wrought-strap")
    return asset


def notice():
    asset=Asset("training-notice",(.7,1.6,.21))
    for i,x in enumerate((-.24,.24)):
        asset.box(f"Stone footing {i+1}",(x,.056,0),(.136,.112,.174),"stone-gray")
        asset.box(f"Stop-chamfered timber {i+1}",(x,.763,0),(.108,1.315,.103),"notice-post")
        asset.box(f"Plank end locking wedge {i+1}",(x,1.116,-.027),(.135,.042,.087),"notice-cap")
    asset.box("Lower transverse stretcher",(0,.91,-.019),(.631,.077,.102),"notice-cap")
    asset.box("Board back with lap joints",(0,1.230,.011),(.606,.397,.065),"notice-post")
    asset.box("Painted instructional plane",(0,1.233,.048),(.604,.389,.030),"notice-panels")
    for i,x in enumerate((-.284,.284)):
        asset.box(f"Vertical picture rail {i+1}",(x,1.234,.066),(.037,.408,.033),"notice-ochre")
    for i,y in enumerate((1.036,1.429)):
        asset.box(f"Horizontal picture rail {i+1}",(0,y,.065),(.608,.037,.036),"notice-ochre")
    asset.strip("Two rain slopes",-.350,.350,[(-.090,1.486),(.008,1.600),(.120,1.496)],.043,"notice-cap")
    asset.box("Closing rain cap end grain",(0,1.457,.052),(.684,.065,.102),"notice-post")
    return asset


def paint_details(source, base):
    for part in source["parts"]:
        if part["role"]!="notice-panels":
            continue
        for indices,uv in zip(part["faces"],part["uvs"]):
            xyz=np.array([part["vertices"][i] for i in indices])
            if np.ptp(xyz[:,0])<.5 or np.ptp(xyz[:,1])<.25:
                continue
            uv=np.array(uv)*surface.PROP_ATLAS
            start=np.ceil(uv.min(0)).astype(int)
            stop=np.floor(uv.max(0)).astype(int)+1
            x,y=start
            w,h=stop-start
            chart=Image.fromarray(base[y:y+h,x:x+w])
            draw=ImageDraw.Draw(chart)
            stroke=max(2,round(h*.038))
            draw.line([(w*.10,h*.30),(w*.90,h*.30)],fill=(146,79,55),width=stroke)
            draw.line([(w*.10,h*.76),(w*.90,h*.76)],fill=(111,77,51),width=stroke)
            for u in (.24,.50,.76):
                draw.line([(w*(u-.075),h*.64),(w*u,h*.42),(w*(u+.075),h*.64)],
                          fill=(198,165,108),width=stroke*2,joint="curve")
            if uv[xyz[:,1].argmax(),1]>uv[xyz[:,1].argmin(),1]:
                chart=chart.transpose(Image.Transpose.FLIP_TOP_BOTTOM)
            base[y:y+h,x:x+w]=np.asarray(chart)


def prepare(work):
    for asset in (grain("grain-east",0),grain("grain-west",1),gate(),notice()):
        folder=work/asset.name
        folder.mkdir(parents=True,exist_ok=True)
        write_bbmodel(asset,folder/"white.bbmodel")
        shapes=surface.Geometry()
        for part in asset.parts:
            counts=Counter(tuple(sorted((face[j-1],tag))) for face in part["faces"]
                           for j,tag in enumerate(face))
            if any(count!=2 for count in counts.values()):
                raise ValueError(f"Open surface in {asset.name}: {part['name']}")
            for face in part["faces"]:
                points=[part["vertices"][i] for i in face]
                for j in range(1,len(points)-1):
                    shapes.face((points[0],points[j],points[j+1]),"bfb9ae")
        output=work.parent/"white-assets"/PATHS[asset.name]
        output.parent.mkdir(parents=True,exist_ok=True)
        shapes.export(output)
        xyz=np.concatenate([part["vertices"] for part in asset.parts])
        (folder/"white-mesh.json").write_text(json.dumps({"id":asset.name,"parts":asset.parts,
            "size":asset.size,"bakeProfile":BAKE[asset.name],"envelope":[xyz.min(0).tolist(),xyz.max(0).tolist()]}),
            encoding="utf-8")


if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("stage",choices=("white","maps","finish"))
    parser.add_argument("--work",type=Path,required=True)
    args=parser.parse_args()
    if args.stage=="white":
        prepare(args.work)
    elif args.stage=="maps":
        maps(args.work,tuple(PATHS),PATHS,SETTINGS,paint_details)
    else:
        finish(args.work,tuple(PATHS),PATHS)
