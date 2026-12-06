"""Make the fitted shop plaques, rain shades and interior display tables."""
import argparse
from collections import Counter
import json
import math
from pathlib import Path

import numpy as np
from PIL import Image

from build_granary_shell import images_from, write_closed_white
from build_market_stall_frames import BATCHES, attach_bearings, join_rings, ring
from build_north_residence_walls import FIXTURE, face_keys, source_triangles, transform
from build_props import Asset, finish, maps, surface
from build_road_props import pack_charts
from restore_gable_panels import indices

NAMES = tuple(f"market-row-0{i}" for i in range(1,4))
KEYS = {name: f"{name}-shopfront" for name in NAMES}
NEAR = {name: f"quality_models/{name}-wares.glb" for name in NAMES}
PATHS = {KEYS[name]: NEAR[name] for name in NAMES}
STRUCTURES = {item["id"]: item for item in json.loads(FIXTURE.read_bytes())["structures"]
              if item["id"] in NAMES}
TABLE = (1.085, 2.06)
FLOOR, TABLETOP = .14, .665
surface.MATERIALS.update({
    "shop-plaque": ((102,69,45),.89,"wood"),
    "shop-oak": ((137,98,62),.88,"wood"),
    "shop-endgrain": ((114,79,53),.91,"wood"),
    "shop-inlay": ((180,158,112),.86,"stone"),
    "shop-rust": ((137,68,47),.96,"cloth"),
    "shop-moss": ((92,103,64),.91,"cloth"),
    "shop-seam": ((157,139,100),.92,"cloth"),
    "shopware-sand": ((170,129,86),.79,"stone"),
    "shopware-clay": ((135,79,49),.84,"stone"),
    "shopware-indigo": ((91,117,113),.77,"stone"),
})


def timber(asset, name, a, b, width, depth, role):
    """A solid rectangular spar that follows the slope in its section."""
    x,y,z=a
    _,top,end=b
    dz,dy=end-z,top-y
    length=math.hypot(dz,dy)
    ny,nz=dz/length*depth/2,-dy/length*depth/2
    bottom=[(x-width/2,y-ny,z-nz),(x+width/2,y-ny,z-nz),
            (x+width/2,y+ny,z+nz),(x-width/2,y+ny,z+nz)]
    bottom.reverse()
    join_rings(asset,name,bottom,[(u,v+dy,w+dz) for u,v,w in bottom],role)


def shaped_box(a,name,x,z,bottom,top,width,depth,role,bevel=.006):
    rings=[ring(x,z,y,width,depth,bevel) for y in (bottom,top)]
    join_rings(a,name,*rings,role)


def plaque(a):
    for sign in (-1,1):
        x=sign*.345
        a.box(f"Plaque embedded ledger {sign}",(x,2.108,2.694),(.078,.260,.070),"shop-endgrain")
        a.box(f"Plaque squared outer keeper {sign}",(x,2.108,2.749),(.061,.242,.056),"shop-oak")
        for y in (2.031,2.186):
            a.box(f"Ledger peg {sign} {y}",(x,y,2.777),(.019,.019,.029),"shop-plaque")
    for i,(x,w) in enumerate(((-.163,.321),(.163,.321))):
        a.box(f"Plaque fitted face {i+1}",(x,2.108,2.738),(w,.215,.052),"shop-plaque")
    # Bare inlaid pottery silhouette. Its stepped cut follows the game's voxel scale.
    silhouette=((0,2.039,.073),(0,2.051,.075),(0,2.061,.109),(0,2.079,.133),
                (0,2.097,.142),(0,2.115,.133),(0,2.133,.105),
                (0,2.151,.073),(0,2.169,.047),(.006,2.181,.060),(.006,2.193,.060))
    vertices=[v for x,y,w in silhouette for v in ring(x,2.7658,y,w,.006,.001)]
    width=8
    faces=[tuple(range(width)),tuple(reversed(range(len(vertices)-width,len(vertices))))]
    for i in range(0,len(vertices)-width,width):
        for j in range(width):
            k=(j+1)%width
            faces.append((i+j,i+width+j,i+width+k,i+k))
    a.add("Carved vessel inlay",vertices,faces,"shop-inlay")


def rain_shade(a,role):
    center=1.085
    for x,face in ((.702,2.765),(1.426,2.671)):
        low=face-.011
        a.box(f"Rain shade wall shoe {x}",(x,1.793,(2.815+low)/2),
              (.083,.279,2.815-low),"shop-oak")
        timber(a,f"Rain shade timber brace {x}",(x,1.669,2.792),(x,1.829,3.079),.058,.052,"shop-oak")
        timber(a,f"Rain shade roof spar {x}",(x,1.959,2.789),(x,1.832,3.135),.053,.049,"shop-endgrain")
        for y in (1.708,1.886):
            a.box(f"Rain shade tenon pin {x} {y}",(x,y,2.818),(.017,.017,.031),"shop-plaque")
    a.box("Rain shade front timber roll",(center,1.835,3.095),(.914,.057,.055),"shop-endgrain")
    a.box("Rain shade upper timber rail",(center,1.966,2.793),(.914,.038,.044),"shop-endgrain")
    profile=((2.778,1.991),(2.927,1.945),(3.055,1.891),(3.120,1.866),(3.145,1.852))
    a.strip("Rain shade shaped waxed linen",.627,1.543,profile,.019,role)
    for x in (.642,1.085,1.529):
        a.strip(f"Rain shade folded bound seam {x}",x-.006,x+.006,
                [(z,y+.003) for z,y in profile],.005,"shop-seam")


def vessel(a,name,x,z,r,height,role):
    sections=((.62,0),(.68,.06),(.91,.17),(1,.42),(.92,.66),
              (.64,.79),(.44,.88),(.46,.94),(.42,1),(.30,1),(.26,.88))
    sides=10
    verts=[(x+r*k*math.cos(j*math.tau/sides),TABLETOP+y*height,z+r*k*math.sin(j*math.tau/sides))
           for k,y in sections for j in range(sides)]
    faces=[tuple(range(sides)),tuple(reversed(range(len(verts)-sides,len(verts))))]
    for row in range(len(sections)-1):
        start=row*sides
        for j in range(sides):
            k=(j+1)%sides
            faces.append((start+j,start+j+sides,start+k+sides,start+k))
    a.add(name,verts,faces,role)


def table(a):
    x,z=TABLE
    for sx in (-1,1):
        for sz in (-1,1):
            u,v=x+sx*.318,z+sz*.138
            shaped_box(a,f"Table bevelled foot {sx}/{sz}",u,v,FLOOR,.625,.061,.060,"shop-oak")
            a.box(f"Table pegged apron fastening {sx}/{sz}",(u,.561,v+sz*.033),(.018,.020,.014),"shop-endgrain")
        a.box(f"Table short bearer {sx}",(x+sx*.31,.570,z),(.051,.067,.278),"shop-endgrain")
    for sz in (-1,1):
        a.box(f"Table long apron {sz}",(x,.571,z+sz*.139),(.65,.07,.045),"shop-oak")
    for i in range(4):
        a.box(f"Table fitted top plank {i+1}",(x,.637,z+(i-1.5)*.095),(.770,.056,.094),"shop-oak")
    for label,u,v,r,h,role in (("Large tall biscuit jar",-.222,.022,.094,.208,"shopware-sand"),
                                ("Burnished red jar",.002,-.023,.088,.171,"shopware-clay"),
                                ("Glazed celadon jar",.228,.018,.071,.145,"shopware-indigo")):
        vessel(a,label,x+u,z+v,r,h,role)


def build(name):
    a=Asset(KEYS[name],(3.45,2.42,5.82))
    plaque(a)
    if name!=NAMES[-1]:
        rain_shade(a,"shop-rust" if name==NAMES[0] else "shop-moss")
    table(a)
    return a


def mode_models(work,mode):
    for name in NAMES:
        key=KEYS[name]
        folder=work/key
        mesh=json.loads((folder/"mesh.json").read_bytes())
        color=(Image.new("RGB",(512,512),(190,181,162)) if mode=="white" else
               Image.open(folder/"checker.png").convert("RGB"))
        orm=Image.open(folder/"orm.png").convert("RGB")
        normal=Image.new("RGB",(512,512),(128,128,255))
        target=work.parent/f"{mode}-assets"/NEAR[name]
        target.parent.mkdir(parents=True,exist_ok=True)
        surface.export(target,[(surface.attributes(surface.prop_faces(mesh)),tuple(map(np.asarray,(color,orm,normal))))])


def remove_legacy(model,baseline):
    pieces=[]
    for name in NAMES:
        offset,turn=transform(name,STRUCTURES)
        pieces.append(source_triangles(baseline/NEAR[name])@turn+offset)
    legacy=np.concatenate(pieces)
    p=model.d["meshes"][0]["primitives"][0]
    xyz=model.read(p["attributes"]["POSITION"])
    tri=indices(model,p,len(xyz)).reshape(-1,3)
    world=xyz[tri]
    wanted=face_keys(legacy)
    expected=Counter(wanted)
    flags=face_keys(world)
    drop=np.array([flag in expected for flag in flags])
    found=Counter(flag for flag,removed in zip(flags,drop,strict=True) if removed)
    assert not found-expected,"A shop face overlaps unowned batch geometry"
    missing=expected-found
    if missing:
        # A handful of cabinet vertices round across the hash boundary in float32.
        centers=world.mean(axis=1,dtype=np.float64)
        for key,face in zip(wanted,legacy,strict=True):
            if not missing[key]:
                continue
            near=np.flatnonzero((np.abs(centers-face.mean(0))<.00002).all(1)&~drop)
            delta=np.abs(world[near,:,None,:]-face[None,None,:,:]).max(3)
            same=near[((delta<.00002).any(1).all(1))&((delta<.00002).any(2).all(1))]
            assert len(same)==1,"Could not uniquely match legacy cabinet triangle"
            drop[same[0]]=True
            missing[key]-=1
    assert int(drop.sum())==len(legacy)
    kept=tri[~drop].ravel()
    p["indices"]=model.acc(kept,"SCALAR",5125 if len(xyz)>65535 else 5123)
    return int(drop.sum()),kept

def bake_fixtures(work,baseline):
    paths=work.parent
    output=paths/"candidate-assets"
    finish(work,tuple(KEYS.values()),PATHS,(512,256,384))
    props={}
    poses={}
    for name in NAMES:
        local=surface.GLB(output/NEAR[name])
        source=json.loads((work/KEYS[name]/"mesh.json").read_bytes())
        parts=[part for part in source["parts"] if not part["name"].startswith(("Table ","Large ","Burnished ","Glazed "))]
        attrib=surface.attributes(surface.prop_faces({"parts":parts}))
        props[name]=(attrib,images_from(local),1)
        spec=STRUCTURES[name]
        poses[name+"_roof"]={"position":[spec["centerH"][0],0,spec["centerH"][1]],"yaw":180}
    report={}
    for source in BATCHES:
        batch=surface.GLB(baseline/source)
        removed,kept=remove_legacy(batch,baseline)
        draft=paths/"unclipped-market.glb"
        batch.save(draft)
        output_file=output/source
        output_file.parent.mkdir(parents=True,exist_ok=True)
        glb,tile,inserted=attach_bearings(draft,props,poses,"ycFittedStorefronts")
        glb.save(output_file)
        draft.unlink()
        original=surface.GLB(baseline/source)
        for i,(a,b) in enumerate(zip(original.d["meshes"][0]["primitives"],glb.d["meshes"][0]["primitives"],strict=True)):
            for key,index in a["attributes"].items():
                data=original.read(index)
                old=kept if i==0 else indices(original,a,len(data))
                fresh=glb.read(b["attributes"][key])
                changed=indices(glb,b,len(fresh))[:len(old)]
                np.testing.assert_array_equal(data[old],fresh[changed])
        report[source.as_posix()]={"removed_triangles":removed,"new_exterior_triangles":inserted,
                                   "draws":len(glb.d["meshes"][0]["primitives"]),"texture_tile_px":tile}
    (paths/"assembly.json").write_text(json.dumps(report,indent=2)+"\n",encoding="utf8")


if __name__=="__main__":
    cli=argparse.ArgumentParser(description=__doc__)
    cli.add_argument("stage",choices=("prepare","finish"))
    cli.add_argument("--review",type=Path,required=True)
    args=cli.parse_args()
    root=args.review.resolve()
    work=root/"work"
    if args.stage=="prepare":
        for name in NAMES:
            write_closed_white(build(name),work,NEAR[name],(.0046,.0011,.040,.009,.023))
        maps(work,tuple(KEYS.values()),PATHS,
             {key:(512,(235,220,192,176,152,132,112,94)) for key in KEYS.values()},
             details=lambda *_:None,packer=pack_charts)
        for mode in ("white","checker"):
            mode_models(work,mode)
    else:
        bake_fixtures(work,root/"before-assets")
