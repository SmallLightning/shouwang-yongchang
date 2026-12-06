"""Assemble baked farm surface variants and replace their obsolete render layers."""
import argparse
import io
import json
from pathlib import Path

from PIL import Image
from build_farm_terraces import GAME, KEYS, PATHS, RICE, np, surface


SCENE=Path("scene_new/props_r04/farm-terraces.glb")
BATCHES={
    Path("scene_new/static-decor.glb"):("farm-crops-irrigation",),
    Path("scene_new/static-terrain.glb"):("farm-fields-01","farm-fields-02"),
}


def used_views(model, refs):
    doc=model.d
    original_views=doc["bufferViews"]
    original_bytes=model.buf
    doc["bufferViews"]=[]
    model.buf=bytearray()
    moved={}
    for ref in refs:
        old=ref["bufferView"]
        if old not in moved:
            info=original_views[old]
            a=info.get("byteOffset",0)
            moved[old]=model.view(original_bytes[a:a+info["byteLength"]])
            model.d["bufferViews"][moved[old]].update({k:info[k] for k in ("target","byteStride") if k in info})
        ref["bufferView"]=moved[old]


def compact(model):
    doc=model.d
    prims=[p for mesh in doc["meshes"] for p in mesh["primitives"]]
    pa=sorted({i for p in prims for i in p["attributes"].values()}|{p["indices"] for p in prims if "indices" in p})
    doc["accessors"]=[doc["accessors"][i] for i in pa]
    materials=sorted({p["material"] for p in prims})
    doc["materials"]=[doc["materials"][i] for i in materials]
    for p in prims:
        p["attributes"]={k:pa.index(v) for k,v in p["attributes"].items()}
        if "indices" in p:
            p["indices"]=pa.index(p["indices"])
        p["material"]=materials.index(p["material"])
    links=[ref for material in doc["materials"]
           for group in (material,material.get("pbrMetallicRoughness",{}))
           for key,ref in group.items() if key.endswith("Texture")]
    textures=sorted({ref["index"] for ref in links})
    doc["textures"]=[doc["textures"][i] for i in textures]
    for ref in links:
        ref["index"]=textures.index(ref["index"])
    images=sorted({tex["source"] for tex in doc["textures"]})
    doc["images"]=[doc["images"][i] for i in images]
    for tex in doc["textures"]:
        tex["source"]=images.index(tex["source"])
    used_views(model,[*doc["accessors"],*doc["images"]])


def strip_batched(base,target,relative,sources):
    model=surface.GLB(base/relative)
    selection=set()
    for name in sources:
        original=surface.GLB(base/"quality_models"/f"{name}.glb")
        p,=original.d["meshes"][0]["primitives"]
        target_points=original.read(p["attributes"]["POSITION"])
        match=[]
        for i,mesh in enumerate(model.d["meshes"]):
            for prim in mesh["primitives"]:
                if np.array_equal(model.read(prim["attributes"]["POSITION"]),target_points):
                    match.append(i)
        assert len(match)==1,(relative,name,match)
        selection.add(match[0])
    remaining=[i for i in range(len(model.d["meshes"])) if i not in selection]
    model.d["meshes"]=[model.d["meshes"][i] for i in remaining]
    nodes=model.d["nodes"]
    removable={i for i,node in enumerate(nodes) if node.get("mesh") in selection}
    retained=[i for i in range(len(nodes)) if i not in removable]
    for i in retained:
        node=nodes[i]
        if "mesh" in node:
            node["mesh"]=remaining.index(node["mesh"])
        if "children" in node:
            node["children"]=[retained.index(j) for j in node["children"] if j not in removable]
    model.d["nodes"]=[nodes[i] for i in retained]
    for scene in model.d["scenes"]:
        scene["nodes"]=[retained.index(j) for j in scene["nodes"] if j not in removable]
    compact(model)
    path=target/relative
    path.parent.mkdir(parents=True,exist_ok=True)
    model.save(path)
    return len(selection)


def remove_overlays(base,output):
    relative=Path("scene_new/layout_r02/map-batch.glb")
    model=surface.GLB(base/relative)
    primitive=model.d["meshes"][0]["primitives"][0]
    vertices=model.read(primitive["attributes"]["POSITION"]).reshape(-1,3,3)
    author=GAME/"authoring/map-r02"
    layout=json.loads((author/"layout-r01.json").read_bytes())
    added=json.loads((author/"layout-r02-additions.json").read_bytes())
    patches=[(p["id"],p["polygon"],.018) for p in layout["plots"] if p["id"] in ("06-2","06-3")]
    patches.extend((p["id"],p["polygon"],.034) for p in added["surfaces"] if p["id"]=="F1")
    removed=np.zeros(len(vertices),dtype=bool)
    counts={}
    for key,points,height in patches:
        same=np.linalg.norm(vertices[:,:,[0,2],None]-
                            np.array(points).T[None,None,:,:],axis=2).min(axis=-1)<.0001
        face=same.all(1)&(abs(vertices[:,:,1]-height)<.0001).all(1)
        assert face.sum()==len(points)-2,(key,int(face.sum()))
        counts[key]=int(face.sum())
        removed|=face
    for key,acc in list(primitive["attributes"].items()):
        values=model.read(acc)[np.repeat(~removed,3)]
        primitive["attributes"][key]=model.acc(values,f"VEC{values.shape[1]}")
    compact(model)
    path=output/relative
    path.parent.mkdir(parents=True,exist_ok=True)
    model.save(path)
    return counts


def textures(model,primitive):
    m=model.d["materials"][primitive["material"]]
    pbr=m["pbrMetallicRoughness"]
    for ref in (pbr["baseColorTexture"],pbr["metallicRoughnessTexture"],m["normalTexture"]):
        image=model.d["textures"][ref["index"]]["source"]
        view=model.d["bufferViews"][model.d["images"][image]["bufferView"]]
        a=view.get("byteOffset",0)
        yield Image.open(io.BytesIO(model.buf[a:a+view["byteLength"]])).convert("RGB")


def combined(work,variant,output):
    data=json.loads((work.parent/"field-geometry.json").read_bytes())
    fields=[]
    use_atlas=variant!="white-assets"
    tile=(768,512,512)
    atlases=[Image.new("RGB",(s*2,s*2)) for s in tile]
    for i,key in enumerate(KEYS):
        path=work.parent/variant/PATHS[key]
        if variant=="checker-assets" and not path.is_file():
            path=work.parent/"white-assets"/PATHS[key]
        model=surface.GLB(path)
        p,=model.d["meshes"][0]["primitives"]
        attrs={key:model.read(acc) for key,acc in p["attributes"].items()}
        offset=np.array([i%2,i//2])
        if use_atlas:
            for j,bitmap in enumerate(textures(model,p)):
                s=tile[j]
                atlases[j].paste(bitmap.resize((s,s),Image.Resampling.LANCZOS),tuple(offset*s))
            attrs["TEXCOORD_0"]=(attrs["TEXCOORD_0"]+offset)*.5
        if key==RICE:
            for x,y,z,turn,scale in data["plantings"]:
                a,b=np.cos(turn),np.sin(turn)
                rot=np.array(((a,0,b),(0,1,0),(-b,0,a)))
                copy=dict(attrs)
                copy["POSITION"]=attrs["POSITION"]@rot.T*scale+(x,y,z)
                copy["NORMAL"]=attrs["NORMAL"]@rot.T
                if "TANGENT" in attrs:
                    copy["TANGENT"]=np.column_stack((attrs["TANGENT"][:,:3]@rot.T,attrs["TANGENT"][:,3]))
                fields.append(copy)
        else:
            fields.append(attrs)
    geometry={key:np.concatenate([part[key] for part in fields]) for key in fields[0]}
    target=output/SCENE
    target.parent.mkdir(parents=True,exist_ok=True)
    if use_atlas:
        surface.export(target,[(geometry,[np.asarray(img) for img in atlases])])
        model=surface.GLB(target)
    else:
        model=surface.GLB()
        model.d["nodes"]=[{"mesh":0}]
        model.d["materials"]=[{"pbrMetallicRoughness":{"baseColorFactor":[.66,.63,.57,1]}}]
        attr={key:model.acc(values,f"VEC{values.shape[1]}") for key,values in geometry.items()}
        model.d["meshes"]=[{"primitives":[{"attributes":attr,"material":0}]}]
    model.d["materials"][0]["doubleSided"]=True
    model.save(target)
    return {"plants":len(data["plantings"]),"triangles":len(geometry["POSITION"])//3,
            "bytes":target.stat().st_size}


def physics(work,output):
    data=json.loads((work.parent/"field-geometry.json").read_bytes())
    origin=",".join(f"{x:g}" for x in data["origin"])
    prefix=f"-- Walkable surface triangles from the fitted farm geometry.\nreturn {{origin={{{origin}}},faces={{\n"
    rows=[" {"+",".join(f"{value:.7f}" for vertex in face for value in vertex)+"},"
          for face in data["surfaces"]]
    (output/"FarmFieldData.lua").write_text(prefix+"\n".join(rows)+"\n}}\n",encoding="utf8")


if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("mode",choices=("white","checker","finish"))
    parser.add_argument("--work",type=Path,required=True)
    args=parser.parse_args()
    scene=args.work.parent
    stage={"white":"white-assets","checker":"checker-assets","finish":"candidate-assets"}[args.mode]
    output=scene/stage
    result=combined(args.work,stage,output)
    if args.mode!="checker":
        result["removed_meshes"]={str(p):strip_batched(scene/"before-assets",output,p,n)
                                  for p,n in BATCHES.items()}
        result["removed_overlays"]=remove_overlays(scene/"before-assets",output)
        physics(args.work,output)
    (scene/f"assembly-{args.mode}.json").write_text(json.dumps(result,indent=2),encoding="utf8")
