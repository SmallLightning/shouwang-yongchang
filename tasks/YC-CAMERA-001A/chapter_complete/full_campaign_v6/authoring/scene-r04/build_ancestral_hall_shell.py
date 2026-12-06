"""Rebuild the ancestral hall's four walls and seat its roof on the existing wall plates."""
import argparse
import json
from pathlib import Path
import re

import numpy as np
from PIL import Image

from build_granary_shell import append_in_batch, images_from, overhead_faces, parts_in
from build_market_stall_frames import attach_bearings, roof_limits, verify_retained
from build_north_residence_walls import FIXTURE, body, paths, source_triangles
from build_props import finish, maps, surface
from build_granary_shell import write_closed_white
from build_road_props import pack_charts
from build_south_residence_walls import cropped_atlas
from fit_market_stall_collisions import edit_contract, edit_planar, ring_limits

KEY="ancestral-main"
KIT="ancestral-hall-shell"
SPEC=next(s for s in json.loads(FIXTURE.read_bytes())["structures"] if s["id"]==KEY)
ORIGIN=np.array((SPEC["centerH"][0],0,SPEC["centerH"][1]))
WALLS=paths(KEY)
ROOF=Path(f"models/{KEY}_roof.glb")
TRIM=Path(f"quality_models/{KEY}-front-joinery.glb")
BATCHES=tuple(Path("scene_new",n+".glb") for n in ("explore-outlying-buildings","tactical-scene"))
ASSEMBLY={KIT:f"hall-authoring/{KIT}.glb"}
STOCK={
    "north-lime":("hall-old-lime",(186,174,150),.95,"stone"),
    "north-binder":("hall-head-wood",(125,95,70),.93,"wood"),
    "north-post":("hall-upright",(131,98,72),.91,"wood"),
    "north-end":("hall-end-wood",(116,87,65),.93,"wood"),
    "north-mortar":("hall-bedding",(119,112,96),.97,"stone"),
    "north-foot-a":("hall-foot-stone-a",(146,138,124),.95,"stone"),
    "north-foot-b":("hall-foot-stone-b",(131,127,114),.96,"stone"),
    "north-foot-c":("hall-foot-stone-c",(149,138,117),.94,"stone"),
    "north-coping":("hall-sill",(137,128,109),.95,"stone"),
}
surface.MATERIALS.update({v[0]:v[1:] for v in STOCK.values()})
EAVE_Y=2.91148877
RAIL_START,RAIL_END=2.822,2.863
CAP_LOW=2.847
CAP_HIGH=EAVE_Y+.004
CAP_HALF=4.044


def shell(baseline):
    model=body(KEY,baseline,structure=SPEC,materials={k:v[0] for k,v in STOCK.items()},rear_posts=True)
    model.name=KIT
    roof=source_triangles(baseline/ROOF)
    for sign in (-1,1):
        for x in np.linspace(-CAP_HALF,CAP_HALF,25):
            for v in (RAIL_START,(RAIL_START+RAIL_END)/2,RAIL_END):
                bottom,top=roof_limits(roof,x,sign*v)
                assert min(abs(bottom-EAVE_Y),abs(bottom-2.85))<.00002 and top-CAP_HIGH>.10
        model.box(f"eave::{'Front' if sign>0 else 'Rear'} continuous fitted ledger",
                  (0,(CAP_LOW+CAP_HIGH)/2,sign*(RAIL_START+RAIL_END)*.5),
                  (2*CAP_HALF,CAP_HIGH-CAP_LOW,RAIL_END-RAIL_START),"hall-head-wood")
    return model


def plaster(record,base):
    for part in record["parts"]:
        if part["role"]!="hall-old-lime":
            continue
        for face,uv in zip(part["faces"],part["uvs"],strict=True):
            verts=np.asarray(part["vertices"])[list(face)]
            ranges=np.ptp(verts,axis=0)
            if ranges[1]<.22 or max(ranges[0],ranges[2])<.30:
                continue
            axis=0 if ranges[0]>ranges[2] else 2
            coords=np.asarray(uv)*record["atlasSize"]
            coeff=np.linalg.lstsq(np.column_stack((coords,np.ones(len(coords)))),verts[:,[axis,1]],rcond=None)[0]
            low=np.maximum(0,np.floor(coords.min(0)).astype(int)-2)
            high=np.minimum(record["atlasSize"],np.ceil(coords.max(0)).astype(int)+3)
            py,px=np.mgrid[low[1]:high[1],low[0]:high[0]]
            u=px*coeff[0,0]+py*coeff[1,0]+coeff[2,0]
            y=px*coeff[0,1]+py*coeff[1,1]+coeff[2,1]
            grain=np.sin(6*u+2*y)*np.sin(y*7-5*u)+.3*np.cos(44*y+57*u)
            damp=np.exp(-np.maximum(y-.57,0)*8.0)
            eave=np.exp(-np.maximum(2.68-y,0)*12.0)
            tones=grain[...,None]*3.2-damp[...,None]*(15,13,9)-eave[...,None]*(10,8,6)
            base[low[1]:high[1],low[0]:high[0]]=np.rint(np.clip(np.array((186,174,150))+tones,0,255)).astype(np.uint8)


def fitted_posts(root):
    baseline=root/"before-assets"
    target=root/"candidate-assets"
    target.mkdir(exist_ok=True)
    triangles=source_triangles(baseline/TRIM)
    box={}
    for point in (-3.403,-1.826,1.826,3.403):
        faces=triangles[(abs(triangles[:,:,0]-point)<.10).all(1)&
                        (triangles[:,:,1].min(1)<.90)&(triangles[:,:,1].max(1)>1.1)]
        assert len(faces)==8,(point,len(faces))
        low,high=faces.min((0,1)),faces.max((0,1))
        box[point]=(low.astype(float)+ORIGIN,high.astype(float)+ORIGIN)
    text=(baseline/"MAP007.json").read_text(encoding="utf8")
    document=json.loads(text)
    stop=next(s for s in document["structures"] if s["id"]==KEY)
    polygons=stop["collisionH"]["coordinates"]
    wall,*posts=polygons
    assert len(posts)==4,len(polygons)
    rings=[]
    native={}
    report=[]
    for [before] in posts:
        lo,hi=ring_limits(before)
        center=(lo+hi)/2
        expected=min(box,key=lambda x:abs(x-(center[0]-ORIGIN[0])))
        minimum,maximum=box.pop(expected)
        actual_lo,actual_hi=minimum[[0,2]],maximum[[0,2]]
        after=np.where(np.asarray(before)<center,actual_lo,actual_hi).round(5).tolist()
        rings.append((before,after))
        native[tuple(center.round(5))]=(actual_lo,actual_hi,float(maximum[1]))
        offset=(actual_hi+actual_lo)/2-center
        report.append({"prior_center_xz":center.tolist(),"new_center_xz":((actual_hi+actual_lo)/2).tolist(),
                       "offset_xz_H":offset.tolist(),"dimensions_H":(actual_hi-actual_lo).tolist()})
    assert not box
    (target/"village_data.lua").write_text(edit_planar((baseline/"village_data.lua").read_text(encoding="utf8"),
                                                       {KEY:rings}),encoding="utf8",newline="\n")
    def fit(match):
        x,y,z,width,height,depth=map(float,match.group(1).split(","))
        values=native.pop((round(x,5),round(z,5)),None)
        if values is None:
            return match.group()
        assert abs(width-.094)<1e-6 and abs(depth-.06)<1e-6
        low,high,top=values
        cx,cz=(low+high)/2
        span,run=high-low
        base=SPEC["profileH"]["plinth"]
        return '{"'+KEY+'",'+','.join(format(n,".8g") for n in (cx,(base+top)/2,cz,span,top-base,run))+'}'
    source=(baseline/"solids3d.lua").read_text(encoding="utf8")
    result=re.sub(r'\{"'+KEY+r'",([^}\r\n]+)\}',fit,source)
    assert not native
    (target/"solids3d.lua").write_text(result,encoding="utf8",newline="\n")
    # The complete shape includes the unchanged wall ring before the four posts.
    (target/"MAP007.json").write_text(edit_contract(text,document,{KEY:[(wall[0],wall[0]),*rings]}),
                                       encoding="utf8",newline="\n")
    (root/"collision-fit.json").write_text(json.dumps(report,indent=2)+"\n",encoding="utf8")


def geometry(source,group):
    return surface.attributes(surface.prop_faces(parts_in(source,group)))


def near_shapes(baseline,source,pictures,target):
    for wall,rel in WALLS.items():
        attrs=geometry(source,wall)
        dest=target/rel
        dest.parent.mkdir(parents=True,exist_ok=True)
        surface.export(dest,[(attrs,cropped_atlas(attrs,pictures))])
    roof,tile,count=attach_bearings(baseline/ROOF,{KEY:(geometry(source,"eave"),pictures,1)},None,"ycHallEaveLedgers")
    roof.save(target/ROOF)
    verify_retained(baseline/ROOF,target/ROOF)
    return {"ledger_triangles":count,"near_roof_tile_px":tile}


def prepare(root):
    work=root/"work"
    baseline=root/"before-assets"
    write_closed_white(shell(baseline),work,ASSEMBLY[KIT],(.0044,.0018,.045,.010,.024))
    maps(work,(KIT,),ASSEMBLY,{KIT:(1280,(100,93,86,78,70,62,55,46,40))},details=plaster,packer=pack_charts)
    folder=work/KIT
    mesh=json.loads((folder/"mesh.json").read_bytes())
    normal=Image.new("RGB",(1280,1280),(128,128,255))
    orm=Image.open(folder/"orm.png").convert("RGB")
    for mode,color in (("white",Image.new("RGB",(1280,1280),(191,181,162))),
                       ("checker",Image.open(folder/"checker.png").convert("RGB"))):
        near_shapes(baseline,mesh,[color,orm,normal],root/(mode+"-assets"))
    fitted_posts(root)


def assemble(root):
    work=root/"work"
    baseline=root/"before-assets"
    output=root/"candidate-assets"
    finish(work,(KIT,),ASSEMBLY,(768,384,512))
    pictures=images_from(surface.GLB(output/ASSEMBLY[KIT]))
    source=json.loads((work/KIT/"mesh.json").read_bytes())
    near=near_shapes(baseline,source,pictures,output)
    walls={"parts":[p for p in source["parts"] if not p["name"].startswith("eave::")]}
    outer=overhead_faces(walls)
    seats=geometry(source,"eave")
    far={field:np.concatenate((vertices,seats[field])) for field,vertices in outer.items()}
    stats={path.as_posix():append_in_batch(path,baseline,output,far,pictures,paths=WALLS,origin=ORIGIN,
              rotation=np.eye(3),marker="ycAncestralHallShell",asset_name=KIT) for path in BATCHES}
    (root/"assembly.json").write_text(json.dumps({"near":near,"batches":stats},indent=2)+"\n",encoding="utf8")


if __name__=="__main__":
    cli=argparse.ArgumentParser(description=__doc__)
    cli.add_argument("stage",choices=("prepare","finish"))
    cli.add_argument("--review",type=Path,required=True)
    args=cli.parse_args()
    {"prepare":prepare,"finish":assemble}[args.stage](args.review.resolve())
