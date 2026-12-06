"""Build the fitted two-storey inn and single-storey cabinet shop."""
import argparse
import io
import json
from pathlib import Path

import numpy as np
from PIL import Image

from build_estate_pond_walk import fields, write_closed_white
from build_estate_villa import board, export_grouped, paint_details, return_face, standing
from build_props import Asset, GAME, finish, maps, surface
from build_road_props import pack_charts

INN,SHOP="estate-riverside-inn","estate-cabinet-shop"
PATHS={x:f"scene_new/garden/{x}.glb" for x in (INN,SHOP)}
WALLS=("base","front","left","right","rear")
GROUPS={INN:WALLS+("upper",),SHOP:WALLS}
PACK={INN:(1536,(110,92,80,68,58,50,44,36)),SHOP:(1024,(110,94,82,68,58,50,42,36))}
BAKE={INN:(.004,.0027,.046,.012,.028),SHOP:(.004,.0025,.041,.012,.024)}
surface.MATERIALS.update({
    "upper-beam":((102,74,47),.92,"wood"),
    "inn-paper":((153,124,82),.95,"cloth"),
    "shop-paper":((157,145,110),.95,"cloth"),
    "cabinet-board":((111,80,57),.92,"wood"),
    "carved-mark":((174,143,97),.92,"stone"),
})


def front_mark(asset,room,inn):
    y=room["doorHead"]+.15
    z=room["halfDepth"]+room["thickness"]*.5
    board(asset,"front::Elm trade mark plate",(-.323,.323,y-.105,y+.105,z,z+.035),"upper-beam")
    if inn:
        ss=((-.09,.09,-.026),(-.121,.121,.006),(-.165,.165,.038))
        for i,(a,b,dy) in enumerate(ss):
            board(asset,f"front::Inlaid bowl section {i}",(a,b,y+dy-.015,y+dy+.013,z+.034,z+.043),"carved-mark")
    else:
        for i,(a,b,lo,hi) in enumerate(((-.139,.139,.025,.057),(-.102,-.066,-.053,.025),(.066,.102,-.053,.025))):
            board(asset,f"front::Inlaid stool component {i}",(a,b,y+lo,y+hi,z+.034,z+.043),"carved-mark")


def lower(asset,room,inn):
    w,d,foot=room["halfWidth"],room["halfDepth"],room["floor"]
    opening,top,thickness=room["opening"],room["wallTop"],room["thickness"]
    end=w+thickness*.5
    depth=d+thickness*.5
    for i in range(3):
        a=-end+i*(2*end/3)
        b=a+2*end/3
        board(asset,f"base::Cut stone shop floor bay {i+1}",(a,b,0,foot,-depth,depth),"house-floor")
    span=1.22 if inn else .754
    center=(opening+end)*.5
    for s in (-1,1):
        a,b=(-end,-opening) if s<0 else (opening,end)
        mark=len(asset.parts)
        return_face(asset,"front",d,a,b,top,(s*center,span,1.088,1.88),z_depth=thickness)
        for part in asset.parts[mark:]:
            part["name"]+=f" inner bay {s}"
        for j,cx in enumerate((s*(opening+.062),s*(w-.016))):
            standing(asset,"front",f"Stone front post shoe {s}:{j}",cx,0,.265,.124,thickness+.009,d,
                     role="house-stone")
            standing(asset,"front",f"Continuous front timber {s}:{j}",cx,.265,top-.066,.114,thickness+.026,
                     d+.006,role="house-elm")
        if not inn:
            board(asset,f"front::Smoked elm paneled apron {s}",
                  (a+.13,b-.112,.285,.851,d+thickness*.5-.012,d+thickness*.5+.014),"cabinet-board")
            for j,y in enumerate((.318,.502,.686,.818)):
                board(asset,f"front::Cabinet beam groove {s}:{j}",
                      (a+.144,b-.128,y-.008,y+.008,d+thickness*.5+.013,d+thickness*.5+.021),"upper-beam")
    board(asset,"front::Passage lintel with fixed head",
          (-opening,opening,room["doorHead"],top,d-thickness*.5,d+thickness*.5),"upper-beam")
    for group,s in (("left",-1),("right",1)):
        window=(.10,1.27 if inn else .72,1.07,1.88) if inn or s==1 else None
        return_face(asset,group,w,-d+thickness*.5,d-thickness*.5,top,window,s,thickness)
        for i,station in enumerate((-d+.214,d-.214)):
            standing(asset,group,f"Matched side timber {i+1}",station,.25,top-.090,.123,thickness+.017,w,s)
        if not inn:
            skin=w+thickness*.5
            standing(asset,group,"Smoked elm side apron",0,.285,.845,2*d-.43,.029,skin,s,"cabinet-board")
            standing(asset,group,"Side apron saddle rail",0,.820,.879,2*d-.44,.040,skin,s,"house-elm-end")
    return_face(asset,"rear",-d,-end,end,top,z_depth=thickness)
    for i,x in enumerate((-w+.17,w-.17)):
        standing(asset,"rear",f"Rear frame post {i+1}",x,.253,top-.095,.130,thickness+.011,-d)
    if not inn:
        board(asset,"rear::Smoked elm rear apron",(-w+.13,w-.13,.285,.845,-d-thickness*.5-.016,-d-thickness*.5+.012),
              "cabinet-board")
    front_mark(asset,room,inn)


def upper_gable(asset,side,wx,rear,front,base,back_high,front_high,ridge):
    # Gable seats within the reused roof's measured inner surface.
    profile=[(rear,base),(front,base),(front,front_high),(0,ridge),(rear,back_high)]
    vertices=[(side*wx+off,y,z) for off in (-.07,.07) for z,y in profile]
    n=len(profile)
    faces=[tuple(range(n)),tuple(reversed(range(n,n*2)))]
    for i in range(n):
        j=(i+1)%n
        faces.append((j,i,n+i,n+j))
    asset.add(f"upper::Gabled side wall {side}",vertices,faces,"house-lime")


def loft(asset,room):
    d=room["halfDepth"]
    floor=2.855
    for name,bottom,top,inset in (("Seating beam",2.482,2.587,0),
                                  ("Stepped underfloor trim",2.587,2.654,-.015),
                                  ("Inset upper deck",2.654,floor,.074)):
        board(asset,"upper::"+name,(-2.88+inset,2.88-inset,bottom,top,-d-.155+inset,d+.155-inset),
              "upper-beam" if bottom<2.65 else "house-elm")
    width,rear,front=2.38,-1.875,1.775
    lift=room["roofLift"]
    back_high,front_high,ridge=2.816+lift,2.862+lift,3.675+lift
    start=len(asset.parts)
    for i,x in enumerate((-1.53,0,1.53)):
        bounds=((-width,-.768),(-.768,.768),(.768,width))[i]
        j=len(asset.parts)
        return_face(asset,"upper",front,*bounds,front_high-floor,(x,.76,.312,.790),z_depth=.155)
        for part in asset.parts[j:]:
            part["name"]+=f" upper bay {i+1}"
    return_face(asset,"upper",rear,-width,width,back_high-floor,z_depth=.155)
    for part in asset.parts[start:]:
        part["vertices"]=[(x,y+floor,z) for x,y,z in part["vertices"]]
    for i,x in enumerate((-2.25,-.768,.768,2.25)):
        standing(asset,"upper",f"Upper floor timber {i+1}",x,floor+.095,front_high-.095,.10,.188,front)
    for s in (-1,1):
        upper_gable(asset,s,width,rear,front,floor,back_high,front_high,ridge)


def models(layout):
    for key,site in ((INN,"restaurant"),(SHOP,"shop")):
        room=fields(layout,site)
        inn=key==INN
        asset=Asset(key,(room["halfWidth"]*2+.30,4.82 if inn else room["wallTop"],
                         room["halfDepth"]*2+.32))
        lower(asset,room,inn)
        if inn:
            loft(asset,room)
        for part in asset.parts:
            if part["role"]=="house-paper":
                part["role"]="inn-paper" if inn else "shop-paper"
        yield asset


def white(work):
    layout=(GAME/"HomeLayout.lua").read_text(encoding="utf-8")
    for asset in models(layout):
        name=asset.name
        rel=PATHS[name]
        write_closed_white(asset,work,rel,BAKE[name])
        picture=tuple(np.tile(rgb,(8,8,1)).astype(np.uint8) for rgb in
                      ((186,180,165),(255,230,0),(128,128,255)))
        export_grouped(work.parent/"white-assets"/rel,name,{"parts":asset.parts},picture,True,GROUPS[name])


def unwrap(work):
    for name,rel in PATHS.items():
        white_path=work.parent/"white-assets"/rel
        previous=white_path.read_bytes()
        maps(work,(name,),PATHS,PACK,details=paint_details,packer=pack_charts)
        directory=work/name
        source=json.loads((directory/"mesh.json").read_text(encoding="utf-8"))
        checker=np.asarray(Image.open(directory/"checker.png").convert("RGB"))
        orm=np.asarray(Image.open(directory/"orm.png").convert("RGB"))
        normal=np.tile(np.array((128,128,255),dtype=np.uint8),(checker.shape[0],checker.shape[1],1))
        export_grouped(work.parent/"checker-assets"/rel,name,source,(checker,orm,normal),group_names=GROUPS[name])
        white_path.write_bytes(previous)


def finalize(work):
    for name,rel in PATHS.items():
        sizes=(1024,640,768) if name==INN else (896,512,640)
        finish(work,(name,),PATHS,sizes)
        output=work.parent/"candidate-assets"/rel
        temp=surface.GLB(output)
        images=[]
        for image in temp.d["images"]:
            view=temp.d["bufferViews"][image["bufferView"]]
            i=view.get("byteOffset",0)
            images.append(np.asarray(Image.open(io.BytesIO(temp.buf[i:i+view["byteLength"]])).convert("RGB")))
        source=json.loads((work/name/"mesh.json").read_text(encoding="utf-8"))
        export_grouped(output,name,source,images,group_names=GROUPS[name])


if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("stage",choices=("white","maps","finish"))
    parser.add_argument("--work",type=Path,required=True)
    args=parser.parse_args()
    {"white":white,"maps":unwrap,"finish":finalize}[args.stage](args.work)
