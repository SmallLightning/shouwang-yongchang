"""Build the west timber bridge on the existing deck ring and navigation axis."""

import argparse
from collections import Counter
import json
import math
from pathlib import Path
import re

import numpy as np
from PIL import Image

from build_props import Asset, beam_between, finish, maps, surface, write_bbmodel
from build_road_props import pack_charts


KEY = "west-timber-bridge"
PATHS = {KEY: f"scene_new/props_r04/{KEY}.glb"}
GAME = Path(__file__).resolve().parents[2]
spec = (GAME/"WestBridge.lua").read_text(encoding="utf-8").split("local dx,dz",1)[0]


def field(name):
    return tuple(map(float,re.findall(r"-?\d+(?:\.\d+)?",
                 re.search(name+r"\s*=\s*\{([^{}]*)\}",spec)[1])))


START,END=np.array(field("start")),np.array(field("finish"))
PIERS=field("pierStations")
TRUSS={name:float(value) for name,value in re.findall(r"(\w+)=(-?[\d.]+)",
       re.search(r"truss=\{([^{}]*)\}",spec)[1])}
PROFILE=[tuple(map(float,row)) for row in re.findall(r"\{([\d.]+),([\d.]+)\}",
         spec.split("profile=",1)[1])]
LENGTH=float(np.linalg.norm(END-START))
UX,UZ=(END-START)/LENGTH
RING=np.asarray(json.loads((GAME/"../../../YC-012A/source/MAP007.json").read_text(
         encoding="utf-8"))["map"]["bridgeDecksH"]["second_bridge"]["coordinates"][0][:-1])
RING=[(float(x),float(z)) for x,z in np.stack(((RING-START)@[UX,UZ],
                                                (RING-START)@[-UZ,UX]),axis=1)]
FIRST,LAST=min(p[0] for p in RING),max(p[0] for p in RING)
SOFFIT=float(re.search(r"soffitDepth=(\S+?),",spec)[1])
HALF=float(re.search(r"halfWidth=(\S+?),",spec)[1])

surface.MATERIALS.update({
    "bridge-plank":((139,114,85),.86,"wood"),
    "bridge-pale":((153,128,97),.88,"wood"),
    "bridge-dark":((122,101,77),.91,"wood"),
    "bridge-bearer":((111,83,58),.91,"wood"),
    "bridge-rail":((130,97,66),.85,"wood"),
    "bridge-post":((135,103,71),.87,"wood"),
    "bridge-pile":((112,87,59),.91,"wood"),
    "bridge-watermark":((86,87,56),.94,"wood"),
    "bridge-granite":((137,138,122),.95,"stone"),
    "bridge-granite-cool":((116,126,113),.96,"stone"),
    "bridge-iron":((82,76,65),.82,"stone"),
})
stock=surface.paint


def weathered(role,w,h,density,seed):
    rgb,orm,relief=stock(role,w,h,density,seed)
    y,x=np.indices((h,w),dtype=np.float32)/density
    color=rgb.astype(np.float32)
    if role.startswith("bridge-") and role not in {"bridge-granite","bridge-granite-cool","bridge-iron"}:
        grain=np.sin(y*92+.7*np.sin(x*16+seed)+.38*np.sin(x*37))
        weather=np.sin(x*14+np.cos(y*23+seed))*np.cos(y*16+seed)
        length=np.maximum(x.max(),.01)
        soft_edge=np.exp(-np.minimum(x,length-x)*19)
        term=grain*4.4+weather*3.1-soft_edge*4.4
        color+=term[...,None]
        relief+=grain*.15+weather*.09
    else:
        stone=np.sin(x*23+np.sin(y*21))*np.cos(y*31+seed)
        color+=stone[...,None]*5
        relief+=stone*.17
    return np.clip(color,0,255).astype(np.uint8),orm,relief


surface.paint=weathered


def deck(x):
    distance=min(max(0,x),max(0,LENGTH-x))
    return float(np.interp(distance,[row[0] for row in PROFILE],[row[1] for row in PROFILE]))


def clip(poly,axis,edge,keep_greater):
    result=[]
    sign=1 if keep_greater else -1
    a=poly[-1]
    prev=(a[axis]-edge)*sign
    for b in poly:
        now=(b[axis]-edge)*sign
        if (prev>=0)!=(now>=0):
            f=prev/(prev-now)
            result.append(tuple(x+(y-x)*f for x,y in zip(a,b)))
        if now>=0:
            result.append(b)
        a,prev=b,now
    return result


def patch(asset,name,a,b,thick,level,role):
    poly=clip(clip(RING,0,a,True),0,b,False)
    if len(poly)<3:
        return
    poly=[p for i,p in enumerate(poly) if math.dist(p,poly[i-1])>.00006]
    signed=sum(p[0]*q[1]-q[0]*p[1] for p,q in zip(poly,poly[1:]+poly[:1]))*.5
    if abs(signed)<.000002:
        return
    if signed<0:
        poly.reverse()
    n=len(poly)
    verts=[(x,deck(x)+level-thick+rise,z) for rise in (0,thick) for x,z in poly]
    faces=[tuple(range(n)),tuple(reversed(range(n,2*n)))]
    faces.extend((i,i+n,(i+1)%n+n,(i+1)%n) for i in range(n))
    asset.add(name,verts,faces,role)


def loft(asset,name,a,b,z,width,drop,height,role):
    ha,hb=deck(a)+drop,deck(b)+drop
    timber(asset,name,a,ha,b,hb,z,width,height,role)


def timber(asset,name,a,ha,b,hb,z,width,height,role):
    a0,a1=z-width*.5,z+width*.5
    v=[(a,ha-height,a0),(b,hb-height,a0),(b,hb-height,a1),(a,ha-height,a1),
       (a,ha,a0),(b,hb,a0),(b,hb,a1),(a,ha,a1)]
    asset.add(name,v,[(0,1,2,3),(4,7,6,5),(0,4,5,1),(1,5,6,2),(2,6,7,3),(3,7,4,0)],role)


def foundation(asset,station,direction,ordinal):
    crown=deck(station)-.182
    cross=deck(station)-SOFFIT
    bearing=abs(min(station,LENGTH-station)-PIERS[-1])<.0001
    width=TRUSS["bearingWidth"] if bearing else 2.82
    asset.box(f"Keyed bearing crosshead {ordinal}",(station,(crown+cross-.12)*.5,0),
              (.245,crown-cross+.12,width),"bridge-bearer")
    for i,z in enumerate((-1.09,0,1.09)):
        asset.box(f"Oak pile {ordinal}.{i+1}",(station,(cross-1.14)*.5,z),
                  (.186,cross+1.14,.198),"bridge-pile")
        asset.box(f"Damp grain at foot {ordinal}.{i+1}",(station,-.665,z),
                  (.193,.92,.205),"bridge-watermark")
        if i!=1:
            toward=station+direction*.66
            beam_between(asset,f"Shoulder brace {ordinal}.{i+1}",(station,cross-.78,z),
                         (toward,deck(toward)-.165,z),.111,.089,"bridge-bearer")
        asset.box(f"Exposed pin {ordinal}.{i+1}",(station-direction*.127,cross+.008,z),
                  (.031,.049,.047),"bridge-iron")


def truss(asset,left,right):
    panels=int(TRUSS["panels"])
    stations=np.linspace(left,right,panels+1)
    z=TRUSS["side"]
    post_width=TRUSS["post"]
    depth=TRUSS["web"]
    for side in (-1,1):
        for i,x in enumerate(stations):
            base=deck(x)
            bearing=i in (0,panels)
            foot=-.208 if bearing else -.108
            top=TRUSS["top"]+.030
            asset.box(f"Truss upright {side}/{i}",(x,base+(foot+top)*.5,side*z),
                      (post_width,top-foot,post_width),"bridge-post")
            asset.box(f"Truss weather cap {side}/{i}",(x,base+top+.016,side*z),
                      (.165,.032,.167),"bridge-pale")
            for j,y in enumerate((TRUSS["lowNode"],TRUSS["highNode"])):
                asset.box(f"Truss joint hardwood pin {side}/{i}/{j}",(x,base+y,side*(z+post_width*.5)),
                          (.039,.037,.018),"bridge-dark")
            if bearing:
                asset.box(f"Truss keyed seat {side}/{i}",(x,base-.173,side*z),
                          (.203,.068,.166),"bridge-bearer")
            if i<panels:
                next_x=stations[i+1]
                root, tip=("lowNode","highNode") if i%2==0 else ("highNode","lowNode")
                y0,y1=deck(x)+TRUSS[root],deck(next_x)+TRUSS[tip]
                timber(asset,f"Truss diagonal {side}/{i}",x,y0+depth*.5,next_x,y1+depth*.5,
                       side*z,TRUSS["webWidth"],depth,"bridge-bearer")


def design():
    asset=Asset(KEY,(LAST-FIRST,3.19,2*HALF))
    seams=sorted({FIRST,LAST,*(t for t,_ in PROFILE),*(LENGTH-t for t,_ in PROFILE)})
    for i,(a,b) in enumerate(zip(seams,seams[1:])):
        patch(asset,f"Dark deck bedding {i+1}",a,b,.066,-.014,"bridge-bearer")
    count=round((LAST-FIRST)/.263)
    for i in range(count):
        a,b=FIRST+(LAST-FIRST)*(i/count),FIRST+(LAST-FIRST)*((i+1)/count)
        cuts=[a+.0035,*(x for x in seams if a+.0035<x<b-.0035),b-.0035]
        role=("bridge-plank","bridge-pale","bridge-plank","bridge-dark","bridge-plank","bridge-pale","bridge-plank")[i%7]
        for j,(start,stop) in enumerate(zip(cuts,cuts[1:])):
            patch(asset,f"Cross-laid tread plank {i+1}.{j+1}",start,stop,.071,0,role)
    left,right=PIERS[-1],LENGTH-PIERS[-1]
    segments=sorted({left,right,*(x for x in seams if 0<=x<=LENGTH)})
    for i,(a,b) in enumerate(zip(segments,segments[1:])):
        for z in (-1.15,0,1.15):
            loft(asset,f"Longitudinal stringer {i+1}/{z}",a,b,z,.142,-.068,SOFFIT-.068,"bridge-bearer")
        for side in (-1,1):
            z=side*TRUSS["side"]
            if left<=(a+b)*.5<=right:
                for name,top,depth in (("Bottom","bottom","bottomDepth"),("Top","top","topDepth")):
                    loft(asset,f"{name} truss chord {i+1}/{side}",a,b,z,TRUSS["width"],
                         TRUSS[top],TRUSS[depth],"bridge-post")
            else:
                loft(asset,f"Deck edge rim {i+1}/{side}",a,b,side*1.515,.123,-.017,.104,"bridge-post")
                for h in (.263,.51):
                    loft(asset,f"Continuous guard rail {i+1}/{side}/{h}",a,b,z,.075,h,.064,"bridge-rail")
    rail_count=15
    for i in range(rail_count):
        x=.13+(LENGTH-.26)*i/(rail_count-1)
        if left-TRUSS["transitionPostGap"]<=x<=right+TRUSS["transitionPostGap"]:
            continue
        h=deck(x)
        for side in (-1,1):
            z=side*1.545
            asset.box(f"Rubbed guard post {i+1}/{side}",(x,h+.246,z),(.124,.648,.122),"bridge-post")
            asset.box(f"Post end grain cap {i+1}/{side}",(x,h+.576,z),(.142,.040,.145),"bridge-pale")
    truss(asset,left,right)
    for i,x in enumerate((*PIERS,*(LENGTH-x for x in reversed(PIERS))),1):
        foundation(asset,x,-1 if x<LENGTH/2 else 1,i)
    for i,(a,b) in enumerate(((FIRST+.016,-.14),(LENGTH+.14,LAST-.016))):
        patch(asset,f"Shore abutment base {i+1}",a,b,.285,-.212,"bridge-granite-cool")
        patch(asset,f"Dressed bank sill {i+1}",a,b,.137,-.075,"bridge-granite")
    for part in asset.parts:
        part["vertices"]=[(x-LENGTH*.5,y,z) for x,y,z in part["vertices"]]
    return asset


def white(work):
    f=work/KEY
    f.mkdir(parents=True,exist_ok=True)
    (work.parent/"white-assets"/PATHS[KEY]).parent.mkdir(parents=True,exist_ok=True)
    asset=design()
    for p in asset.parts:
        edges=Counter(tuple(sorted((face[j-1],i))) for face in p["faces"] for j,i in enumerate(face))
        assert all(n==2 for n in edges.values()),p["name"]
    write_bbmodel(asset,f/"white.bbmodel")
    (f/"white-mesh.json").write_text(json.dumps({"id":KEY,"size":asset.size,"parts":asset.parts,
                "bakeProfile":(.0052,.0017,.026,.014,.032)}),encoding="utf-8")


if __name__=="__main__":
    cli=argparse.ArgumentParser(description=__doc__)
    cli.add_argument("stage",choices=("white","maps","finish"))
    cli.add_argument("--work",type=Path,required=True)
    opt=cli.parse_args()
    if opt.stage=="white":
        white(opt.work)
    elif opt.stage=="maps":
        maps(opt.work,(KEY,),PATHS,{KEY:(2048,(57,56,54,52,46,40,34))},
             lambda source,pixels:None,pack_charts)
    else:
        finish(opt.work,(KEY,),PATHS)
        f=opt.work/KEY
        data=json.loads((f/"mesh.json").read_text(encoding="utf-8"))
        read=lambda p: Image.open(f/(p+".png")).convert("RGB")
        orm=read("orm").resize((1024,1024),Image.Resampling.BOX)
        norm=read("normal").resize((1024,1024),Image.Resampling.LANCZOS)
        vec=np.asarray(norm).astype(np.float32)*(2/255)-1
        vec/=np.maximum(np.linalg.norm(vec,axis=2,keepdims=True),1e-6)
        normal=np.rint(np.clip(vec*.5+.5,0,1)*255).astype(np.uint8)
        surface.export(opt.work.parent/"candidate-assets"/PATHS[KEY],
                       [(surface.attributes(surface.prop_faces(data)),
                         (np.asarray(read("basecolor")),np.asarray(orm),normal))])
