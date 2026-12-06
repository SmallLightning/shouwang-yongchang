"""Rebuild the ancestral hall benches and dock storage in their surveyed slots."""
import argparse
from collections import Counter
import json
from pathlib import Path

import numpy as np
from PIL import Image

from build_props import Asset, GAME, finish, maps, surface, write_bbmodel
from build_road_props import pack_charts
from install_farm_terraces import compact
from restore_gable_panels import RoofAtlas, indices


BENCH = "hall-bench"
CRATES = "dock-crates"
SLOTS = {
    "ancestral-main-east-seats": (BENCH, (118.08033,.27,29.52687)),
    "ancestral-main-west-seats": (BENCH, (112.78033,.27,29.52687)),
    "dock-landing-dock-crates": (CRATES, (53.41893,.08,61.4703)),
}
PATHS = {BENCH:"models/ancestral-main-east-seats.glb",CRATES:"models/dock-landing-dock-crates.glb"}
ATLAS = {BENCH:(512,(120,105,90,75,65,56,48,40)),
         CRATES:(512,(190,170,150,130,115,100,90,86,82,80,76))}
BAKE = {BENCH:(.0050,.0023,.034,.013,.022),CRATES:(.0031,.0009,.026,.009,.017)}
PALETTE = {
    "bench-seat":((129,91,60),.79,"wood"),
    "bench-seat-dark":((121,85,56),.81,"wood"),
    "bench-frame":((103,69,44),.87,"wood"),
    "bench-peg":((147,106,68),.86,"wood"),
    "case-oak":((150,109,71),.93,"wood"),
    "case-oak-worn":((140,98,61),.93,"wood"),
    "case-oak-dark":((124,84,51),.94,"wood"),
    "case-peg":((83,65,47),.90,"wood"),
}
surface.MATERIALS.update(PALETTE)


def bench():
    a = Asset(BENCH,(.60,.38,2.91))
    for i,(left,right,role) in enumerate(((-.30,-.102,"bench-seat"),(-.100,.117,"bench-seat-dark"),
                                          (.119,.30,"bench-seat"))):
        a.box(f"Seat plank {i+1}",((left+right)/2,.353,0),(right-left,.054,2.91),role)
    for x in (-.203,.203):
        a.box(f"Continuous apron {x:+.3f}",(x,.303,0),(.046,.064,2.75),"bench-frame")
    for z in (-1.291,0,1.291):
        for x in (-.215,.215):
            a.box(f"Grounded leg {x:+.3f} at {z:+.3f}",(x,.164,z),(.093,.328,.101),"bench-frame")
            side = x/.215
            a.box(f"Through tenon {x:+.3f} at {z:+.3f}",(x+side*.048,.292,z),
                  (.012,.027,.028),"bench-peg")
        a.box(f"Cross stretcher at {z:+.3f}",(0,.135,z),(.354,.038,.060),"bench-frame")
        a.box(f"Seat bearer at {z:+.3f}",(0,.304,z),(.424,.047,.075),"bench-frame")
    return a


def cargo_case(a,label,x,y,z,width,height,depth,skids):
    w,h,d = width,height,depth
    foot = .041 if skids else 0.
    lid = .028
    frame_y = y+(foot+h-lid)/2
    frame_h = h-foot-lid
    for dx in (-w*.32,w*.32) if skids else ():
        a.box(f"{label} skid {dx:+.3f}",(x+dx,y+foot/2,z),(.047,foot,d-.063),"case-oak-dark")
    a.box(f"{label} planked core",(x,frame_y,z),(w-.043,frame_h,d-.041),"case-oak-dark")
    for sign in (-1,1):
        for i in range(3):
            b = y+foot+i*frame_h/3
            course = frame_h/3
            role = ("case-oak-worn","case-oak","case-oak-worn")[i]
            a.box(f"{label} long wall {sign} course {i+1}",
                  (x,b+course/2,z+sign*(d/2-.017)),(w-.024,course-.003,.028),role)
            a.box(f"{label} end wall {sign} course {i+1}",
                  (x+sign*(w/2-.016),b+course/2,z),(.026,course-.003,d-.064),role)
        for dx in (-w*.30,w*.30):
            z0 = z+sign*(d/2-.013)
            a.box(f"{label} outer cleat {sign} {dx:+.3f}",(x+dx,frame_y,z0),(.031,frame_h-.009,.018),"case-oak-dark")
            for t in (.20,.78):
                a.box(f"{label} cleat peg {sign} {dx:+.3f} {t}",(x+dx,y+foot+t*frame_h,z0+sign*.010),
                      (.013,.013,.004),"case-peg")
    count = 3
    for i in range(count):
        dx = (i-(count-1)/2)*w/count
        a.box(f"{label} lid plank {i+1}",(x+dx,y+h-lid/2,z),(w/count-(.002 if i==1 else .001),lid,d-.045),
              ("case-oak","case-oak-worn","case-oak")[i])
    for sign in (-1,1):
        a.box(f"{label} lid end grip {sign}",(x,y+h-lid*.53,z+sign*(d/2-.010)),
              (w,lid*.94,.020),"case-oak")


def crates():
    a = Asset(CRATES,(.69,.51,.64))
    cargo_case(a,"Lower west chest",-.1935,0,-.018,.303,.340,.567,True)
    cargo_case(a,"Lower east chest",.162,0,0,.366,.370,.640,True)
    cargo_case(a,"Nested shallow chest",.165,.370,.022,.294,.140,.482,False)
    return a


def white(work):
    for item in (bench(),crates()):
        folder = work/item.name
        folder.mkdir(parents=True,exist_ok=True)
        write_bbmodel(item,folder/"white.bbmodel")
        shape = surface.Geometry()
        for part in item.parts:
            edges = Counter(tuple(sorted((face[i-1],v))) for face in part["faces"] for i,v in enumerate(face))
            assert all(n==2 for n in edges.values()),part["name"]
            for face in part["faces"]:
                shape.face([part["vertices"][i] for i in face],"bdb6a9")
        relative = Path(PATHS[item.name])
        target = work.parent/"white-assets"/relative
        target.parent.mkdir(parents=True,exist_ok=True)
        shape.export(target)
        data = {"id":item.name,"size":item.size,"parts":item.parts,"bakeProfile":BAKE[item.name]}
        (folder/"white-mesh.json").write_text(json.dumps(data),encoding="utf-8")


def prepare_uv(work):
    def make(name):
        relative=Path(PATHS[name])
        white_file=work.parent/"white-assets"/relative
        source=white_file.read_bytes()
        maps(work,(name,),PATHS,ATLAS,lambda *_:None,pack_charts)
        target=work.parent/"checker-assets"/relative
        target.parent.mkdir(parents=True,exist_ok=True)
        target.write_bytes(white_file.read_bytes())
        white_file.write_bytes(source)
    for name in PATHS:
        make(name)


def match_stand_in(triangles,minimum,maximum):
    return ((triangles>=minimum-2.e-4)&(triangles<=maximum+2.e-4)).all(axis=(1,2))


def remove_old_instances(model,slots,finished,placements,scales):
    found = set()
    for mesh in model.d["meshes"]:
        for primitive in mesh["primitives"]:
            attrs = {k:model.read(i) for k,i in primitive["attributes"].items()}
            positions = attrs["POSITION"]
            faces = indices(model,primitive,len(positions)).reshape(-1,3)
            points = positions[faces]
            match = {}
            for key in slots:
                name,origin = placements[key]
                width,height,depth = np.asarray(finished[name]["size"])*scales.get(key,1.)
                zone = np.asarray(origin)+np.asarray([(-width/2,0,-depth/2),(width/2,height,depth/2)])
                mask = match_stand_in(points,*zone)
                if mask.any():
                    assert int(mask.sum())==finished[name].get("old_triangles",10) and key not in found,(key,int(mask.sum()))
                    found.add(key)
                    match[key] = mask
            if not match:
                continue
            kept = faces[~np.logical_or.reduce(list(match.values()))]
            primitive["indices"] = model.acc(kept.ravel(),"SCALAR",5125 if len(positions)>65535 else 5123)
    assert found==set(slots),sorted(found)


def batch_asset(model,slots,finished,tiles,placements=SLOTS,scales=None,marker="ycHallDockJoinery"):
    scales = scales or {}
    remove_old_instances(model,slots,finished,placements,scales)
    primitive = model.d["meshes"][0]["primitives"][-1]
    atlas = RoofAtlas(model,primitive)
    attrs = {k:model.read(i) for k,i in primitive["attributes"].items()}
    lists = {k:[a] for k,a in attrs.items()}
    count = len(attrs["POSITION"])
    faces = [indices(model,primitive,count)]
    atlas_slots = {}
    for key in slots:
        name,origin = placements[key]
        source = finished[name]
        if name not in atlas_slots:
            atlas_slots[name] = atlas.add(source["pictures"],tiles)
        offset,scale = atlas_slots[name]
        row = {k:v.copy() for k,v in source["attributes"].items()}
        scale_xyz = scales.get(key)
        if scale_xyz is not None:
            row["POSITION"] *= scale_xyz
            for attr,factors in (("NORMAL",1/scale_xyz),("TANGENT",scale_xyz)):
                vectors = row[attr][:,:3]
                vectors *= factors
                vectors /= np.linalg.norm(vectors,axis=1)[:,None]
        row["POSITION"] += origin
        row["TEXCOORD_0"] = row["TEXCOORD_0"]*scale+offset
        for k,value in attrs.items():
            if k=="COLOR_0":
                row[k] = np.ones((len(row["POSITION"]),value.shape[1]),dtype=np.float32)
            lists[k].append(row[k])
        end = count+len(row["POSITION"])
        faces.append(np.arange(count,end))
        count = end
    primitive["attributes"] = {k:model.acc(np.concatenate(rows),f"VEC{rows[0].shape[1]}") for k,rows in lists.items()}
    primitive["indices"] = model.acc(np.concatenate(faces),"SCALAR",5125 if count>65535 else 5123)
    atlas.embed()
    compact(model)
    model.d["asset"].setdefault("extras",{})[marker] = list(slots)


def finalize(work,baseline):
    finish(work,tuple(PATHS),PATHS)
    out = work.parent/"candidate-assets"
    for stage in ("white-assets","checker-assets","candidate-assets"):
        root = work.parent/stage
        (root/"models/ancestral-main-west-seats.glb").write_bytes((root/PATHS[BENCH]).read_bytes())
    models = {}
    for name,asset in ((BENCH,bench()),(CRATES,crates())):
        glb = surface.GLB(out/PATHS[name])
        prim, = glb.d["meshes"][0]["primitives"]
        p = glb.read(prim["attributes"]["POSITION"])
        np.testing.assert_allclose(p.min(0),(-asset.size[0]/2,0,-asset.size[2]/2),atol=.001)
        np.testing.assert_allclose(p.max(0),(asset.size[0]/2,asset.size[1],asset.size[2]/2),atol=.001)
        record = json.loads((work/name/"mesh.json").read_bytes())
        record["parts"] = [part for part in record["parts"] if part["role"] not in ("bench-peg","case-peg")]
        # Peg heads are subpixel in both batched views. Keep the joinery
        # silhouette and share the same source charts and baked normal texture.
        attrs = {k:np.asarray(value,dtype=np.float32)
                 for k,value in surface.attributes(surface.prop_faces(record)).items()}
        pictures = [Image.open(work/name/(map_name+".png")).convert("RGB") for map_name in ("basecolor","orm","normal")]
        models[name] = {"attributes":attrs,"size":asset.size,"pictures":pictures}
    for model_name,slots,tile in (("tactical-scene",tuple(SLOTS),80),("explore-outlying-buildings",tuple(SLOTS)[:2],120)):
        path = Path("scene_new")/(model_name+".glb")
        scene = surface.GLB(baseline/path)
        if "ycHallDockJoinery" in scene.d["asset"].get("extras",{}):
            raise ValueError(f"{path}: supply the original batch with --baseline")
        batch_asset(scene,slots,models,tile)
        (out/path).parent.mkdir(parents=True,exist_ok=True)
        scene.save(out/path)


if __name__=="__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("stage",choices=("white","maps","finish"))
    cli.add_argument("--work",type=Path,required=True)
    cli.add_argument("--baseline",type=Path,default=GAME)
    args = cli.parse_args()
    if args.stage=="finish":
        finalize(args.work,args.baseline)
    else:
        {"white":white,"maps":prepare_uv}[args.stage](args.work)
