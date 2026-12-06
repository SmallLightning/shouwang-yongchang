"""Seat the three existing stall signs on the underside of their roofs."""
import argparse
import json
from pathlib import Path

import numpy as np

from build_market_stall_frames import BATCHES, ROOFS, STRUCTURES, join_rings, ring, roof_limits
from build_north_residence_walls import source_triangles
from build_props import Asset, GAME, surface, write_bbmodel
from install_farm_terraces import compact
from restore_gable_panels import indices


CENTER_X, CENTER_Z, SIGN_TOP = -.928, .825, 1.625
NEAR = {name: Path(f"quality_models/{name}-wares.glb") for name in STRUCTURES}


def hanger(name):
    roof = source_triangles(GAME/ROOFS[name])
    asset = Asset(f"{name}-sign-hangers", (.36,.31,.06))
    joints = []
    for side, u in (("left",CENTER_X-.105),("right",CENTER_X+.105)):
        lower = ring(u,CENTER_Z,SIGN_TOP-.009,.033,.026,.0035)
        upper = []
        cover = []
        for x,_,z in lower:
            soffit,tile=roof_limits(roof,x,z)
            upper.append((x,soffit+.004,z))
            cover.append(tile-soffit-.004)
        assert min(cover)>.041
        join_rings(asset,f"{side} timber suspension strap",lower,upper,"sign-face")
        joints.append({"board_embed_H":.009,"underside_embed_H":.004,
                       "minimum_tile_cover_H":min(cover)})
    uv=((0,0),(1,0),(1,1),(0,1),(0,2),(2,2),(2,1),(2,0))
    faces=[([part["vertices"][k] for k in face],uv[:len(face)])
           for part in asset.parts for face in part["faces"]]
    attrs=surface.attributes(faces)
    return asset,{key:np.asarray(attrs[key],dtype=np.float32) for key in ("POSITION","NORMAL")},joints


def append(model, parts, world):
    for mesh in model.d["meshes"]:
        for primitive in mesh["primitives"]:
            if "COLOR_0" not in primitive["attributes"] or "TANGENT" in primitive["attributes"]:
                continue
            existing={key:model.read(value) for key,value in primitive["attributes"].items()}
            original=existing["POSITION"]
            original_indices=indices(model,primitive,len(original))
            additions={key:[] for key in existing}
            names=[]
            for name,attrs in parts.items():
                spec=STRUCTURES[name]
                offset=np.array([spec["centerH"][0],0,spec["centerH"][1]],dtype=np.float32) if world else np.zeros(3)
                direction=np.array([-1,1,-1]) if world and spec["facing"]=="north" else np.ones(3)
                local=(original-offset)*direction
                sections=local[original_indices.reshape(-1,3)]
                sign=np.isclose(sections[:,:,1],SIGN_TOP,atol=.00003).all(1)
                sign&=(abs(sections[:,:,0]-CENTER_X)<.181).all(1)
                sign&=(abs(sections[:,:,2]-CENTER_Z)<.031).all(1)
                if not sign.any():
                    continue
                assert sign.sum()==2,name
                sample=original_indices.reshape(-1,3)[sign][0,0]
                n=len(attrs["POSITION"])
                for key,src in existing.items():
                    if key=="POSITION":
                        data=attrs[key]*direction+offset
                    elif key=="NORMAL":
                        data=attrs[key]*direction
                    elif key=="COLOR_0":
                        color=src[sample].copy()
                        color[:3]*=.67
                        data=np.tile(color,(n,1))
                    else:
                        assert key=="TEXCOORD_0",key
                        data=np.tile(src[sample],(n,1))
                    additions[key].append(data)
                names.append(name)
            if len(names)==len(parts):
                points=len(original)+sum(len(a) for a in additions["POSITION"])
                for key in existing:
                    data=np.concatenate((existing[key],*additions[key]))
                    primitive["attributes"][key]=model.acc(data,f"VEC{data.shape[1]}")
                primitive["indices"]=model.acc(np.r_[original_indices,np.arange(len(original),points)],
                                                "SCALAR",5125 if points>65535 else 5123)
                compact(model)
                return (points-len(original))//3
    raise ValueError("The original signboards must share one colored primitive")


def build(root):
    output=root/"fixture-assets"
    parts={}
    report={}
    for name,path in NEAR.items():
        asset,parts[name],joints=hanger(name)
        old=GAME/path
        model=surface.GLB(old)
        count=append(model,{name:parts[name]},False)
        dest=output/path
        dest.parent.mkdir(parents=True,exist_ok=True)
        model.save(dest)
        source=source_triangles(old)
        final=source_triangles(dest)
        np.testing.assert_array_equal(final[:len(source)],source)
        np.testing.assert_array_equal(final.min((0,1)),source.min((0,1)))
        np.testing.assert_array_equal(final.max((0,1)),source.max((0,1)))
        report[name]={"hang_points":joints,"additional_triangles":count,
                      "worktop_H":[.6235,1.3485,.605,1.045,.525],
                      "floor_to_plaque_H":1.175-.06}
        if name=="market-stall-01":
            write_bbmodel(asset,root/"招牌吊件.bbmodel")
    for path in BATCHES:
        model=surface.GLB(GAME/path)
        original_draws=sum(len(m["primitives"]) for m in model.d["meshes"])
        count=append(model,parts,True)
        assert sum(len(m["primitives"]) for m in model.d["meshes"])==original_draws
        dest=output/path
        dest.parent.mkdir(parents=True,exist_ok=True)
        model.save(dest)
        report[str(path.as_posix())]={"additional_triangles":count,"draws":original_draws}
    (root/"sign-and-table.json").write_text(json.dumps(report,indent=2)+"\n",encoding="utf8")


if __name__=="__main__":
    parser=argparse.ArgumentParser()
    parser.add_argument("evidence",type=Path)
    build(parser.parse_args().evidence)
