"""Author the day-nine courtyard enclosure with matching native contacts."""
import argparse
import math
from pathlib import Path
import re

import numpy as np

from build_estate_pond_walk import write_closed_white
from build_props import Asset, GAME, finish, maps, surface
from build_road_props import pack_charts

NAME="estate-enclosure"
REL=f"scene_new/garden/{NAME}.glb"
PATHS={NAME:REL}
PACK={NAME:(1280,(102,92,82,72,64,56,50,44,38))}
PROFILE=(.008,.0039,.046,.017,.038)
MATERIALS={
    "yard-plinth":((91,92,84),.94,"stone"),
    "yard-lime":((157,150,129),.97,"stone"),
    "yard-jamb":((168,159,137),.93,"stone"),
    "yard-sill":((111,108,93),.94,"stone"),
    "yard-cap-bed":((75,77,69),.91,"stone"),
    "yard-cap-tile":((68,81,86),.82,"tile"),
    "yard-cap-end":((83,89,86),.86,"stone"),
}
surface.MATERIALS.update(MATERIALS)


def read_boxes(key,layout):
    data=re.search(rf"L\.{key}=\{{(.*?)\n\}}",layout,re.S)[1]
    return [tuple(map(float,body.split(","))) for body in re.findall(r"\{([^}]+)\}",data)]


def spans(start,end):
    intervals=math.ceil((end-start)/2.85)
    for i in range(intervals):
        yield start+(end-start)*i/intervals,start+(end-start)*(i+1)/intervals


def block(asset,name,start,end,cross,y0,y1,depth,z_axis,role):
    longitudinal=(start+end)*.5
    center=(cross,(y0+y1)*.5,longitudinal) if z_axis else (longitudinal,(y0+y1)*.5,cross)
    size=(depth,y1-y0,end-start) if z_axis else (end-start,y1-y0,depth)
    asset.box(name,center,size,role)


def cap_section(asset,name,start,end,cross,bottom,height,width,z_axis,role,section,miters):
    pts=[]
    for along,slope in zip((start,end),miters,strict=True):
        for u,v in section:
            offset=u*width*.5
            extension=along+slope*offset
            px=cross+offset if z_axis else extension
            pz=extension if z_axis else cross-offset
            pts.append((px,bottom+v*height,pz))
    n=len(section)
    faces=[tuple(reversed(range(n))),tuple(range(n,2*n))]
    for i in range(n):
        j=(i+1)%n
        faces.append((i,j,j+n,i+n))
    asset.add(name,pts,faces,role)


def wall(layout):
    asset=Asset(NAME,(16.26,1.120,14.46))
    walls=read_boxes("courtyardWalls",layout)
    caps=read_boxes("courtyardCaps",layout)
    miters=read_boxes("courtyardCapMiters",layout)
    bed=((-1,0),(1,0),(1,1),(-1,1))
    # Cross section includes sloped eaves and a broad ridge.
    tile=((-1,0),(1,0),(1,.40),(.55,.78),(.14,1),
          (-.14,1),(-.55,.78),(-1,.40))
    names=("west return","east return","rear enclosure","west entrance wing","east entrance wing")
    for i, ((x,y,z,w,h,d),(cx,cy,cz,cw,ch,cd)) in enumerate(zip(walls,caps,strict=True)):
        z_axis=d>w
        start,end=(z-d*.5,z+d*.5) if z_axis else (x-w*.5,x+w*.5)
        cross=x if z_axis else z
        depth=min(w,d)
        jamb=end-.29 if i==3 else start+.29
        panels=list(spans(start,jamb)) if i==3 else list(spans(jamb,end)) if i==4 else list(spans(start,end))
        for j,(a,b) in enumerate(panels):
            key=f"{names[i]} {j+1:02d}"
            block(asset,key+" grounded masonry foot",a,b,cross,0,.144,depth,z_axis,"yard-plinth")
            block(asset,key+" limewashed wall panel",a,b,cross,.144,y+h*.5,depth,z_axis,"yard-lime")
        if i>=3:
            a,b=(jamb,end) if i==3 else (start,jamb)
            block(asset,names[i]+" pier base",a,b,cross,0,.170,depth,z_axis,"yard-plinth")
            block(asset,names[i]+" upright jamb",a,b,cross,.170,y+h*.5-.049,depth,z_axis,"yard-jamb")
            block(asset,names[i]+" jamb head stone",a,b,cross,y+h*.5-.049,y+h*.5,depth,z_axis,"yard-sill")
        a,b=(cz-cd*.5,cz+cd*.5) if z_axis else (cx-cw*.5,cx+cw*.5)
        section_cross=cx if z_axis else cz
        cap_width=min(cw,cd)
        jamb_cap=b-.29 if i==3 else a+.29
        strips=list(spans(a,jamb_cap)) if i==3 else list(spans(jamb_cap,b)) if i==4 else list(spans(a,b))
        strips=[(p,q,"yard-cap-tile") for p,q in strips]
        if i>=3:
            p,q=(jamb_cap,b) if i==3 else (a,jamb_cap)
            strips.append((p,q,"yard-cap-end"))
        for j,(p,q,role) in enumerate(strips):
            key=f"{names[i]} {j+1:02d}"
            start_miter,end_miter=miters[i]
            trim=(start_miter if math.isclose(p,a) else 0,end_miter if math.isclose(q,b) else 0)
            # Both pieces close along the same diagonal at each 90° corner.
            cap_section(asset,key+" coping bed",p,q,section_cross,cy-ch*.5,.014,cap_width*.88,z_axis,"yard-cap-bed",bed,trim)
            cap_section(asset,key+" capped tile run",p,q,section_cross,cy-ch*.5+.014,ch-.014,cap_width,z_axis,role,tile,trim)
    return asset


base_paint=surface.paint


def paint(role,w,h,density,seed):
    base,orm,grain=base_paint(role,w,h,density,seed)
    if role=="yard-cap-tile":
        y,x=np.indices((h,w),dtype=np.float32)/density
        edge=np.minimum(x%.168,.168-x%.168)
        join=np.exp(-edge*85)
        bloom=np.sin(15*x+7*y)*np.cos(y*21-x*3)
        dark=-17*join+3.4*bloom
        base=np.clip(base.astype(float)+dark[...,None],0,255).astype(np.uint8)
        orm[:,:,1]=np.clip(orm[:,:,1].astype(float)+7*join,0,255).astype(np.uint8)
        grain=grain*.32-join*.67+.14*bloom
    return base,orm,grain


def wall_faces(source,base):
    for part in source["parts"]:
        role=part["role"]
        if role not in ("yard-lime","yard-plinth","yard-jamb"):
            continue
        for face,uv in zip(part["faces"],part["uvs"]):
            points=np.asarray(part["vertices"])[list(face)]
            along=np.argmax([np.ptp(points[:,0]),np.ptp(points[:,2])])*2
            if np.ptp(points[:,1])<.10 or np.ptp(points[:,along])<.14:
                continue
            uv=np.asarray(uv)*source["atlasSize"]
            A=np.column_stack((uv,np.ones(len(uv))))
            ax,ay=np.linalg.lstsq(A,points[:,[along,1]],rcond=None)[0].T
            start=np.floor(uv.min(0)).astype(int)-3
            end=np.ceil(uv.max(0)).astype(int)+4
            ix,iy=start
            ex,ey=end
            vy,vx=np.mgrid[iy:ey,ix:ex]
            x=ax[0]*vx+ax[1]*vy+ax[2]
            y=ay[0]*vx+ay[1]*vy+ay[2]
            patch=(np.sin(x*7+y*9)*np.cos(x*4-y*18)+1)*.5
            eroded=(np.sin(x*20+y*43)+np.cos(x*34-y*28))*.25
            if role=="yard-plinth":
                edge=np.minimum(x%.41,.41-x%.41)
                recess=np.exp(-edge*65)
                shade=patch*7-13*recess
                tint=np.repeat(shade[...,None],3,axis=2)+np.array((-1,0,-1))
            else:
                splash=np.exp(-np.maximum(y-.164,0)*7.2)
                patina=np.clip(splash*(.39+patch+eroded)-.13,0,1)
                tint=patina[...,None]*np.array((-24,-20,-13))+4.6*patch[...,None]
            tone=base[iy:ey,ix:ex].astype(np.float32)
            base[iy:ey,ix:ex]=np.rint(np.clip(tone+tint,0,255)).astype(np.uint8)


def unwrap(work):
    surface.paint=paint
    white=work.parent/"white-assets"/REL
    data=white.read_bytes()
    maps(work,(NAME,),PATHS,PACK,details=wall_faces,packer=pack_charts)
    checker=work.parent/"checker-assets"/REL
    checker.parent.mkdir(parents=True,exist_ok=True)
    white.replace(checker)
    white.write_bytes(data)


if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("stage",choices=("white","maps","finish"))
    parser.add_argument("--work",type=Path,required=True)
    args=parser.parse_args()
    if args.stage=="white":
        layout=(GAME/"HomeLayout.lua").read_text(encoding="utf-8")
        write_closed_white(wall(layout),args.work,REL,PROFILE)
    elif args.stage=="maps":
        unwrap(args.work)
    else:
        finish(args.work,(NAME,),PATHS,(1024,512,768))
