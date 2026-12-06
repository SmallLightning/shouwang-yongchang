"""Close the north annex eaves and finish the fixed rebates on operable doors."""

import argparse
import json
from pathlib import Path
import sys

import numpy as np

from build_granary_shell import images_from
from build_north_residence_walls import HOUSES, source_triangles
from build_props import Asset, GAME, finish, maps, surface, write_bbmodel
from build_road_props import pack_charts
from build_estate_pond_walk import write_closed_white
from restore_gable_panels import integrate, indices

sys.path.insert(0,str(GAME))
from build_environment_finish import GLB as FinishGLB, door as finish_door
from build_village_doors import HINGE_INSET, SOURCE, ScenicMesh, frame


ANNEX="north-court-home-02"
EAVES="annex-eave-closures"
SECTION={EAVES:f"sections/{EAVES}.glb"}
DOORS=Path("v6models/village-doors")
ROOF=Path(f"models/{ANNEX}_roof.glb")
BATCHES=tuple(Path("scene_new")/(name+".glb") for name in ("explore-north-homes","tactical-scene"))
PROJECTION=(.006,.0011,.044,.008,.016)


def eave_asset():
    p=HOUSES[ANNEX]["profileH"]
    x,y,z=p["width"]/2,p["eave"],p["depth"]/2
    asset=Asset(EAVES,(p["width"]+.44,p["eave"]+.080,p["depth"]))
    for side,label in ((-1,"Left"),(1,"Right")):
        # The inner shoulder seats on the wall plate. The outer edge tucks
        # under the fascia rather than following the tile drip edge.
        profile=((x-.055,y-.002),(x+.178,y-.002),(x+.183,y+.005),
                 (x+.183,y+.016),(x-.055,y+.076))
        n=len(profile)
        vertices=[(side*u,v,w) for w in (-z+.006,z-.006) for u,v in profile]
        faces=[tuple(reversed(range(n))),tuple(range(n,2*n))]
        for i in range(n):
            j=(i+1)%n
            faces.append((i,j,n+j,n+i))
        if side<0:
            faces=[face[::-1] for face in faces]
        roof_role="gable-endgrain"
        asset.add(label+" eave rebate",vertices,faces,roof_role)
    return asset


def live_openings():
    return {row["id"]:row for row in json.loads(SOURCE.read_bytes())["structures"]
            if row["family"] not in {"landing","stall"} and row["accessClass"]!="ambient"}


def continuous_leaf_edge(source, height, width):
    a=source[:,0,:2]
    b=source[:,1,:2]-a
    c=source[:,2,:2]-a
    area=b[:,0]*c[:,1]-b[:,1]*c[:,0]
    flat=abs(area)>1e-8
    a,b,c,area=a[flat],b[flat],c[flat],area[flat]
    run=np.arange(.20,width,.001)
    edge=[]
    for y in height*np.array([.20,.36,.62,.83]):
        dx,dy=(np.stack((run,np.full_like(run,y)),axis=-1)[:,None,:]-a).transpose(2,0,1)
        u=(dx*c[:,1]-dy*c[:,0])/area
        v=(b[:,0]*dy-b[:,1]*dx)/area
        covered=((u>=-1e-8)&(v>=-1e-8)&(u+v<=1+1e-8)).any(axis=1)
        first_gap=np.flatnonzero(~covered)[0]
        assert first_gap>0
        edge.append(run[first_gap-1])
    return min(edge)


def place_leaves(baseline, candidate, work):
    section_paths={name+"-latch-stile":"sections/"+name+"-latch-stile.glb" for name in live_openings()}
    finish(work,tuple(section_paths),section_paths)
    result={}
    for key in live_openings():
        part=key+"-latch-stile"
        folder=work/part
        geometry=surface.attributes(surface.prop_faces(json.loads((folder/"mesh.json").read_bytes())))
        source=surface.GLB(candidate/section_paths[part])
        rel=DOORS/f"{key}-leaf.glb"
        model,tile,added=with_parts(baseline/rel,{key:(geometry,images_from(source),1)},None,
                                   "ycDoorLatchStile",(.001))
        model.save(candidate/rel)
        result[key]={"added_triangles":added,"atlas_tile":tile}
    return result


def with_parts(path, parts, placement, marker, bounds_tolerance):
    for size in (224,192,160,128,112,96,80,64):
        model=surface.GLB(path)
        try:
            added=integrate(model,parts,size,placement,marker=marker,bounds_tolerance=bounds_tolerance)
            return model,size,added
        except AssertionError as exc:
            if size==64 or "atlas" not in str(exc).lower():
                raise


def prepare(work):
    write_closed_white(eave_asset(),work,SECTION[EAVES],PROJECTION)
    maps(work,(EAVES,),SECTION,{EAVES:(256,(76,68,60,52,48,42,36,30,24,18))},
         details=lambda *_:None,packer=pack_charts)
    for key,spec in live_openings().items():
        p=spec["profileH"]
        width,height=p["doorWidth"]-HINGE_INSET,p["doorHeight"]
        shape=source_triangles(work.parent/"before-assets"/DOORS/f"{key}-leaf.glb")
        left,right=continuous_leaf_edge(shape,height,width)-.007,width-.007
        stile=Asset(key+"-latch-stile",(width,height,.072))
        surface.MATERIALS["door-latch-wood"]=((112,86,66),.86,"wood")
        stile.box("Full-height latch stile",(0,0,0),(1,1,1),"door-latch-wood")
        piece=stile.parts[0]
        lo,hi=(left,.008,-.033),(right,height-.009,.014)
        piece["vertices"]=[tuple(hi[i] if v[i]>0 else lo[i] for i in range(3)) for v in piece["vertices"]]
        name=stile.name
        target=f"sections/{name}.glb"
        write_closed_white(stile,work,target,(.0028,.0013,.043,.006,.013))
        maps(work,(name,),{name:target},{name:(256,(100,92,84,76,68,60))},
             details=lambda *_:None,packer=pack_charts)


def place_eaves(baseline, candidate, work):
    folder=work/EAVES
    finish(work,(EAVES,),SECTION)
    section=surface.GLB(candidate/SECTION[EAVES])
    geometry=surface.attributes(surface.prop_faces(json.loads((folder/"mesh.json").read_bytes())))
    packed={ANNEX:(geometry,images_from(section),1)}
    contract=json.loads((SOURCE.parent.parent/"ASSET_CONTRACT.json").read_bytes())
    fixtures={row["id"]:row for row in contract["instances"]}
    report={}
    for path in (ROOF,*BATCHES):
        placement=None if path==ROOF else fixtures
        glb,size,triangles=with_parts(baseline/path,packed,placement,"ycAnnexEaves",.0021)
        target=candidate/path
        target.parent.mkdir(parents=True,exist_ok=True)
        glb.save(target)
        original=surface.GLB(baseline/path)
        updated=surface.GLB(target)
        p0,p1=[m.d["meshes"][0]["primitives"] for m in (original,updated)]
        for old,new in zip(p0,p1,strict=True):
            for field,accessor in old["attributes"].items():
                data=original.read(accessor)
                ref=indices(original,old,len(data))
                modified=updated.read(new["attributes"][field])
                np.testing.assert_array_equal(data[ref],modified[indices(updated,new,len(modified))[:len(ref)]])
        report[path.as_posix()]={"inserted_triangles":triangles,"draws":len(p1),"tile_px":size}
    return report


def repair_doors(candidate, work):
    notes={}
    for structure in json.loads(SOURCE.read_bytes())["structures"]:
        family=structure["family"]
        if family in {"landing","stall"} or structure["accessClass"]=="ambient":
            continue
        key=structure["id"]
        p=structure["profileH"]
        mesh=ScenicMesh()
        frame(mesh,p["doorWidth"],p["doorHeight"],family,True)
        path=candidate/DOORS/f"{key}-frame.glb"
        mesh.write(path,generator="YC V6 village doors",node_name=key+"-frame")
        model=FinishGLB(path)
        finish_door(model)
        model.save(path)
        notes[key]=mesh.bounds
        source=Asset(key+"-door-rebates",(p["doorWidth"],p["doorHeight"],.14))
        for part in mesh.bounds:
            lo,hi=np.asarray(part["min"]),np.asarray(part["max"])
            source.box(part["name"],(lo+hi)*.5,hi-lo,"wood")
        write_bbmodel(source,work/(key+"-door-rebates.bbmodel"))
    return notes


if __name__=="__main__":
    cli=argparse.ArgumentParser(description=__doc__)
    cli.add_argument("stage",choices=("prepare","finish"))
    cli.add_argument("--review",type=Path,required=True)
    args=cli.parse_args()
    root=args.review.resolve()
    work=root/"work"
    if args.stage=="prepare":
        prepare(work)
    else:
        candidate=root/"candidate-assets"
        edits={"eaves":place_eaves(root/"before-assets",candidate,work),"doors":repair_doors(candidate,work),"leaves":place_leaves(root/"before-assets",candidate,work)}
        (root/"assembly.json").write_text(json.dumps(edits,indent=2)+"\n",encoding="utf8")
