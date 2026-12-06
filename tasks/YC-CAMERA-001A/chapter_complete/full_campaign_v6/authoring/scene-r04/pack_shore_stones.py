"""Replace only the obsolete shore stones in the individual, near and overview meshes."""
import argparse
from copy import deepcopy
import json
from pathlib import Path
import random
import sys

import numpy as np

GAME = Path(__file__).resolve().parents[2]
sys.path[:0] = [str(GAME), str(GAME / "authoring/map-r02")]
from build_surface_details import GLB
from close_entrance_paving import components

SOURCE = Path("quality_models/bank-stone-reeds.glb")
BATCHES = (Path("scene_new/static-decor.glb"), Path("scene_new/overview-static-decor.glb"))


def first(model):
    return model.d["meshes"][0]["primitives"][0]


def vertices(model, part):
    return {key: model.read(index) for key, index in part["attributes"].items()}


def indices(model, part):
    return model.read(part["indices"]).reshape(-1, 3)


def prime_river():
    river = GLB(GAME / "quality_models/river.glb")
    part = first(river)
    xyz = vertices(river, part)["POSITION"]
    triangles = xyz[indices(river, part)][:, :, [0, 2]]
    mid = triangles.min(axis=1), triangles.max(axis=1)
    return triangles, mid


def wet(point, water):
    triangles, (lo, hi) = water
    active = ((point >= lo-1e-6) & (point <= hi+1e-6)).all(axis=1)
    active = triangles[active]
    a, b, c = active.transpose(1, 0, 2)
    ab, ac, ap = b-a, c-a, point-a
    det = ab[:, 0]*ac[:, 1]-ab[:, 1]*ac[:, 0]
    use = np.abs(det)>1e-8
    u = (ap[use, 0]*ac[use, 1]-ap[use, 1]*ac[use, 0])/det[use]
    v = (ab[use, 0]*ap[use, 1]-ab[use, 1]*ap[use, 0])/det[use]
    return bool(((u>=-1e-5) & (v>=-1e-5) & (u+v<=1+1e-5)).any())


def align(vertices, water):
    pts = vertices[:, [0, 2]]
    center = pts.mean(0)
    _, directions = np.linalg.eigh((pts-center).T @ (pts-center))
    along = directions[:, 1]
    across = np.array([-along[1], along[0]])
    probes = (.09, .17, .24, .34, .47)
    bias = sum(wet(center+step*across, water) - wet(center-step*across, water)
               for step in probes)
    assert bias, f"Indeterminate river side at {center}"
    if bias>0:
        along, across = -along, -across
    return center, along, across


def variants(model):
    return [(vertices(model, mesh["primitives"][0]), indices(model, mesh["primitives"][0]))
            for mesh in model.d["meshes"]]


def select_stones(count, rng):
    selected = []
    index = 0
    while index<count:
        run = 2 if rng.random()<.32 else 1
        selected.extend(range(index, min(index+run,count)))
        index += run + rng.choices((1,2,3,4), weights=(7,5,2,1))[0]
    return selected


def pack_stones(coordinates, old, parts):
    water = prime_river()
    groups = components(coordinates, old)
    ordered = list(dict.fromkeys(groups))
    rng = random.Random(1556)
    chunks, faces, placements = [], [], []
    length = 0
    for sequence in select_stones(len(ordered), rng):
        group = ordered[sequence]
        footprint = np.unique(coordinates[old[groups==group]].reshape(-1, 3), axis=0)
        ctr, along, shore = align(footprint, water)
        attrs, local_faces = rng.choice(parts)
        scale = np.array([rng.uniform(.34,.53),1,rng.uniform(.23,.31)])
        elevation = rng.uniform(-.147,-.122)
        lean = rng.uniform(-.14,.14)
        turn = np.cos(lean)*along+np.sin(lean)*shore
        side = np.array([-turn[1],turn[0]])
        basis = np.array([[turn[0],0,side[0]],[0,1,0],[turn[1],0,side[1]]])
        push = rng.uniform(.025,.065)
        x,z = ctr+push*shore
        local = attrs["POSITION"]
        crown_height = rng.uniform(.034,.091)
        scale[1] = (crown_height-elevation)/local[:,1].max()
        positions = (local*scale) @ basis.T + [x,elevation,z]
        normals = (attrs["NORMAL"]/scale) @ basis.T
        normals /= np.linalg.norm(normals, axis=1, keepdims=True)
        tangents = (attrs["TANGENT"][:, :3]*scale) @ basis.T
        tangents -= np.sum(tangents*normals,axis=1,keepdims=True)*normals
        tangents /= np.linalg.norm(tangents,axis=1,keepdims=True)
        tangents = np.column_stack((tangents,attrs["TANGENT"][:,3]))
        # Stone footprint stays inside the old extent on the water side and along the channel.
        projection = (positions[:,[0,2]]-ctr) @ np.stack((along,shore)).T
        old_local = (footprint[:,[0,2]]-ctr) @ np.stack((along,shore)).T
        assert projection[:,1].min()>=old_local[:,1].min()-.003, (x,z)
        assert projection[:,0].min()>=old_local[:,0].min()-.003, (x,z)
        assert projection[:,0].max()<=old_local[:,0].max()+.003, (x,z)
        crown = positions[:,1].max()
        assert crown<.111 and elevation<-.095
        tint = rng.uniform(.89,1)
        chunks.append({"POSITION":positions,"NORMAL":normals,"TANGENT":tangents,
                       "TEXCOORD_0":attrs["TEXCOORD_0"],"COLOR_0":np.tile((tint,tint,tint), (len(local),1))})
        faces.append(local_faces+length)
        length += len(local)
        placements.append([int(sequence), round(float(x),5),round(float(z),5),round(float(crown),5)])
    return {key:np.concatenate([chunk[key] for chunk in chunks]) for key in chunks[0]}, np.concatenate(faces), placements


def attribute_ids(model, data):
    return {key:model.acc(value,f"VEC{value.shape[1]}") for key,value in data.items()}


def attach_material(model, library):
    material = deepcopy(library.d["materials"][first(library)["material"]])
    model.d.setdefault("images", [])
    model.d.setdefault("textures", [])
    model.d.setdefault("samplers", [])
    sampler = len(model.d["samplers"])
    model.d["samplers"].append({"magFilter":9729,"minFilter":9987,"wrapS":33071,"wrapT":33071})
    for textures in (material, material["pbrMetallicRoughness"]):
        for key,value in textures.items():
            if not key.endswith("Texture"):
                continue
            original = library.d["textures"][value["index"]]
            source = deepcopy(library.d["images"][original["source"]])
            view = library.d["bufferViews"][source["bufferView"]]
            start = view.get("byteOffset",0)
            source["bufferView"] = model.view(library.buf[start:start+view["byteLength"]])
            model.d["textures"].append({"sampler":sampler,"source":len(model.d["images"])})
            model.d["images"].append(source)
            value["index"]=len(model.d["textures"])-1
    model.d["materials"].append(material)
    return len(model.d["materials"])-1


def compact(model):
    # These static generated scenes have only mesh and image references to binary data.
    old = model.buf
    views = model.d["bufferViews"]
    accessors = model.d["accessors"]
    assert not model.d.get("animations") and not model.d.get("skins")
    assert not any("sparse" in a for a in accessors)
    model.buf=bytearray()
    model.d["bufferViews"]=[]
    model.d["accessors"]=[]
    view_remap, acc_remap={}, {}
    def use_view(key):
        if key not in view_remap:
            info = dict(views[key])
            assert info["buffer"]==0
            start = info.get("byteOffset",0)
            mapped = model.view(old[start:start+info["byteLength"]])
            model.d["bufferViews"][mapped].update(
                {k:v for k,v in info.items() if k not in {"buffer","byteOffset","byteLength"}})
            view_remap[key]=mapped
        return view_remap[key]
    def use_accessor(key):
        if key not in acc_remap:
            info = dict(accessors[key])
            info["bufferView"]=use_view(info["bufferView"])
            acc_remap[key]=len(model.d["accessors"])
            model.d["accessors"].append(info)
        return acc_remap[key]
    for mesh in model.d["meshes"]:
        for part in mesh["primitives"]:
            assert not part.get("targets") and not part.get("extensions")
            part["attributes"]={key:use_accessor(val) for key,val in part["attributes"].items()}
            if "indices" in part:
                part["indices"]=use_accessor(part["indices"])
    for image in model.d["images"]:
        image["bufferView"]=use_view(image["bufferView"])


def same_render_data(before, after, left, right):
    return (left.get("material")==right.get("material") and left.get("mode")==right.get("mode")
            and all(np.array_equal(a, vertices(after,right)[key]) for key,a in vertices(before,left).items())
            and (("indices" not in left and "indices" not in right)
                 or np.array_equal(indices(before,left),indices(after,right))))


def install(output, library, baseline):
    original=GLB(baseline/SOURCE)
    old=first(original)
    data=vertices(original,old)
    all_faces=indices(original,old)
    colors=data["TEXCOORD_0"][all_faces,0]
    remove=np.isclose(colors,.2625).all(axis=1)|np.isclose(colors,.2875).all(axis=1)
    assert int(remove.sum())==5072 and len(all_faces)==9852
    remain=all_faces[~remove]
    used, reed_faces=np.unique(remain,return_inverse=True)
    reed_data={k:v[used] for k,v in data.items()}
    rock_data, rock_faces, placements=pack_stones(data["POSITION"],all_faces[remove],variants(library))
    assert len(rock_faces)<=int(remove.sum())
    paths={}
    for relative in (SOURCE,*BATCHES):
        model=GLB(baseline/relative)
        before=GLB(baseline/relative)
        part=first(model)
        assert np.array_equal(indices(model,part),all_faces)
        assert all(np.array_equal(v,vertices(model,part)[k]) for k,v in data.items())
        part["attributes"]=attribute_ids(model,reed_data)
        part["indices"]=model.acc(reed_faces,"SCALAR",5123)
        rocks={"attributes":attribute_ids(model,rock_data),"material":attach_material(model,library),
               "indices":model.acc(rock_faces,"SCALAR",5123)}
        model.d["meshes"][0]["primitives"].append(rocks)
        compact(model)
        target=output/relative
        target.parent.mkdir(parents=True,exist_ok=True)
        model.save(target)
        candidate=GLB(target)
        reeds=first(candidate)
        assert np.array_equal(indices(candidate,reeds),reed_faces.reshape(-1,3))
        assert all(np.array_equal(v,vertices(candidate,reeds)[k]) for k,v in reed_data.items())
        for m,n in zip(before.d["meshes"],candidate.d["meshes"]):
            for left,right in zip(m["primitives"],n["primitives"]):
                if left is not first(before):
                    assert same_render_data(before,candidate,left,right), relative
        paths[str(relative)]=[len(before.buf),len(candidate.buf)]
    return {"old_triangles":int(remove.sum()),"new_triangles":len(rock_faces),"reeds_preserved":len(remain),
            "old_stones":int(remove.sum())//16,"stones":len(placements),"placements":placements,
            "GLB_binary_bytes_before_after":paths}


if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--library",type=Path,required=True)
    parser.add_argument("--output",type=Path,required=True)
    parser.add_argument("--baseline",type=Path,default=GAME)
    args=parser.parse_args()
    library=GLB(args.library)
    stats=install(args.output,library,args.baseline)
    stats_path=args.output.parent/"shore-stone-assembly.json"
    stats_path.write_text(json.dumps(stats,indent=2)+"\n",encoding="utf8")
    print({k:v for k,v in stats.items() if k!="placements"})
