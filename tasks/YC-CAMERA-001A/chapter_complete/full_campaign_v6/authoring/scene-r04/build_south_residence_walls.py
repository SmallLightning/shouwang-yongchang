"""Rebuild the south-bank residential shells within the surveyed door openings."""

import argparse
from functools import reduce
import json
from math import gcd
from pathlib import Path

import numpy as np

from build_granary_shell import images_from, parts_in, wall_maps, wall_white
from build_north_residence_walls import FIXTURE, GAME, BAKE, body, outer_faces, paths, update_batch
from build_props import finish, surface


STRUCTURES={row["id"]:row for row in json.loads(FIXTURE.read_bytes())["structures"]
            if row["id"].startswith("south-house-")}
REUSE={"south-house-03":"south-house-02"}
MASTERS=tuple(key for key in STRUCTURES if key not in REUSE)
ASSEMBLED={name:f"residence-authoring/{name}.glb" for name in MASTERS}
BATCHES=tuple(Path("scene_new")/(name+".glb") for name in ("explore-south-homes","tactical-scene"))
PACK={name:(1024,(91,81,72,64,57,50,44)) for name in MASTERS}
MATERIALS={
    "north-lime": ("south-plaster", (187,173,148), .95, "stone"),
    "north-mortar": ("south-mortar", (111,106,94), .96, "stone"),
    "north-foot-a": ("south-stone-light", (145,139,120), .96, "stone"),
    "north-foot-b": ("south-stone-medium", (128,124,110), .94, "stone"),
    "north-foot-c": ("south-stone-gold", (149,140,117), .95, "stone"),
    "north-post": ("south-wood", (120,86,59), .92, "wood"),
}
surface.MATERIALS.update({name:(rgb,roughness,family) for name,rgb,roughness,family in MATERIALS.values()})
OVERRIDES={old:material[0] for old,material in MATERIALS.items()}


def exterior_plaster(mesh, base, *, role="south-plaster", sill=.62, eave=2.59):
    """Weather the lower plaster and the lintel shadow in wall coordinates."""
    atlas=mesh["atlasSize"]
    for part in mesh["parts"]:
        if part["role"]!=role or "Party wall " in part["name"]:
            continue
        wall=part["name"].split("::",1)[0]
        cross,along=(0,2) if wall in ("left","right") else (2,0)
        sign=-1 if wall in ("left","rear") else 1
        vertices=np.asarray(part["vertices"])
        outside=(vertices[:,cross]*sign).max()
        for face,chart in zip(part["faces"],part["uvs"],strict=True):
            xyz=vertices[list(face)]
            if np.any(xyz[:,cross]*sign<outside-.0001) or np.ptp(xyz[:,1])<.15:
                continue
            pixels=np.asarray(chart)*atlas
            world=np.linalg.lstsq(np.column_stack((pixels,np.ones(len(pixels)))),xyz[:,[along,1]],rcond=None)[0]
            lo=np.maximum(0,np.floor(pixels.min(0)).astype(int)-1)
            hi=np.minimum(atlas,np.ceil(pixels.max(0)).astype(int)+2)
            py,px=np.mgrid[lo[1]:hi[1],lo[0]:hi[0]]
            coord=(np.stack((px,py,np.ones_like(px)),axis=-1)@world)
            u,y=coord[:,:,0],coord[:,:,1]
            edge=sill+.041*np.sin(u*6.7)+.013*np.cos(u*21.1)
            damp=np.clip((edge-y)*9,0,.85)
            under=np.exp(-np.maximum(eave-y,0)*13)
            patch=base[lo[1]:hi[1],lo[0]:hi[0]]
            tone=damp[:,:,None]*(-19,-17,-9)+under[:,:,None]*(-8,-6,-3)
            patch[:]=np.rint(np.clip(patch.astype(float)+tone,0,255)).astype(np.uint8)


def reuse_shell(output, assets):
    for name,master in REUSE.items():
        for face,relative in paths(name).items():
            target=output/relative
            target.parent.mkdir(parents=True,exist_ok=True)
            target.write_bytes((output/paths(master)[face]).read_bytes())
            assets[relative]={"source":master,"shared_mesh":paths(master)[face]}


def white_and_maps(work, baseline):
    for name in MASTERS:
        asset=body(name,baseline,structure=STRUCTURES[name],materials=OVERRIDES,rear_posts=True)
        wall_white(work,asset,ASSEMBLED[name],BAKE)
        wall_maps(work,name,ASSEMBLED,paths(name),PACK,exterior_plaster)
    for stage in ("white-assets","checker-assets"):
        reuse_shell(work.parent/stage,{})


def cropped_atlas(attributes, pictures):
    # Use an alignment grid common to every map so the UV represents exactly
    # the same original texels in base color, roughness and the tangent normal.
    grid_x=reduce(gcd,(p.width for p in pictures))
    grid_y=reduce(gcd,(p.height for p in pictures))
    grid=np.array((grid_x,grid_y))
    uv=np.asarray(attributes["TEXCOORD_0"],dtype=np.float64)
    a=np.maximum(0,np.floor(uv.min(0)*grid).astype(int)-1)
    b=np.minimum(grid,np.ceil(uv.max(0)*grid).astype(int)+1)
    low,extent=a/grid,(b-a)/grid
    assert np.all(extent>0)
    cropped=[]
    for image in pictures:
        block=np.array((image.width//grid_x,image.height//grid_y))
        x0,y0=a*block
        x1,y1=b*block
        cropped.append(np.asarray(image.crop((x0,y0,x1,y1))))
    remapped=(uv-low)/extent
    assert (remapped>=0).all() and (remapped<=1).all()
    np.testing.assert_allclose(remapped*extent+low,uv,atol=1e-7,rtol=0)
    attributes["TEXCOORD_0"]=remapped
    return tuple(cropped)


def solid_candidates(work, baseline):
    output=work.parent/"candidate-assets"
    finish(work,MASTERS,ASSEMBLED,(768,384,512))
    full={}
    usage={}
    for name in MASTERS:
        mesh=json.loads((work/name/"mesh.json").read_bytes())
        maps_in=images_from(surface.GLB(output/ASSEMBLED[name]))
        full[name]=(outer_faces(mesh),maps_in)
        for face,relative in paths(name).items():
            attrs=surface.attributes(surface.prop_faces(parts_in(mesh,face)))
            crops=cropped_atlas(attrs,maps_in)
            target=output/relative
            target.parent.mkdir(parents=True,exist_ok=True)
            surface.export(target,[(attrs,crops)])
            usage[relative]={"map_source":name,"texture_px":[list(p.shape[1::-1]) for p in crops],
                             "triangles":len(attrs["POSITION"])//3}
    reuse_shell(output,usage)
    batches={p.as_posix():update_batch(p,baseline,output,full,structures=STRUCTURES,
                                       reuse=REUSE,marker="ycSouthResidenceWalls") for p in BATCHES}
    summary={"local_walls":usage,"batches":batches}
    (work.parent/"assembly.json").write_text(json.dumps(summary,indent=2)+"\n",encoding="utf8")


if __name__=="__main__":
    cli=argparse.ArgumentParser(description=__doc__)
    cli.add_argument("stage",choices=("prepare","finish"))
    cli.add_argument("--review",type=Path,required=True)
    args=cli.parse_args()
    root=args.review.resolve()
    {"prepare":white_and_maps,"finish":solid_candidates}[args.stage](root/"work",root/"before-assets")
