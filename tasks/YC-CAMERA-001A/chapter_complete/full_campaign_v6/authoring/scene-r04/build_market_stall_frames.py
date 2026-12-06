"""Fit the market stall posts and hidden roof bearings to the existing kit."""

import argparse
import json
from pathlib import Path

import numpy as np
from PIL import Image

from build_estate_pond_walk import write_closed_white
from build_granary_shell import images_from, parts_in
from build_north_residence_walls import FIXTURE, paths, source_triangles, update_batch
from build_props import Asset, finish, maps, surface
from build_road_props import pack_charts
from build_south_residence_walls import cropped_atlas
from restore_gable_panels import indices, integrate


STRUCTURES={row["id"]:row for row in json.loads(FIXTURE.read_bytes())["structures"]
            if row["id"].startswith("market-stall-")}
MASTER="market-stall-01"
KIT="market-stall-frame"
OUTPUT={KIT:f"market-authoring/{KIT}.glb"}
ROOFS={name:Path(f"models/{name}_roof.glb") for name in STRUCTURES}
BATCHES=tuple(Path("scene_new")/(name+".glb") for name in ("explore-market","tactical-scene"))
MATERIALS={
    "stall-dressed-stone":((145,137,119),.95,"stone"),
    "stall-seat-stone":((126,119,105),.95,"stone"),
    "stall-upright":((132,95,67),.91,"wood"),
    "stall-seat-timber":((106,75,53),.93,"wood"),
    "stall-wood-end":((115,83,59),.94,"wood"),
}
surface.MATERIALS.update(MATERIALS)


def roof_limits(triangles,x,z):
    base=triangles[:,0]
    u=triangles[:,1]-base
    v=triangles[:,2]-base
    determinant=u[:,0]*v[:,2]-u[:,2]*v[:,0]
    eligible=np.abs(determinant)>1e-9
    base,u,v,determinant=base[eligible],u[eligible],v[eligible],determinant[eligible]
    dx,dz=x-base[:,0],z-base[:,2]
    s=(dx*v[:,2]-dz*v[:,0])/determinant
    t=(u[:,0]*dz-u[:,2]*dx)/determinant
    keep=(s>=-1e-7)&(t>=-1e-7)&(s+t<=1+1e-7)
    heights=(base[:,1]+s*u[:,1]+t*v[:,1])[keep]
    assert len(heights)>1,(x,z)
    return float(heights.min()),float(heights.max())


def join_rings(asset,name,bottom,top,material):
    count=len(bottom)
    faces=[tuple(range(count)),tuple(reversed(range(count,2*count)))]
    for i in range(count):
        j=(i+1)%count
        faces.append((i,count+i,count+j,j))
    asset.add(name,bottom+top,faces,material)


def ring(x,z,y,w,depth,bevel):
    x0,x1,z0,z1=x-w/2,x+w/2,z-depth/2,z+depth/2
    return [(u,y,v) for u,v in ((x0+bevel,z0),(x1-bevel,z0),(x1,z0+bevel),(x1,z1-bevel),
                               (x1-bevel,z1),(x0+bevel,z1),(x0,z1-bevel),(x0,z0+bevel))]


def frame(baseline):
    kit=Asset(KIT,(2.9,2.25,2.15))
    roofs=[source_triangles(baseline/p) for p in ROOFS.values()]
    contact=[]
    for side,path in paths(MASTER).items():
        old=source_triangles(baseline/path)
        low,high=old.min((0,1)),old.max((0,1))
        x,_,z=map(float,(low+high)*.5)
        base,top=float(low[1]),float(high[1])
        width,depth=float(high[0]-low[0]),float(high[2]-low[2])
        for label,y0,y1,w0,w1,bevel,material in (
            ("Dressed shoe",base,.139,width,width,.009,"stall-dressed-stone"),
            ("Seating stone",.136,.204,.129,.117,.007,"stall-seat-stone"),
            ("Timber post",.199,top-.083,.122,.113,.006,"stall-upright"),
            ("Tenon shoulder",top-.134,top-.066,.131,.131,.007,"stall-seat-timber"),
            ("Bearing capital",top-.071,top,width,width,.008,"stall-wood-end"),
        ):
            join_rings(kit,f"{side}::{label}",ring(x,z,y0,w0,depth*w0/width,bevel),
                       ring(x,z,y1,w1,depth*w1/width,bevel),material)
        bearing=ring(x,z,top-.004,.119,.119,.006)
        sloped=[]
        for u,_,v in bearing:
            limits=np.array([roof_limits(mesh,u,v) for mesh in roofs])
            np.testing.assert_allclose(limits,np.repeat(limits[:1],len(roofs),axis=0),atol=.0001,rtol=0)
            soffit,tile=limits[0]
            assert tile-soffit>.03
            sloped.append((u,soffit+.005,v))
        join_rings(kit,f"bearing::{side} fitted head",bearing,sloped,"stall-seat-timber")
        underside=roof_limits(roofs[0],x,z)[0]
        contact.append({"column":side,"x":float(x),"z":float(z),"old_void_H":underside-top,
                        "bearing_bottom_H":top-.004,"post_top_H":top,
                        "eave_underside_at_post_center_H":underside})
    return kit,contact


def mesh_for(source,role):
    return surface.attributes(surface.prop_faces(parts_in(source,role)))


def attach_bearings(source,inputs,placement,marker):
    for tile in (192,160,128,112,96,80,64):
        glb=surface.GLB(source)
        try:
            added=integrate(glb,inputs,tile,placement,marker=marker,bounds_tolerance=.0041)
            return glb,tile,added
        except AssertionError as exc:
            if tile==64 or "atlas" not in str(exc).lower():
                raise


def verify_retained(old,edited):
    original,new=[surface.GLB(path) for path in (old,edited)]
    for a,b in zip(original.d["meshes"][0]["primitives"],new.d["meshes"][0]["primitives"],strict=True):
        for field,i in a["attributes"].items():
            first=original.read(i)
            current=new.read(b["attributes"][field])
            used=indices(original,a,len(first))
            final=indices(new,b,len(current))[:len(used)]
            np.testing.assert_array_equal(first[used],current[final])


def write_stalls(source,pictures,baseline,output):
    post_report={}
    stage_roofs={}
    bearings=mesh_for(source,"bearing")
    for side,relative in paths(MASTER).items():
        attr=mesh_for(source,side)
        crops=cropped_atlas(attr,pictures)
        output_path=output/relative
        output_path.parent.mkdir(parents=True,exist_ok=True)
        surface.export(output_path,[(attr,crops)])
        post_report[side]={"triangles":len(attr["POSITION"])//3,
                           "texture_px":[list(im.shape[1::-1]) for im in crops]}
        for key in STRUCTURES:
            if key!=MASTER:
                (output/paths(key)[side]).write_bytes(output_path.read_bytes())
    for key,path in ROOFS.items():
        glb,tile,added=attach_bearings(baseline/path,{key:(bearings,pictures,1)},None,"ycStallBearings")
        glb.save(output/path)
        verify_retained(baseline/path,output/path)
        stage_roofs[key]={"retained_draws":len(glb.d["meshes"][0]["primitives"]),"added":added,"tile":tile}
    return post_report,stage_roofs


def prepare(work,baseline):
    asset,contact=frame(baseline)
    write_closed_white(asset,work,OUTPUT[KIT],(.0037,.0011,.046,.007,.018))
    maps(work,(KIT,),OUTPUT,{KIT:(512,(166,145,128,112,100,84,72,60))},
         details=lambda *_:None,packer=pack_charts)
    folder=work/KIT
    mesh=json.loads((folder/"mesh.json").read_bytes())
    orm=Image.open(folder/"orm.png").convert("RGB")
    normal=Image.new("RGB",orm.size,(128,128,255))
    for mode,color in (("white",Image.new("RGB",orm.size,(194,184,166))),
                       ("checker",Image.open(folder/"checker.png").convert("RGB"))):
        write_stalls(mesh,[color,orm,normal],baseline,work.parent/(mode+"-assets"))
    (work.parent/"bearing-fit.json").write_text(json.dumps(contact,indent=2)+"\n",encoding="utf8")


def assembly(work,baseline):
    candidate=work.parent/"candidate-assets"
    finish(work,(KIT,),OUTPUT,(512,256,384))
    pictures=images_from(surface.GLB(candidate/OUTPUT[KIT]))
    source=json.loads((work/KIT/"mesh.json").read_bytes())
    posts,roofs=write_stalls(source,pictures,baseline,candidate)
    contract=json.loads((FIXTURE.parent.parent/"ASSET_CONTRACT.json").read_bytes())
    fixtures={item["id"]:item for item in contract["instances"]}
    outer=[]
    for part in source["parts"]:
        if part["name"].startswith("bearing::"):
            continue
        keep=range(2,len(part["faces"])) if "Dressed shoe" not in part["name"] else range(1,len(part["faces"]))
        outer.append(dict(part,faces=[part["faces"][i] for i in keep],uvs=[part["uvs"][i] for i in keep]))
    far={MASTER:(surface.attributes(surface.prop_faces({"parts":outer})),pictures)}
    reuse={name:MASTER for name in STRUCTURES if name!=MASTER}
    angles=mesh_for(source,"bearing")
    supports={key:(angles,pictures,1) for key in STRUCTURES}
    stats={}
    for path in BATCHES:
        batch=update_batch(path,baseline,candidate,far,structures=STRUCTURES,reuse=reuse,marker="ycStallPosts")
        first=candidate/path
        draft=candidate/("post-only-"+path.name)
        first.replace(draft)
        glb,tile,count=attach_bearings(draft,supports,fixtures,"ycStallBearings")
        glb.save(first)
        verify_retained(draft,first)
        draft.unlink()
        stats[path.as_posix()]={**batch,"bearing_triangles":count,"bearing_atlas_tile_px":tile}
    report={"posts":posts,"near_roofs":roofs,"batches":stats}
    (work.parent/"assembly.json").write_text(json.dumps(report,indent=2)+"\n",encoding="utf8")


if __name__=="__main__":
    cli=argparse.ArgumentParser(description=__doc__)
    cli.add_argument("stage",choices=("prepare","finish"))
    cli.add_argument("--review",type=Path,required=True)
    args=cli.parse_args()
    root=args.review.resolve()
    {"prepare":prepare,"finish":assembly}[args.stage](root/"work",root/"before-assets")
