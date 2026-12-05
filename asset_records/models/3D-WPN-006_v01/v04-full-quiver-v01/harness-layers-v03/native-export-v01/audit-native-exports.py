"""Inspect native Blockbench exports before attempting a Dora handoff."""
from collections import Counter
from pathlib import Path
import hashlib
import io
import json
import runpy
import sys
import numpy as np
from PIL import Image

RIG=Path("asset_records/models/3D-VMD-008_v01/runtime-attachment-v01/equipment-follow/build-equipment-follow.py")
def sha(b):
    return hashlib.sha256(b).hexdigest()

def pixel(data):
    im=Image.open(io.BytesIO(data)).convert("RGBA")
    values=np.array(im)
    # Transparent RGB can be discarded by the canvas that serializes an embedded atlas.
    rgba=values.copy()
    rgba[values[:,:,3]==0,:3]=0
    return im.size,sha(rgba.tobytes())

def atlas(g,raw,i):
    v=g["bufferViews"][g["images"][i]["bufferView"]]
    o=v.get("byteOffset",0)
    return raw[o:o+v["byteLength"]]

def inspect(repo,fixture,root):
    lib=runpy.run_path(str(repo/RIG))["fixture"]
    input_names={}
    for file in ("actor-lapel.glb","quiver.glb","shoulder-fit.glb","bow.glb"):
        g,raw=lib.read_glb(fixture/file)
        for i in range(len(g["images"])):
            size,digest=pixel(atlas(g,raw,i))
            input_names[digest]=(f"{file} image {i}",size)
    data={}
    for file in ("native-parts.glb","native-armature.glb"):
        g,raw=lib.read_glb(root/file)
        nodes=g["nodes"]
        groups={name:{i for i,n in enumerate(nodes) if n.get("name")==name}
                for name in ("Root","Chest","HandL","C4 bow","Five-arrow quiver",
                             *(f"arrow_slot_{i}" for i in range(1,6)))}
        assert all(groups[key] for key in ("Root","Chest","HandL","C4 bow","Five-arrow quiver"))
        materials=[]
        for i,material in enumerate(g["materials"]):
            tex=g["textures"][material["pbrMetallicRoughness"]["baseColorTexture"]["index"]]
            size,key=pixel(atlas(g,raw,tex["source"]))
            materials.append({"slot":i,"input_rgba_atlas":input_names.get(key),
                             "rgba_sha256":key,"size":size,
                             "alpha_mode":material.get("alphaMode","OPAQUE"),
                             "sampler":g["samplers"][tex["sampler"]] if "sampler" in tex else None})
        assert len(materials)==5 and all(x["input_rgba_atlas"] for x in materials)
        bow_slot=next(row["slot"] for row in materials if row["input_rgba_atlas"][0].startswith("bow.glb"))
        data[file]={"sha256":sha((root/file).read_bytes()),"nodes":len(nodes),"skins":len(g.get("skins",[])),
                    "meshes":len(g["meshes"]),"draws_by_material":dict(Counter(
                      p["material"] for mesh in g["meshes"] for p in mesh["primitives"])),
                    "clips":{a["name"]:len(a["channels"]) for a in g["animations"]},
                    "groups":{key:sorted(value) for key,value in groups.items()},"materials":materials,"bow_material":bow_slot}
    (root/"NATIVE_EXPORTS.json").write_text(json.dumps(data,indent=2)+"\n",encoding="UTF-8")
    print([(k,v["bow_material"],v["draws_by_material"],v["clips"]) for k,v in data.items()])

if __name__=="__main__":
    inspect(*map(Path,sys.argv[1:]))
