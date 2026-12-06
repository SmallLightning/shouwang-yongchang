"""Rebuild the fitted wall shells for the five north-bank homes."""

import argparse
from collections import Counter
import json
import math
from pathlib import Path

import numpy as np

from build_estate_villa import board
from build_granary_shell import WALLS, face_keys, images_from, split_export, wall_maps, wall_white
from build_props import Asset, GAME, finish, surface
from install_farm_terraces import compact
from restore_gable_panels import RoofAtlas, indices


FIXTURE = GAME.parents[2]/"YC-012A"/"source"/"MAP007.json"
HOUSES = {row["id"]:row for row in json.loads(FIXTURE.read_bytes())["structures"]
          if row["id"].startswith(("north-court-home-","north-house-"))}
REUSE = {"north-house-03":"north-house-02"}
MASTERS = tuple(name for name in HOUSES if name not in REUSE)
COMBINED = {name:f"residence-authoring/{name}.glb" for name in MASTERS}
BATCHES = tuple(Path("scene_new")/(name+".glb") for name in ("explore-north-homes","tactical-scene"))
PACK = {name:(1280,(98,88,79,70,63,56,49,42)) for name in MASTERS}
BAKE = (.0048,.0022,.045,.008,.019)

surface.MATERIALS.update({
    "north-lime": ((184,169,141),.95,"stone"),
    "court-lime": ((189,176,147),.95,"stone"),
    "utility-lime": ((175,156,125),.96,"stone"),
    "north-binder": ((115,95,73),.94,"wood"),
    "north-post": ((126,91,62),.91,"wood"),
    "north-end": ((108,76,53),.94,"wood"),
    "north-mortar": ((119,112,98),.97,"stone"),
    "north-foot-a": ((145,137,118),.96,"stone"),
    "north-foot-b": ((132,125,111),.95,"stone"),
    "north-foot-c": ((152,142,124),.94,"stone"),
    "north-coping": ((144,131,110),.94,"stone"),
})
FOOT = ("north-foot-a","north-foot-b","north-foot-c")


def paths(name):
    return {wall:f"models/{name}_{wall}.glb" for wall in WALLS}


def source_triangles(path):
    glb=surface.GLB(path)
    p,=glb.d["meshes"][0]["primitives"]
    xyz=glb.read(p["attributes"]["POSITION"])
    return xyz[indices(glb,p,len(xyz)).reshape(-1,3)]


def original_bays(baseline,name,wall):
    triangles=source_triangles(baseline/paths(name)[wall])
    # These source files contain one ordered ten-triangle rectangular solid
    # per pier, header, or sill. Recover the original openings from the mesh.
    axis=2 if wall in ("left","right") else 0
    blocks=triangles.reshape(-1,30,3)
    assert (np.ptp(blocks[:,:,axis],axis=1)>0).all() and (np.ptp(blocks[:,:,1],axis=1)>0).all()
    return [(float(b[:,axis].min()),float(b[:,axis].max()),
             float(b[:,1].min()),float(b[:,1].max())) for b in blocks]


def body(name,baseline,*,structure=None,materials=None,rear_posts=False,shared_walls=()):
    spec=structure or HOUSES[name]
    p=spec["profileH"]
    w,d,t=p["width"]*.5,p["depth"]*.5,p["wallThickness"]
    y0,top=p["plinth"],p["eave"]
    base_top=y0+.300
    band=top-.136
    asset=Asset(name,(w*2,top,d*2))
    lime={"north-court-home-01":"court-lime","north-court-home-02":"utility-lime"}.get(name,"north-lime")
    for wall in WALLS:
        end=wall in ("left","right")
        sign=-1 if wall in ("left","rear") else 1
        outside=w if end else d
        inside=outside-t
        bays=original_bays(baseline,name,wall)

        def part(label,a,b,lo,hi,left,right,material):
            material=(materials or {}).get(material,material)
            if min(b-a,hi-lo,right-left)<.0001:
                return
            n0,n1=sorted((sign*left,sign*right))
            limits=(n0,n1,lo,hi,a,b) if end else (a,b,lo,hi,n0,n1)
            board(asset,f"{wall}::{label}",limits,material)

        def plinth(a,b,base,i):
            part(f"Stone bed {i}",a,b,base,base_top-.035,inside,outside-.032,"north-mortar")
            part(f"Sill course {i}",a,b,base_top-.035,base_top,inside,outside-.002,"north-coping")
            for course in range(2):
                run=a+(.26 if course else .42)
                bounds=[a]
                while run<b-.20:
                    bounds.append(run)
                    run+=.44+.06*(len(bounds)%3)
                bounds.append(b)
                for j,(lo,hi) in enumerate(zip(bounds,bounds[1:])):
                    floor=base+course*.1325
                    part(f"Stone facing {i}.{course}.{j}",lo+(.005 if j else 0),
                         hi-(.005 if j+2<len(bounds) else 0),floor+.004,floor+.128,
                         outside-.04,outside-.003-(j+course)%3*.003,FOOT[(j+course+i)%3])

        if wall in shared_walls:
            (a,b,floor,ceiling),=bays
            # Each room retains its own finished lining, inside the surveyed
            # face. A shallow set-back at the seam keeps outside faces apart.
            part("Party wall base",a,b,floor,base_top,inside,outside-.003,"north-mortar")
            part("Party wall plaster",a,b,base_top,ceiling,inside,outside-.003,lime)
            continue

        for i,(a,b,floor,ceiling) in enumerate(bays):
            # Keep the old inside face, and retain every reveal across its
            # full thickness. The existing hinge/window trim stays independent.
            floor=y0 if abs(floor-y0)<.00001 else floor
            ceiling=top if abs(ceiling-top)<.00001 else ceiling
            if floor==y0:
                plinth(a,b,floor,i)
                floor=base_top
            part(f"Plaster infill {i}",a,b,floor,min(ceiling,band),inside,outside-(.024 if end else .004),lime)
            part(f"Head plate {i}",a,b,max(floor,band),ceiling,inside,outside-.002,
                 "north-end" if end else "north-binder")
        if end or (rear_posts and wall=="rear"):
            a,b,_,_=bays[0]
            for i,u in enumerate(np.linspace(a+.075,b-.075,4 if d>2 else 3)):
                part(f"Side upright {i}",u-.055,u+.055,base_top,band, outside-.026,outside,"north-post")
                part(f"Seated post foot {i}",u-.071,u+.071,base_top-.061,base_top,
                     outside-.036,outside,"north-coping")
    return asset


def white(work,baseline):
    for name in MASTERS:
        wall_white(work,body(name,baseline),COMBINED[name],BAKE)


def split_stage(work,stage,master):
    for name,other in REUSE.items():
        if master!=other:
            continue
        for side,dest in paths(name).items():
            target=work.parent/stage/dest
            target.parent.mkdir(parents=True,exist_ok=True)
            target.write_bytes((work.parent/stage/paths(master)[side]).read_bytes())


def unwrap(work):
    for name in MASTERS:
        wall_maps(work,name,COMBINED,paths(name),PACK,lambda *_:None)
        for stage in ("white-assets","checker-assets"):
            split_stage(work,stage,name)


def outer_faces(mesh):
    parts=[]
    for part in mesh["parts"]:
        wall,label=part["name"].split("::",1)
        if label.startswith("Party wall "):
            continue
        axis=0 if wall in ("left","right") else 2
        sign=-1 if wall in ("left","rear") else 1
        xyz=np.asarray(part["vertices"])
        depth=xyz[:,axis]*sign
        lower=xyz[:,1].min()
        if label.startswith(("Stone facing","Side upright")):
            chosen=[i for i,f in enumerate(part["faces"]) if np.min(depth[list(f)])>=depth.max()-.00001]
        else:
            chosen=[i for i,f in enumerate(part["faces"]) if np.max(depth[list(f)])>depth.min()
                    and np.max(xyz[list(f),1])>lower]
        parts.append(dict(part,faces=[part["faces"][i] for i in chosen],
                          uvs=[part["uvs"][i] for i in chosen]))
    return surface.attributes(surface.prop_faces({"parts":parts}))


def transform(name,structures=HOUSES):
    spec=structures[name]
    theta=math.radians({"south":0,"east":90,"north":180,"west":-90}[spec["facing"]])
    c,s=math.cos(theta),math.sin(theta)
    return np.array((spec["centerH"][0],0,spec["centerH"][1])),np.array(((c,0,-s),(0,1,0),(s,0,c)))


def update_batch(path,baseline,output,sources,*,structures=HOUSES,reuse=REUSE,marker="ycNorthResidenceWalls",source_for_batch=source_triangles):
    model=surface.GLB(baseline/path)
    slot=model.d["meshes"][0]["primitives"]
    primitive=slot[1]
    points=model.read(primitive["attributes"]["POSITION"])
    base_indices=indices(model,primitive,len(points)).reshape(-1,3)
    expected=Counter()
    for name in structures:
        offset,rotation=transform(name,structures)
        for item in paths(name).values():
            expected.update(face_keys(source_for_batch(baseline/item)@rotation+offset))
    keys=face_keys(points[base_indices])
    drop=np.array([k in expected for k in keys])
    assert Counter(k for k,t in zip(keys,drop,strict=True) if t)==expected,path
    keep=base_indices[~drop].ravel()
    render=primitive
    attrs={k:model.read(i) for k,i in render["attributes"].items()}
    count=len(attrs["POSITION"])
    new_arrays={k:[v] for k,v in attrs.items()}
    atlas=RoofAtlas(model,render,active_indices=keep,empty_size=512)
    tiles={}
    for name in structures:
        master=reuse.get(name,name)
        geometry,pictures=sources[master]
        if master not in tiles:
            for size in (192,160,144,128,112,96):
                try:
                    tiles[master]=atlas.add(pictures[:len(atlas.bitmaps)],size)
                    break
                except AssertionError:
                    if size==96:
                        raise
        tile,scale=tiles[master]
        offset,rotation=transform(name,structures)
        data={k:np.asarray(v,dtype=np.float32).copy() for k,v in geometry.items()}
        data["POSITION"]=data["POSITION"]@rotation+offset
        data["NORMAL"]=data["NORMAL"]@rotation
        data["TANGENT"][:,:3]=data["TANGENT"][:,:3]@rotation
        data["TEXCOORD_0"]=data["TEXCOORD_0"]*scale+tile
        if "COLOR_0" in attrs:
            data["COLOR_0"]=np.ones((len(data["POSITION"]),attrs["COLOR_0"].shape[1]))
        for key in attrs:
            new_arrays[key].append(data[key])
    curves={k:np.concatenate(v) for k,v in new_arrays.items()}
    render["attributes"]={k:model.acc(v,f"VEC{v.shape[1]}") for k,v in curves.items()}
    end=len(curves["POSITION"])
    render["indices"]=model.acc(np.concatenate((keep,np.arange(count,end))),"SCALAR",
                                 5125 if end>65535 else 5123)
    atlas.embed()
    compact(model)
    model.d["asset"].setdefault("extras",{})[marker]=list(structures)
    target=output/path
    target.parent.mkdir(parents=True,exist_ok=True)
    model.save(target)
    original,updated=surface.GLB(baseline/path),surface.GLB(target)
    for index,(old,new) in enumerate(zip(original.d["meshes"][0]["primitives"],
                                           updated.d["meshes"][0]["primitives"],strict=True)):
        for key,acc in old["attributes"].items():
            values=original.read(acc)
            order=keep if index==1 else indices(original,old,len(values))
            new_values=updated.read(new["attributes"][key])
            order_after=indices(updated,new,len(new_values))[:len(order)]
            np.testing.assert_array_equal(values[order],new_values[order_after])
    return {"removed":int(drop.sum()),"inserted":(end-count)//3,
            "retained_draw_count":len(slot),
            "atlas_tile_pixels":{k:round(s[1][0]*atlas.w) for k,s in tiles.items()},
            "retained_triangle_attributes_identical":True}


def assembly(work,baseline):
    finish(work,MASTERS,COMBINED,(896,512,640))
    output=work.parent/"candidate-assets"
    assets={}
    for master in MASTERS:
        source=json.loads((work/master/"mesh.json").read_bytes())
        textures=images_from(surface.GLB(output/COMBINED[master]))
        split_export(work,"candidate-assets",source,textures,paths(master))
        split_stage(work,"candidate-assets",master)
        assets[master]=(outer_faces(source),textures)
    report={str(path):update_batch(path,baseline,output,assets) for path in BATCHES}
    (work.parent/"assembly.json").write_text(json.dumps(report,indent=2)+"\n",encoding="utf8")


if __name__=="__main__":
    cli=argparse.ArgumentParser(description=__doc__)
    cli.add_argument("stage",choices=("white","maps","finish"))
    cli.add_argument("--work",type=Path,required=True)
    cli.add_argument("--baseline",type=Path,required=True)
    args=cli.parse_args()
    if args.stage=="white":
        white(args.work,args.baseline)
    elif args.stage=="maps":
        unwrap(args.work)
    else:
        assembly(args.work,args.baseline)
