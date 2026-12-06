"""Fit a forge wall kit to the existing workshop, with a masonry hearth lining."""

import argparse
import json
from pathlib import Path

import numpy as np

from build_estate_villa import board
from build_granary_shell import (BATCHES, WALLS, append_in_batch, images_from, measure_walls,
                                 overhead_faces, split_export, vent_clearance, wall_maps,
                                 wall_white, window_bay)
from build_props import Asset, GAME, finish, surface
from install_farm_terraces import compact
from restore_gable_panels import indices


NAME = "smith-wall-kit"
PATHS = {w: f"models/smith-main_{w}.glb" for w in WALLS}
COMBINED = {NAME: "workshop-authoring/smith-wall-kit.glb"}
ORIGIN = np.array((122.85404, 0, 48.93167))
BASE, TOP = .12, 2.50
PLINTH, PLATE = .498, 2.355
DOOR = (-.73,.73,BASE,1.77)
VENT = (-1.764,-1.264,1.39,1.77)
BAKE = (.0035, .0021, .037, .013, .025)
PACK = {NAME: (1536, (101, 94, 86, 78, 70, 62, 52, 44))}
TRIMS = {
    "front": ((1.02,1.94,1.30,1.83,120),),
    "rear": ((-1.86,-1.08,.78,1.40,120),(1.08,1.86,.78,1.40,120)),
}

surface.MATERIALS.update({
    "smith-lime": ((190, 178, 153), .96, "stone"),
    "smith-wall-elm": ((103, 76, 58), .91, "wood"),
    "smith-eave-elm": ((86, 62, 48), .93, "wood"),
    "smith-wall-sill": ((145, 135, 112), .95, "stone"),
    "smith-wall-mortar": ((111, 104, 95), .98, "stone"),
    "smith-foot-0": ((138, 134, 119), .94, "stone"),
    "smith-foot-1": ((154, 143, 123), .94, "stone"),
    "smith-foot-2": ((132, 125, 110), .95, "stone"),
    "smith-lining-0": ((99, 94, 88), .94, "stone"),
    "smith-lining-1": ((110, 101, 90), .94, "stone"),
    "smith-lining-2": ((90, 90, 85), .95, "stone"),
    "smith-lining-3": ((104, 98, 90), .95, "stone"),
    "smith-lining-mortar": ((76, 74, 69), .98, "stone"),
})


def wall_kit():
    kit=Asset(NAME,(4.90,TOP,4.65))
    for wall in WALLS:
        end=wall in ("left","right")
        sign=-1 if wall in ("rear","left") else 1
        span=2.165 if end else 2.45
        inner,outer=(2.29,2.45) if end else (2.165,2.325)

        def part(name,a,b,y0,y1,v0,v1,material):
            v0,v1=sorted((sign*v0,sign*v1))
            box=(v0,v1,y0,y1,a,b) if end else (a,b,y0,y1,v0,v1)
            board(kit,f"{wall}::{name}",box,material)

        if wall=="front":
            window_bay(kit,(-span,DOOR[0],PLINTH,PLATE),VENT,inner,outer-.022,"smith-lime")
            spans=((DOOR[0],DOOR[1],DOOR[3]),(DOOR[1],span,PLINTH))
            piers=((-span,DOOR[0]),(DOOR[1],span))
        else:
            spans=((-span,span,PLINTH),)
            piers=((-span,span),)

        for i,(a,b,floor) in enumerate(spans):
            part(f"Set-back lime bay {i}",a,b,floor,PLATE,
                 inner+(0 if wall=="front" else .042),outer-.022,"smith-lime")
        part("Continuous plate under timber roof", -span,span,PLATE,TOP,
             inner,outer-.009,"smith-eave-elm")

        for i,(a,b) in enumerate(piers):
            part(f"Bedded wall foot {i}",a,b,BASE,PLINTH-.045,
                 inner+.017 if wall!="front" else inner,outer-.028,"smith-wall-mortar")
            part(f"Open drip edge under plaster {i}",a,b,PLINTH-.045,PLINTH,
                 inner+.017 if wall!="front" else inner,outer,"smith-wall-sill")
            for courses in range(2):
                splits=[a]
                x=a+(.31 if courses else .56)
                while x<b-.24:
                    splits.append(x)
                    x+=.50+.08*(len(splits)%3)
                splits.append(b)
                for j,(lo,hi) in enumerate(zip(splits,splits[1:])):
                    y=BASE+courses*.167
                    part(f"Wall footing stone {i}.{courses}.{j}",
                         lo+(.006 if lo>a else 0),hi-(.006 if hi<b else 0),y+.005,y+.161,
                         outer-.037,outer-.004*(j%3+1),f"smith-foot-{(j+courses+i)%3}")

        if end:
            for i,post in enumerate((-2.077,-.68,.71,2.077)):
                part(f"Exterior post {i}",post-.087,post+.087,PLINTH,PLATE,
                     outer-.031,outer-.002,"smith-wall-elm")
        if wall=="rear":
            for i,post in enumerate((-.62,.81)):
                part(f"Rear bay post {i}",post-.069,post+.069,PLINTH,PLATE,
                     outer-.032,outer-.002,"smith-wall-elm")
        if wall!="front":
            part("Interior lower wall binding", -span,span,PLINTH-.032,PLINTH+.030,
                 inner+.013,inner+.051,"smith-eave-elm")
            clean_posts = {"rear":(-.49,.77,1.95),"left":(.35,1.78),"right":(-1.83,-.63,.64,1.82)}
            for i,post in enumerate(clean_posts[wall]):
                part(f"Interior tie {i}",post-.054,post+.054,PLINTH+.030,PLATE,
                     inner+.014,inner+.051,"smith-wall-elm")

        if wall in ("rear","left"):
            # A masonry heat shield follows the two surveyed inner wall planes.
            # Its rim shares the original wall face at both limbs of the corner.
            a,b=(-span,-.53) if wall=="rear" else (-span,-.24)
            courses=6 if wall=="rear" else 5
            rise=.222
            top=BASE+courses*rise
            part("Interior masonry lining bed",a,b,BASE,top,inner+.009,inner+.046,
                 "smith-lining-mortar")
            part("Interior refractory coping",a,b,top,top+.051,inner,inner+.046,
                 "smith-wall-sill")
            for row in range(courses):
                breaks=[a]
                first=a+.24 if row%2 else a+.47
                while first<b-.205:
                    breaks.append(first)
                    first+=.397+.05*(len(breaks)%3)
                breaks.append(b)
                for col,(j,k) in enumerate(zip(breaks,breaks[1:])):
                    floor=BASE+row*rise
                    setback=(row+col)%3*.002
                    part(f"Interior heat-shield brick {row}.{col}",j+.005,k-.005,
                         floor+.005,floor+rise-.005,inner+setback,inner+.023,
                         f"smith-lining-{(col*3+row)%4}")
    return kit


def wear(source,base):
    for part in source["parts"]:
        if part["role"]!="smith-lime":
            continue
        wall=part["name"].split("::",1)[0]
        normal_axis=0 if wall in ("left","right") else 2
        outward=-1 if wall in ("left","rear") else 1
        for face, uv in zip(part["faces"],part["uvs"]):
            pos=np.asarray(part["vertices"])[list(face)]
            span=np.ptp(pos,axis=0)
            if span[1]<.15 or span[2-normal_axis]<.20:
                continue
            normal=np.cross(pos[1]-pos[0],pos[2]-pos[0])
            inside=normal[normal_axis]*outward<0
            coords=np.asarray(uv)*source["atlasSize"]
            uh,vh=np.linalg.lstsq(np.column_stack((coords,np.ones(len(coords)))),
                                  pos[:,[2-normal_axis,1]],rcond=None)[0].T
            x0,y0=np.maximum(np.floor(coords.min(0)).astype(int)-2,0)
            x1,y1=np.minimum(np.ceil(coords.max(0)).astype(int)+3,source["atlasSize"])
            vy,vx=np.mgrid[y0:y1,x0:x1]
            u=uh[0]*vx+uh[1]*vy+uh[2]
            y=vh[0]*vx+vh[1]*vy+vh[2]
            shade=np.sin(u*6+y*11)*np.cos(u*12-y*8)+.48*np.cos(u*35+y*14)+.21*np.sin(y*103+u*109)
            splash=np.exp(-np.maximum(y-.51,0)*6.5)
            shadow=np.exp(-np.maximum(PLATE-y,0)*13)
            tone=3.4*shade-13*splash-7*shadow
            if inside and wall in ("rear","left"):
                center=-1.70 if wall=="rear" else -1.34
                soot=np.exp(-((u-center)/.74)**2)*np.clip((y-.94)/.83,0,1)
                tone-=soot*31
            base[y0:y1,x0:x1]=np.rint(np.clip(np.array((190,178,153))+tone[...,None],0,255)).astype(np.uint8)


def trim_false_shutters(work,baseline,stage):
    removed=[]
    for wall,entries in TRIMS.items():
        rel=f"quality_models/smith-main-{wall}-joinery.glb"
        model=surface.GLB(baseline/rel)
        primitive=model.d["meshes"][0]["primitives"][0]
        xyz=model.read(primitive["attributes"]["POSITION"])
        index=indices(model,primitive,len(xyz)).reshape(-1,3)
        pos=xyz[index]
        selected=np.zeros(len(pos),dtype=bool)
        for x0,x1,y0,y1,n in entries:
            mask=((pos[:,:,0]>=x0)&(pos[:,:,0]<=x1)&(pos[:,:,1]>=y0)&(pos[:,:,1]<=y1)).all(axis=1)
            assert int(mask.sum())==n,(wall,int(mask.sum()),n)
            selected|=mask
        removed.extend(pos[selected])
        primitive["indices"]=model.acc(index[~selected].ravel(),"SCALAR",5123)
        compact(model)
        target=work.parent/stage/rel
        target.parent.mkdir(parents=True,exist_ok=True)
        model.save(target)
    return np.array(removed)


def unwrap(work, baseline):
    wall_maps(work,NAME,COMBINED,PATHS,PACK,wear)
    for stage in ("white-assets","checker-assets"):
        trim_false_shutters(work,baseline,stage)


def final(work, baseline):
    finish(work,(NAME,),COMBINED,(768,384,512))
    target=work.parent/"candidate-assets"
    source=json.loads((work/NAME/"mesh.json").read_bytes())
    picture=images_from(surface.GLB(target/COMBINED[NAME]))
    opening=vent_clearance(source,(DOOR,VENT))
    split_export(work,"candidate-assets",source,picture,PATHS)
    trims=trim_false_shutters(work,baseline,"candidate-assets")
    batches={f:append_in_batch(f,baseline,target,overhead_faces(source),picture,
                               paths=PATHS,origin=ORIGIN,rotation=np.eye(3),marker="ycSmithShell",
                               asset_name=NAME,remove_trim=trims) for f in BATCHES}
    result={"walls":measure_walls(source,baseline,PATHS),"opening_H":opening,
            "removed_blind_shutters":len(trims),"batches":batches}
    (work.parent/"assembly.json").write_text(json.dumps(result,indent=2)+"\n")


if __name__=="__main__":
    cli=argparse.ArgumentParser(description=__doc__)
    cli.add_argument("stage",choices=("white","maps","finish"))
    cli.add_argument("--work",type=Path,required=True)
    cli.add_argument("--baseline",type=Path,default=GAME)
    args=cli.parse_args()
    if args.stage=="white":
        wall_white(args.work,wall_kit(),COMBINED[NAME],BAKE)
    else:
        {"maps":unwrap,"finish":final}[args.stage](args.work,args.baseline)
