"""Build the three utility-house shells, matching their visible and physical boundaries."""
import argparse
from collections import Counter
import json
from pathlib import Path
import re

import numpy as np
from PIL import Image

from build_granary_shell import images_from, overhead_faces, parts_in, write_closed_white
from build_market_stall_frames import attach_bearings, join_rings, roof_limits, verify_retained
from build_north_residence_walls import FIXTURE, body, face_keys, paths, source_triangles, transform
from build_props import Asset, finish, maps, surface
from build_road_props import pack_charts
from build_south_residence_walls import cropped_atlas
from fit_market_stall_collisions import edit_contract, lua_ring
from restore_gable_panels import indices, prism
from build_roof_flues import local_roof

KEYS=("yard-tool","survey-tool","farm-tool")
MASTER=KEYS[0]
KIT="utility-house-frame"
STRUCTURES={row["id"]:row for row in json.loads(FIXTURE.read_bytes())["structures"] if row["id"] in KEYS}
ROOFS={name:Path(f"models/{name}_roof.glb") for name in KEYS}
BATCHES=tuple(Path("scene_new",name+".glb") for name in ("explore-outlying-buildings","tactical-scene"))
ASSEMBLY={KIT:f"utility-authoring/{KIT}.glb"}
SPECS={item["id"]:item for item in json.loads((FIXTURE.parent.parent/"ASSET_CONTRACT.json").read_bytes())["instances"]}
SKINS={
    "north-lime":("utility-lime-plaster",(181,166,143),.96,"stone"),
    "north-binder":("utility-binder",(115,89,65),.93,"wood"),
    "north-post":("utility-post",(120,90,64),.90,"wood"),
    "north-end":("utility-bearing",(108,82,59),.93,"wood"),
    "north-mortar":("utility-mortar",(112,107,96),.97,"stone"),
    "north-foot-a":("utility-stone-a",(143,137,120),.95,"stone"),
    "north-foot-b":("utility-stone-b",(129,128,114),.95,"stone"),
    "north-foot-c":("utility-stone-c",(151,141,121),.94,"stone"),
    "north-coping":("utility-coping",(136,127,107),.96,"stone"),
}
surface.MATERIALS.update({s[0]:s[1:] for s in SKINS.values()})
FLOOR=.055
TOP=1.72
GABLE_BASE=1.717


def trim_paths(name):
    return {f"trim-{side}":Path(f"quality_models/{name}-{side}-joinery.glb") for side in ("front","rear")}


def kit(baseline):
    model=body(MASTER,baseline,structure=STRUCTURES[MASTER],
               materials={k:v[0] for k,v in SKINS.items()},rear_posts=False)
    model.name=KIT
    # Recess the face between the frame timbers without changing the original
    # opening width or external collision envelope.
    for part in model.parts:
        if part["role"]=="utility-lime-plaster" and part["name"].startswith(("front::","rear::")):
            part["vertices"]=[(x,y,np.copysign(.898,z) if abs(z)>.920 else z)
                             for x,y,z in part["vertices"]]
    for sign in (-1,1):
        role="trim-front" if sign>0 else "trim-rear"
        xs=(-1.133,-.741,.741,1.133) if sign>0 else (-1.133,1.133)
        for x in xs:
            model.box(f"{role}::Dressed post shoe {x:+.3f}",(x,.123,sign*.879),
                      (.118,.136,.090),"utility-coping")
            model.box(f"{role}::Seated timber upright {x:+.3f}",(x,.932,sign*.882),
                      (.090,1.504,.082),"utility-post")
            model.box(f"{role}::Pinned shoulder {x:+.3f}",(x,1.638,sign*.879),
                      (.119,.104,.092),"utility-bearing")
        model.box(f"{role}::Continuous lintel",(0,1.636,sign*.880),
                  (2.34,.130,.088),"utility-binder")

    roof=local_roof(baseline/ROOFS[MASTER],np.zeros(3))
    ends=Asset("utility-roof-seats",model.size)
    ends.across=False
    for sign in (-1,1):
        prism(ends,roof,1.225,.925,sign,GABLE_BASE,"utility-lime-plaster")
    for part in ends.parts:
        part["name"]="roof::"+part["name"]
        part["role"]={"gable-frame":"utility-post","gable-endgrain":"utility-bearing"}.get(part["role"],part["role"])
        model.parts.append(part)
    tiles=[source_triangles(baseline/ROOFS[name]) for name in KEYS]
    for sign in (-1,1):
        lo,hi=sorted((sign*1.112,sign*1.173))
        lower=[(x,GABLE_BASE,z) for x,z in ((lo,-.822),(hi,-.822),(hi,.822),(lo,.822))]
        upper=[]
        for x,y,z in lower:
            samples=[roof_limits(t,x,z) for t in tiles]
            assert max(s[0] for s in samples)-min(s[0] for s in samples)<.00006
            assert min(s[1]-s[0] for s in samples)>.047
            upper.append((x,float(np.mean([s[0] for s in samples]))+.004,z))
        join_rings(model,f"roof::Side wall plate {sign:+d}",lower,upper,"utility-bearing")
    return model


def utility_collision(root):
    before=root/"before-assets"
    after=root/"candidate-assets"
    after.mkdir(exist_ok=True)
    source=(before/"MAP007.json").read_text(encoding="utf8")
    doc=json.loads(source)
    planar=(before/"village_data.lua").read_text(encoding="utf8")
    native=(before/"solids3d.lua").read_text(encoding="utf8")
    modifications={}
    report={}
    for spec in doc["structures"]:
        name=spec["id"]
        if name not in STRUCTURES:
            continue
        p=spec["profileH"]
        w,d,th,portal=p["width"]*.5,p["depth"]*.5,p["wallThickness"],p["doorWidth"]*.5
        iw,ir=w-th,d-th
        origin,rotation=transform(name,STRUCTURES)
        local=np.array([[-w,0,-d],[w,0,-d],[w,0,d],[portal,0,d],[portal,0,ir],
                        [iw,0,ir],[iw,0,-ir],[-iw,0,-ir],[-iw,0,ir],[-portal,0,ir],
                        [-portal,0,d],[-w,0,d],[-w,0,-d]])
        ring=(local@rotation+origin)[:,[0,2]].round(5).tolist()
        old=spec["collisionH"]["coordinates"]
        assert len(old)==4
        legacy=",".join("{"+lua_ring(item[0])+"}" for item in old)
        assert planar.count(legacy)==1,name
        planar=planar.replace(legacy,"{"+lua_ring(ring)+"}",1)
        modifications[name]=[(old[0][0],ring)]
        spans=[(-w,-d,w,-ir,FLOOR,TOP),(-w,-ir,-iw,ir,FLOOR,TOP),
               (iw,-ir,w,ir,FLOOR,TOP),(-w,ir,-portal,d,FLOOR,TOP),(portal,ir,w,d,FLOOR,TOP),
               (-portal,ir,portal,d,FLOOR+p["doorHeight"],TOP)]
        def native_box(box):
            a,z,b,v,low,high=box
            xyz=np.array([(a,low,z),(b,high,v)])@rotation+origin
            minimum,maximum=xyz.min(0),xyz.max(0)
            center=(minimum+maximum)*.5
            extent=maximum-minimum
            return '{"'+name+'",'+','.join(format(x,".8g") for x in (*center,*extent))+'}'
        rows=",\n".join(native_box(b) for b in spans)
        pattern=r'(?:\{"'+name+r'",[^\r\n]+\},\r?\n){3}\{"'+name+r'",[^\r\n]+\}'
        native,count=re.subn(pattern,lambda _:rows,native)
        assert count==1,(name,count)
        report[name]={"replaced_legacy_posts":len(old),"solid_wall_rectangles":5,"lintel_collision":True,
                      "opening_width_H":2*portal,"opening_y":[FLOOR,FLOOR+p["doorHeight"]]}
    (after/"village_data.lua").write_text(planar,encoding="utf8",newline="\n")
    (after/"solids3d.lua").write_text(native,encoding="utf8",newline="\n")
    (after/"MAP007.json").write_text(edit_contract(source,doc,modifications),encoding="utf8",newline="\n")
    (root/"collision-fit.json").write_text(json.dumps(report,indent=2)+"\n",encoding="utf8")


def aperture_camera(root):
    data=(root/"before-assets/game.lua").read_bytes()
    eol=b"\r\n" if b"\r\n" in data else b"\n"
    def edit(old,new):
        nonlocal data
        old=old.encode().replace(b"\n",eol)
        new=new.encode().replace(b"\n",eol)
        assert data.count(old)==1
        data=data.replace(old,new)
    edit("house=true,hall=true,smith=true,grain=true}","house=true,hall=true,smith=true,grain=true,tool=true}")
    edit('''                        if role=="front" and door and math.abs(cross)<=b.doorWidth*.5 and y<door.base+door.height then
                            if math.abs(cross)>b.doorWidth*.5-.095 or y>door.base+door.height-.075 then marks.frame=true end''',
'''                        local openingTop=door and door.base+door.height or b.plinth+b.doorHeight
                        if role=="front" and (door or b.family=="tool") and math.abs(cross)<=b.doorWidth*.5 and y<openingTop then
                            if door and (math.abs(cross)>b.doorWidth*.5-.095 or y>openingTop-.075) then marks.frame=true end''')
    (root/"candidate-assets/game.lua").write_bytes(data)


def attributes(source,role):
    return surface.attributes(surface.prop_faces(parts_in(source,role)))


def near_shapes(root,source,pictures,dest):
    baseline=root/"before-assets"
    for role,relative in (paths(MASTER)|trim_paths(MASTER)).items():
        model=attributes(source,role)
        output=dest/relative
        output.parent.mkdir(parents=True,exist_ok=True)
        surface.export(output,[(model,cropped_atlas(model,pictures))])
        for name in KEYS[1:]:
            path=(paths(name)|trim_paths(name))[role]
            target=dest/path
            target.parent.mkdir(parents=True,exist_ok=True)
            target.write_bytes(output.read_bytes())
    roof=attributes(source,"roof")
    rows={}
    for name,path in ROOFS.items():
        glb,tile,amount=attach_bearings(baseline/path,{name:(roof,pictures,1)},None,"ycUtilityHouseGables")
        glb.save(dest/path)
        verify_retained(baseline/path,dest/path)
        rows[name]={"roof_additions":amount,"tile_px":tile}
    return rows


def update_batch(root,path,data,pictures):
    baseline=root/"before-assets"
    dest=root/"candidate-assets"
    m=surface.GLB(baseline/path)
    kept={}
    removed={}
    selection={0:trim_paths,1:paths}
    for i,choices in selection.items():
        p=m.d["meshes"][0]["primitives"][i]
        position=m.read(p["attributes"]["POSITION"])
        order=indices(m,p,len(position)).reshape(-1,3)
        wanted=Counter()
        for name in KEYS:
            origin,rotation=transform(name,STRUCTURES)
            for relative in choices(name).values():
                wanted.update(face_keys(source_triangles(baseline/relative)@rotation+origin,.176))
        flags=face_keys(position[order],.176)
        mask=np.array([face in wanted for face in flags])
        assert Counter(face for face,cut in zip(flags,mask,strict=True) if cut)==wanted,(path,i)
        kept[i]=order[~mask].ravel()
        removed[i]=int(mask.sum())
        p["indices"]=m.acc(kept[i],"SCALAR",5125 if len(position)>65535 else 5123)
    draft=dest/"utility-stage.glb"
    m.save(draft)
    B={name:(data,pictures,1) for name in KEYS}
    glb,tile,count=attach_bearings(draft,B,SPECS,"ycUtilityHouseAssembly")
    out=dest/path
    out.parent.mkdir(parents=True,exist_ok=True)
    glb.save(out)
    draft.unlink()
    prior=surface.GLB(baseline/path)
    for i,(a,b) in enumerate(zip(prior.d["meshes"][0]["primitives"],glb.d["meshes"][0]["primitives"],strict=True)):
        for name,acc in a["attributes"].items():
            data=prior.read(acc)
            reference=kept[i] if i in kept else indices(prior,a,len(data))
            updated=glb.read(b["attributes"][name])
            np.testing.assert_array_equal(data[reference],updated[indices(glb,b,len(updated))[:len(reference)]])
    return {"removed_walls_and_trim":sum(removed.values()),"inserted":count,"tile_px":tile,
            "draws":len(glb.d["meshes"][0]["primitives"])}


def prepare(root):
    work=root/"work"
    write_closed_white(kit(root/"before-assets"),work,ASSEMBLY[KIT],(.0042,.0016,.043,.008,.022))
    maps(work,(KIT,),ASSEMBLY,{KIT:(768,(118,109,99,90,80,71,62,52))},details=lambda *_:None,packer=pack_charts)
    folder=work/KIT
    source=json.loads((folder/"mesh.json").read_bytes())
    orm=Image.open(folder/"orm.png").convert("RGB")
    normal=Image.new("RGB",orm.size,(128,128,255))
    for mode,color in (("white",Image.new("RGB",orm.size,(191,179,160))),
                       ("checker",Image.open(folder/"checker.png").convert("RGB"))):
        near_shapes(root,source,[color,orm,normal],root/f"{mode}-assets")
    utility_collision(root)
    aperture_camera(root)


def assemble(root):
    work=root/"work"
    output=root/"candidate-assets"
    finish(work,(KIT,),ASSEMBLY,(640,320,480))
    pictures=images_from(surface.GLB(output/ASSEMBLY[KIT]))
    source=json.loads((work/KIT/"mesh.json").read_bytes())
    details=near_shapes(root,source,pictures,output)
    shell=overhead_faces({"parts":[p for p in source["parts"] if p["name"].split("::")[0] in paths(MASTER)]})
    roof=attributes(source,"roof")
    front=attributes(source,"trim-front")
    rear=attributes(source,"trim-rear")
    far={key:np.concatenate((value,roof[key],front[key],rear[key])) for key,value in shell.items()}
    stats={path.as_posix():update_batch(root,path,far,pictures) for path in BATCHES}
    (root/"assembly.json").write_text(json.dumps({"near":details,"batches":stats},indent=2)+"\n",encoding="utf8")


if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("stage",choices=("prepare","finish"))
    parser.add_argument("--review",type=Path,required=True)
    options=parser.parse_args()
    {"prepare":prepare,"finish":assemble}[options.stage](options.review.resolve())
