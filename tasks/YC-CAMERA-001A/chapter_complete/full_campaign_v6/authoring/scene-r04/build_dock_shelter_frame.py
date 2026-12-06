"""Fit the dock shelter's four posts, eave beams and roof seats to the installed kit."""
import argparse
from collections import Counter
import json
from pathlib import Path

import numpy as np
from PIL import Image

from build_granary_shell import images_from, parts_in, write_closed_white
from build_market_stall_frames import attach_bearings, join_rings, ring, roof_limits, verify_retained
from build_north_residence_walls import face_keys, paths, source_triangles
from build_props import Asset, beam_between, finish, maps, surface
from build_road_props import pack_charts
from build_south_residence_walls import cropped_atlas
from fit_market_stall_collisions import edit_contract, edit_native, edit_planar, ring_limits
from restore_gable_panels import indices

KEY="dock-landing"
KIT="dock-landing-frame"
ANCHOR=np.array((52.45393,0,62.0603))
POSTS=paths(KEY)
BEAMS={f"{side}-beam":Path(f"quality_models/{KEY}-{side}-joinery.glb") for side in ("front","rear")}
ROOF=Path(f"models/{KEY}_roof.glb")
TACTICAL=Path("scene_new/tactical-scene.glb")
ASSETS={KIT:f"dock-authoring/{KIT}.glb"}
surface.MATERIALS.update({
    "dock-footing":((138,138,124),.94,"stone"),
    "dock-sealed-wood":((113,86,62),.90,"wood"),
    "dock-wood":((137,107,78),.89,"wood"),
    "dock-wood-light":((152,118,85),.90,"wood"),
    "dock-tenon":((104,75,51),.89,"wood"),
})

def layer(a,label,x,z,y0,y1,w,d,bevel,role):
    join_rings(a,label,ring(x,z,y0,w,d,bevel),ring(x,z,y1,w,d,bevel),role)


def seat(a,label,roof,x,z,start,width,depth,role):
    # Seat on the inner, continuous underside of the rafter. Its outer edge
    # is a visible step in the stock roof mesh.
    inside=z-.024*np.sign(z)
    rim=ring(x,inside,start,width,min(depth,.064),.0055)
    top=[]
    for x,y,z in rim:
        soffit,tile=roof_limits(roof,x,z)
        assert soffit-start>.012 and tile-soffit>.035,(label,x,z,soffit,tile)
        top.append((x,soffit+.004,z))
    join_rings(a,label,rim,top,role)


def frame(baseline):
    a=Asset(KIT,(3.30,2.23,2.45))
    roof=source_triangles(baseline/ROOF)
    for role,relative in POSTS.items():
        old=source_triangles(baseline/relative)
        low,high=old.min((0,1)),old.max((0,1))
        x,_,z=map(float,(low+high)/2)
        base,top=float(low[1]),float(high[1])
        assert np.allclose(high[[0,2]]-low[[0,2]],.14,atol=.00002)
        for title,y0,y1,w,d,b,mat in (
            ("Dressed base",base,.151,.140,.140,.008,"dock-footing"),
            ("Lead edge footing",.148,.186,.128,.128,.006,"dock-footing"),
            ("Weathered upright shoe",.181,.375,.117,.112,.006,"dock-sealed-wood"),
            ("Shaped upright",.371,top-.127,.116,.109,.006,"dock-wood"),
            ("Upper tenon",top-.131,top-.039,.136,.136,.007,"dock-tenon"),
            ("Squared bearing head",top-.047,top,.140,.140,.006,"dock-wood-light"),
        ):
            layer(a,f"{role}::{title}",x,z,y0,y1,w,d,b,mat)
        seat(a,f"roof::Seat {role}",roof,x,z,top-.004,.109,.105,"dock-tenon")
    for role,sign in (("front-beam",1),("rear-beam",-1)):
        z=1.145*sign
        a.box(f"{role}::Continuous timber tie",(0,1.774,z),(3.266,.084,.116),"dock-wood")
        for x in (-.885,0,.885):
            seat(a,f"{role}::Roof purlin {x:+.3f}",roof,x,z,1.810,.093,.095,"dock-tenon")
        for k in (-1,1):
            beam_between(a,f"{role}::Tenoned knee brace {k}",(1.55*k,1.493,z),(1.134*k,1.761,z),
                         .074,.080,"dock-wood")
            a.box(f"{role}::Visible peg {k}",(k*1.518,1.753,z+sign*.065),
                  (.026,.024,.026),"dock-wood-light")
    return a


def post_collision(root):
    baseline=root/"before-assets"
    target=root/"candidate-assets"
    target.mkdir(exist_ok=True)
    source=(baseline/"MAP007.json").read_text(encoding="utf8")
    document=json.loads(source)
    row=next(row for row in document["structures"] if row["id"]==KEY)
    np.testing.assert_allclose(row["centerH"],ANCHOR[[0,2]],atol=1e-7,rtol=0)
    assert row["facing"]=="south"
    feet=[ring_limits((source_triangles(baseline/path)+ANCHOR).reshape(-1,3)[:,[0,2]]) for path in POSTS.values()]
    used=set()
    pairs=[]
    for [old] in row["collisionH"]["coordinates"]:
        low,high=ring_limits(old)
        center=(low+high)*.5
        distances=[np.linalg.norm(center-(lo+hi)*.5) for lo,hi in feet]
        index=int(np.argmin(distances))
        assert index not in used and distances[index]<.62,(old,distances)
        used.add(index)
        lo,hi=feet[index]
        fitted=np.where(np.asarray(old)<center,lo,hi).round(5).tolist()
        pairs.append((old,fitted))
    assert len(used)==4
    changes={KEY:pairs}
    for name,operation in (("village_data.lua",edit_planar),("solids3d.lua",edit_native)):
        content=(baseline/name).read_text(encoding="utf8")
        (target/name).write_text(operation(content,changes),encoding="utf8",newline="\n")
    (target/"MAP007.json").write_text(edit_contract(source,document,changes),encoding="utf8",newline="\n")
    (root/"collision-fit.json").write_text(json.dumps(changes,indent=2)+"\n",encoding="utf8")


def attributes(source,role):
    return surface.attributes(surface.prop_faces(parts_in(source,role)))


def live_shapes(source,pictures,baseline,target):
    for role,relative in (POSTS|BEAMS).items():
        values=attributes(source,role)
        dest=target/relative
        dest.parent.mkdir(parents=True,exist_ok=True)
        surface.export(dest,[(values,cropped_atlas(values,pictures))])
    supports=attributes(source,"roof")
    roof,tile,added=attach_bearings(baseline/ROOF,{KEY:(supports,pictures,1)},None,"ycDockRoofSeats")
    roof.save(target/ROOF)
    verify_retained(baseline/ROOF,target/ROOF)
    return {"near_roof_tile_px":tile,"roof_triangles_added":added}


def tactical(source,pictures,baseline,target):
    model=surface.GLB(baseline/TACTICAL)
    kept={}
    drops={}
    for i,paths_in_plane in ((0,BEAMS),(1,POSTS)):
        expected=Counter()
        for path in paths_in_plane.values():
            expected.update(face_keys(source_triangles(baseline/path)+ANCHOR))
        p=model.d["meshes"][0]["primitives"][i]
        xyz=model.read(p["attributes"]["POSITION"])
        tri=indices(model,p,len(xyz)).reshape(-1,3)
        keys=face_keys(xyz[tri])
        drop=np.array([key in expected for key in keys])
        assert Counter(key for key,missing in zip(keys,drop,strict=True) if missing)==expected
        kept[i]=tri[~drop].ravel()
        drops[i]=int(drop.sum())
        p["indices"]=model.acc(kept[i],"SCALAR",5125 if len(xyz)>65535 else 5123)
    draft=target/"frame-assembly.glb"
    model.save(draft)
    # Remove the hidden top/bottom faces of the nested post rings in the tactical model.
    parts=[]
    for part in source["parts"]:
        if part["name"].startswith(tuple(side+"::" for side in POSTS)):
            layers=range(1 if "Dressed base" in part["name"] else 2,len(part["faces"]))
            part=dict(part,faces=[part["faces"][j] for j in layers],uvs=[part["uvs"][j] for j in layers])
        parts.append(part)
    values=surface.attributes(surface.prop_faces({"parts":parts}))
    glb,tile,added=attach_bearings(draft,{KEY:(values,pictures,1)},
            {KEY+"_roof":{"position":ANCHOR,"yaw":0}},"ycDockShelterFrame")
    dest=target/TACTICAL
    dest.parent.mkdir(parents=True,exist_ok=True)
    glb.save(dest)
    draft.unlink()
    original=surface.GLB(baseline/TACTICAL)
    for i,(a,b) in enumerate(zip(original.d["meshes"][0]["primitives"],glb.d["meshes"][0]["primitives"],strict=True)):
        for name,access in a["attributes"].items():
            data=original.read(access)
            order=kept[i] if i in kept else indices(original,a,len(data))
            new=glb.read(b["attributes"][name])
            np.testing.assert_array_equal(data[order],new[indices(glb,b,len(new))[:len(order)]])
    return {"removed_triangles":sum(drops.values()),"inserted_triangles":added,"atlas_tile_px":tile,
            "draws":len(glb.d["meshes"][0]["primitives"])}


def prepare(root):
    work=root/"work"
    baseline=root/"before-assets"
    write_closed_white(frame(baseline),work,ASSETS[KIT],(.0046,.0015,.044,.008,.022))
    maps(work,(KIT,),ASSETS,{KIT:(512,(170,152,132,114,96,80,65))},details=lambda *_:None,packer=pack_charts)
    path=work/KIT
    geometry=json.loads((path/"mesh.json").read_bytes())
    orm=Image.open(path/"orm.png").convert("RGB")
    normal=Image.new("RGB",orm.size,(128,128,255))
    for mode,color in (("white",Image.new("RGB",orm.size,(191,181,162))),
                       ("checker",Image.open(path/"checker.png").convert("RGB"))):
        live_shapes(geometry,[color,orm,normal],baseline,root/f"{mode}-assets")
    post_collision(root)


def assemble(root):
    work=root/"work"
    baseline=root/"before-assets"
    output=root/"candidate-assets"
    finish(work,(KIT,),ASSETS,(512,256,384))
    pictures=images_from(surface.GLB(output/ASSETS[KIT]))
    geometry=json.loads((work/KIT/"mesh.json").read_bytes())
    near=live_shapes(geometry,pictures,baseline,output)
    (root/"assembly.json").write_text(json.dumps({"near":near,"tactical":tactical(geometry,pictures,baseline,output)},
                                                  indent=2)+"\n",encoding="utf8")


if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("stage",choices=("prepare","finish"))
    parser.add_argument("--review",type=Path,required=True)
    opts=parser.parse_args()
    {"prepare":prepare,"finish":assemble}[opts.stage](opts.review.resolve())
