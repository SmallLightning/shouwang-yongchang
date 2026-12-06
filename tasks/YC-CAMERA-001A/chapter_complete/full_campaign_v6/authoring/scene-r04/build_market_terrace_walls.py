"""Build fitted marketplace terrace walls with separate party-wall linings."""

import argparse
import json
from functools import partial
from pathlib import Path

import numpy as np

from build_granary_shell import images_from, parts_in, wall_maps, wall_white
from build_north_residence_walls import BAKE, FIXTURE, body, outer_faces, paths, source_triangles, update_batch
from build_props import finish, surface
from build_south_residence_walls import cropped_atlas, exterior_plaster


STRUCTURES={row["id"]:row for row in json.loads(FIXTURE.read_bytes())["structures"]
            if row["id"].startswith("market-row-")}
PARTY={"market-row-01":("right",),"market-row-02":("left","right"),"market-row-03":("left",)}
PACK={name:(1024,(94,84,74,64,55,48,42)) for name in STRUCTURES}
FULL={name:f"market-authoring/{name}.glb" for name in STRUCTURES}
BATCHES=tuple(Path("scene_new")/(name+".glb") for name in ("explore-market","tactical-scene"))
MATERIALS={
    "north-lime":("market-plaster",(190,175,151),.95,"stone"),
    "north-mortar":("market-rubble",(116,109,98),.96,"stone"),
    "north-coping":("market-sill",(145,134,114),.92,"stone"),
    "north-post":("market-timber",(121,90,66),.93,"wood"),
    "north-binder":("market-lintel",(113,82,59),.92,"wood"),
}
surface.MATERIALS.update({key:(rgb,r,kind) for key,rgb,r,kind in MATERIALS.values()})
SURFACES={key:entry[0] for key,entry in MATERIALS.items()}
WEATHER=partial(exterior_plaster,role="market-plaster",sill=.51,eave=2.29)


END_RETURNS={"market-row-01":("left",-1),"market-row-03":("right",1)}


def fit_end_returns(asset, key, baseline):
    if key not in END_RETURNS:
        return
    side,sign=END_RETURNS[key]
    older=source_triangles(baseline/paths(key)[side])
    xyz=older.reshape(-1,3)
    y0,top=xyz[:,1].min(),xyz[:,1].max()
    edge=(xyz[:,0]*sign).max()
    cap=(xyz[np.isclose(xyz[:,1],top),0]*sign).max()
    assert cap<edge
    for piece in asset.parts:
        if piece["name"].startswith(side+"::"):
            points=np.asarray(piece["vertices"])
            thickness=edge-(edge-cap)*(points[:,1]-y0)/(top-y0)
            points[:,0]=sign*np.minimum(points[:,0]*sign,thickness)
            piece["vertices"]=points.tolist()


def batch_source(path):
    triangles=source_triangles(path).copy()
    for key,(side,sign) in END_RETURNS.items():
        if path.stem==key+"_"+side:
            # The old overview batch was baked before the near end wall's
            # upper edge was drawn in. Reconstruct those surveyed triangles.
            x=triangles[:,:,0]
            y=triangles[:,:,1]
            outside=(x*sign).max()
            on_top=np.isclose(y,y.max())
            top_edge=(x[on_top]*sign).max()
            assert top_edge<outside
            x[on_top & np.isclose(x*sign,top_edge)]=outside*sign
            break
    return triangles


def white_and_maps(work, baseline):
    for key,spec in STRUCTURES.items():
        asset=body(key,baseline,structure=spec,materials=SURFACES,shared_walls=PARTY[key])
        fit_end_returns(asset,key,baseline)
        wall_white(work,asset,FULL[key],BAKE)
        wall_maps(work,key,FULL,paths(key),PACK,WEATHER)


def solid_candidates(work, baseline):
    output=work.parent/"candidate-assets"
    finish(work,tuple(STRUCTURES),FULL,(768,384,512))
    sources={}
    local={}
    for key in STRUCTURES:
        mesh=json.loads((work/key/"mesh.json").read_bytes())
        images=images_from(surface.GLB(output/FULL[key]))
        sources[key]=(outer_faces(mesh),images)
        for side,file in paths(key).items():
            attrs=surface.attributes(surface.prop_faces(parts_in(mesh,side)))
            crops=cropped_atlas(attrs,images)
            target=output/file
            target.parent.mkdir(parents=True,exist_ok=True)
            surface.export(target,[(attrs,crops)])
            local[file]={"side":side,"party_wall":side in PARTY[key],
                         "triangles":len(attrs["POSITION"])//3,
                         "texture_px":[list(img.shape[1::-1]) for img in crops]}
    batches={p.as_posix():update_batch(p,baseline,output,sources,structures=STRUCTURES,
                                       reuse={},marker="ycMarketTerraceWalls",source_for_batch=batch_source) for p in BATCHES}
    report={"local_walls":local,"batches":batches}
    (work.parent/"assembly.json").write_text(json.dumps(report,indent=2)+"\n",encoding="utf8")


if __name__=="__main__":
    cli=argparse.ArgumentParser(description=__doc__)
    cli.add_argument("stage",choices=("prepare","finish"))
    cli.add_argument("--review",type=Path,required=True)
    args=cli.parse_args()
    root=args.review.resolve()
    {"prepare":white_and_maps,"finish":solid_candidates}[args.stage](root/"work",root/"before-assets")
