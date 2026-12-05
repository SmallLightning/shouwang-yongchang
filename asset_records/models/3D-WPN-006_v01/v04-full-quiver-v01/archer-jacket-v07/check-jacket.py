"""Audit the actual v07 Blockbench export, Dora images, and v06 reference export."""
from collections import Counter
from pathlib import Path
from io import BytesIO
import base64
import hashlib
import json
import runpy
import sys

import numpy as np
from PIL import Image, ImageDraw, ImageFont

repo, old_doc, old_glb, folder, reference = map(Path,sys.argv[1:])
new_doc=folder/"3D-SOL-001_v07_JACKET_EDITABLE.bbmodel"
new_glb=folder/"3D-SOL-001_v07_JACKET_NATIVE.glb"
path=repo/"asset_records/models/3D-VMD-008_v01/runtime-attachment-v01"
fit=runpy.run_path(str(repo/"asset_records/models/3D-ENM-004_v01/appearance-v14-review/fit-coat-motion.py"))
gltf=runpy.run_path(str(path/"equipment-follow/build-equipment-follow.py"))["fixture"]
checks=runpy.run_path(str(path/"equipped-walk-v04/check-equipped-crossings.py"))
checks["positive_control"]()
intersect=checks["overlaps"]
cuffs=("folded linen hem L","folded linen hem R")
clothing=("chest jacket","waist jacket","upper shoulder drape","shoulder roll L",
          "shoulder roll R","short linen collar","cross linen collar","olive sleeve L",
          "olive sleeve R","shoulder sleeve facet L","shoulder sleeve facet R",
          "inset neckline","rear neck piping")+tuple(
          f"{label} {side}" for label in ("front skirt panel","back skirt panel","outer skirt turn") for side in "LR")

def sha(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()

def load(p):
    m=object.__new__(fit["Model"])
    m.doc,m.data=gltf.read_glb(p)
    m.nodes=m.doc["nodes"]
    m.ids={node["name"]:index for index,node in enumerate(m.nodes)}
    m.parents={child:idx for idx,node in enumerate(m.nodes) for child in node.get("children",[])}
    return m

def clip_tracks(m,c):
    sampler=c["samplers"]
    tracks={}
    for channel in c["channels"]:
        target=channel["target"]
        current=sampler[channel["sampler"]]
        tracks[m.nodes[target["node"]]["name"],target["path"]]=(
            current.get("interpolation","LINEAR"),
            np.asarray(m.acc(current["input"])).tobytes(),
            np.asarray(m.acc(current["output"])).tobytes())
    return tracks

def primitive_arrays(m,name):
    node=m.nodes[name if isinstance(name,int) else m.ids[name]]
    return [{
        "v":m.acc(p["attributes"]["POSITION"]),
        "uv":m.acc(p["attributes"]["TEXCOORD_0"]),
        "f":m.acc(p["indices"]).astype(int).reshape(-1,3),
        "material":m.doc["materials"][p["material"]],
    } for p in m.doc["meshes"][node["mesh"]]["primitives"]]


def pixel_image(m, name):
    tex,= (item for item in m.doc["textures"] if item.get("name")==name)
    image=m.doc["images"][tex["source"]]
    info=m.doc["bufferViews"][image["bufferView"]]
    offset=info.get("byteOffset",0)
    return Image.open(BytesIO(m.data[offset:offset+info["byteLength"]])).convert("RGBA")

def model_texture(src):
    return Image.open(BytesIO(base64.b64decode(src["textures"][0]["source"].split(",",1)[1]))).convert("RGBA")

a,b=(json.loads(p.read_text(encoding="utf-8")) for p in (old_doc,new_doc))
assert a["animations"]==b["animations"] and a["outliner"]==b["outliner"]
assert a["textures"][1:]==b["textures"][1:]
changes={old["name"] for old,new in zip(a["elements"],b["elements"],strict=True) if old!=new}
assert changes==set(clothing+cuffs)
for element_old,element_new in zip(a["elements"],b["elements"],strict=True):
    assert element_old["name"]==element_new["name"] and element_old["uuid"]==element_new["uuid"]
    if element_old["name"] in clothing:
        assert {k:v for k,v in element_old.items() if k!="faces"}=={k:v for k,v in element_new.items() if k!="faces"}
old,new=load(old_glb),load(new_glb)
assert old.nodes==new.nodes
assert len(old.doc["meshes"])==len(new.doc["meshes"])==122
assert not new.doc.get("skins")
same_meshes=[]
for index,node in enumerate(old.nodes):
    name=node["name"]
    if "mesh" not in node or name in cuffs:
        continue
    for before,after in zip(primitive_arrays(old,index),primitive_arrays(new,index),strict=True):
        for field in ("v","f","material"):
            assert np.array_equal(before[field],after[field]),(name,field)
        if name not in clothing:
            assert np.array_equal(before["uv"],after["uv"]),name
    same_meshes.append(name)
clips=[c["name"] for c in old.doc["animations"]]
assert clips==[c["name"] for c in new.doc["animations"]]
for first,second in zip(old.doc["animations"],new.doc["animations"],strict=True):
    assert clip_tracks(old,first)==clip_tracks(new,second),first["name"]
old_texture=model_texture(a)
new_texture=model_texture(b)
assert old_texture.crop((0,0,512,280)).tobytes()==new_texture.crop((0,0,512,280)).tobytes()
for texture in old.doc["textures"]:
    name=texture["name"]
    expected=new_texture if name=="archer-v03" or name=="archer-v03.png" else pixel_image(old,name)
    x=np.asarray(expected)
    y=np.asarray(pixel_image(new,name))
    assert np.array_equal(x[:,:,3],y[:,:,3]) and np.array_equal(x[x[:,:,3]>0],y[y[:,:,3]>0]),name
topology={}
for name in cuffs:
    block,=primitive_arrays(new,name)
    vertices, remap=np.unique(np.round(block["v"],decimals=7),axis=0,return_inverse=True)
    faces=remap[block["f"]]
    edges=Counter((int(i),int(j)) for row in faces for i,j in zip(row,np.roll(row,-1)))
    assert len(vertices)==80 and len(faces)==160
    assert all(count==edges[j,i]==1 for (i,j),count in edges.items()),name
    assert len(vertices)-len(edges)//2+len(faces)==0
    triangles=vertices[faces]
    volume=np.einsum("ij,ij->i",triangles[:,0],np.cross(triangles[:,1],triangles[:,2])).sum()/6
    assert volume>0
    topology[name]={"vertices":len(vertices),"triangles":len(faces),"signed_volume":float(volume)}

photos=folder/"frames"
poses={}
for line in (folder/"DORA_JACKET.txt").read_text(encoding="utf-8-sig").splitlines():
    if "[JACKET] POSE " in line:
        key, clip, phase, mode=line.split("[JACKET] POSE ",1)[1].split()
        poses[key]=(clip,float(phase),mode)
assert len(poses)==18
labels=("FULL","FRONT","LEFT","RIGHT","REAR","WALK","RAISE","CROSS","BEND")
visual={}
for key in labels:
    akey,bkey=key+"_OLD",key+"_NEW"
    assert poses[akey][:2]==poses[bkey][:2]
    images=[np.asarray(Image.open(photos/(k+".png")).convert("RGB")) for k in (akey,bkey)]
    assert images[0].shape==images[1].shape==(720,1280,3)
    y,x=np.where(np.any(images[0]!=images[1],axis=2))
    assert len(x)>0
    visual[key]={"phase":poses[akey][1],"clip":poses[akey][0],"changed_pixels":len(x),
        "bounds":[int(v) for v in (x.min(),y.min(),x.max(),y.max())],
        "files":{k:sha(photos/(k+".png")) for k in (akey,bkey)}}
meta=json.loads((folder/"NATIVE_EXPORT.json").read_text(encoding="utf-8-sig"))
assert sha(new_doc)==meta["source"].lower() and sha(new_glb)==meta["glb"].lower()
out={"source_sha256":sha(new_doc),"native_sha256":sha(new_glb),"reference_sha256":sha(reference),
     "mesh_count":122,"equal_primitive_positions_and_indices":len(same_meshes),
     "exact_tracks":clips,"changed_source_elements":sorted(changes),"sleeve_closed_surface_topology":topology,
     "same_pose":visual}
(folder/"NATIVE_RECHECK.json").write_text(json.dumps(out,indent=2)+"\n",encoding="utf-8")
print("native",out["mesh_count"],len(same_meshes),clips,topology,flush=True)

props=["v05 continuous crossbody hemp","quiver_body","linen_harness","bow_stepped_body",
       "bow_grip","bow_visual_string"]+[f"arrow_slot_{i}" for i in range(1,6)]
arm_parts={side:[f"{n} {side}" for n in ("bare forearm","dark wrist guard","olive sleeve",
            "shoulder sleeve facet","folded linen hem")] for side in "LR"}
body_parts=["chest jacket","waist jacket","upper shoulder drape","short linen collar","cross linen collar",
            "neck","linen waist wrap"]+[f"shoulder roll {s}" for s in "LR"]
names=cuffs+tuple(props+body_parts+arm_parts["L"]+arm_parts["R"])
raw_collection={}
for model in (old,new):
    raw_collection[model]={
        n:np.concatenate([p["v"][p["f"]] for p in primitive_arrays(model,n)]) for n in dict.fromkeys(names)
    }

def check_pose(model,curve,time,include_bow):
    world=model.world(curve,time)
    grouped={}
    for name,tris in raw_collection[model].items():
        mat=world[model.ids[name]]
        grouped[name]=tris@mat[:3,:3].T+mat[:3,3]
    hits=set()
    for side,other in (("L","R"),("R","L")):
        label=f"folded linen hem {side}"
        cuff=grouped[label]
        lo,hi=cuff.min(axis=(0,1)),cuff.max(axis=(0,1))
        targets=props+body_parts+arm_parts[other]+arm_parts[side][:-1]
        for n in targets:
            if n.startswith("bow_") and not include_bow:
                continue
            if label>n and n in cuffs:
                continue
            block=grouped[n]
            if (lo>block.max(axis=(0,1))+1e-7).any() or (hi<block.min(axis=(0,1))-1e-7).any():
                continue
            if len(intersect(cuff,block)[0]):
                hits.add((label,n))
    return hits

sweeps={}
for clip in clips:
    ca,cb=(m.curves(clip) for m in (old,new))
    old_counts,new_counts,new_only=Counter(),Counter(),Counter()
    n=481
    for t in np.linspace(0,1,n,endpoint=False):
        x=check_pose(old,ca,t,clip in ("Idle","Walk"))
        y=check_pose(new,cb,t,clip in ("Idle","Walk"))
        old_counts.update("|".join(pair) for pair in x)
        new_counts.update("|".join(pair) for pair in y)
        new_only.update("|".join(pair) for pair in y-x)
    sweeps[clip]={"samples":n,"v06":dict(old_counts),"v07":dict(new_counts),"v07_only":dict(new_only)}
    print(clip,"new-frame-pairs",new_only,flush=True)
(folder/"SLEEVE_CLEARANCE.json").write_text(json.dumps(sweeps,indent=2)+"\n",encoding="utf-8")
