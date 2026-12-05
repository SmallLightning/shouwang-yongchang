"""Verify that only the six UV faces of the inner hip layer have changed."""
import hashlib
import io
import json
from pathlib import Path
import runpy
import sys

import numpy as np
from PIL import Image

repo,old_folder,new_folder=map(Path,sys.argv[1:])
src_old=(old_folder/"3D-SOL-001_v19_NEUTRAL_EDITABLE.bbmodel",old_folder/"3D-SOL-001_v19_PEAK_EDITABLE.bbmodel")
src_new=(new_folder/"3D-SOL-001_v20_NEUTRAL_EDITABLE.bbmodel",new_folder/"3D-SOL-001_v20_PEAK_EDITABLE.bbmodel")
def elements(path):
    source=json.loads(path.read_bytes())
    return source,{p["name"]:p for p in source["elements"]}
label="pelvic cloth"
donor="upper trouser leg R"
for x,y in zip(src_old,src_new,strict=True):
    a,ea=elements(x)
    b,eb=elements(y)
    assert all(a[k]==b[k] for k in a if k!="elements")
    assert {t for t in ea if ea[t]!=eb[t]}=={label}
    assert all(ea[label][k]==eb[label][k] for k in ea[label] if k!="faces")
    for direction,face in ea[label]["faces"].items():
        new=eb[label]["faces"][direction]
        assert {k:v for k,v in new.items() if k!="uv"}=={k:v for k,v in face.items() if k!="uv"}
        assert new["uv"]==eb[donor]["faces"][direction]["uv"]

r=repo/"asset_records/models/3D-VMD-008_v01/runtime-attachment-v01"
pack=runpy.run_path(str(r/"equipment-follow/build-equipment-follow.py"))["fixture"]
get=runpy.run_path(str(repo/"asset_records/models/3D-ENM-004_v01/appearance-v14-review/fit-coat-motion.py"))["accessor"]
old=old_folder/"3D-SOL-001_v19_GORE_DORA.glb"
new=new_folder/"3D-SOL-001_v20_LINING_DORA.glb"
a,x=pack.read_glb(old)
b,y=pack.read_glb(new)
assert a.keys()==b.keys()
assert bytes(y[:len(x)])==bytes(x)
assert all(a[k]==b[k] for k in a if k not in {"meshes","bufferViews","buffers","accessors"})
assert a["accessors"]==b["accessors"][:-1]
assert a["bufferViews"]==b["bufferViews"][:-1]
idx={n["name"]:n["mesh"] for n in a["nodes"] if "mesh" in n}
assert [j for j,q in enumerate(a["meshes"]) if q!=b["meshes"][j]]==[idx[label]]
m,m2=(p["meshes"][idx[label]] for p in (a,b))
assert all(m[k]==m2[k] for k in m if k!="primitives")
prim,=m["primitives"]
changed,=m2["primitives"]
assert {k:v for k,v in prim.items() if k!="attributes"}=={k:v for k,v in changed.items() if k!="attributes"}
assert [k for k,x in prim["attributes"].items() if changed["attributes"][k]!=x]==["TEXCOORD_0"]
sample=changed["attributes"]["TEXCOORD_0"]
assert np.allclose(get(b,y,sample)-get(a,x,prim["attributes"]["TEXCOORD_0"]),np.array([.125, .015625]),atol=1e-7)
material=a["materials"][prim["material"]]
slot=material["pbrMetallicRoughness"]["baseColorTexture"]["index"]
image=a["images"][a["textures"][slot]["source"]]
view=a["bufferViews"][image["bufferView"]]
offset=view.get("byteOffset",0)
atlas=np.asarray(Image.open(io.BytesIO(x[offset:offset+view["byteLength"]])).convert("RGBA"))
_,old_source=elements(src_old[0])
_,new_source=elements(src_new[0])
face_alpha={}
for version,source in (("old",old_source),("new",new_source)):
    face_alpha[version]={}
    for face,e in source[label]["faces"].items():
        u,v,U,V=map(int,e["uv"])
        region=atlas[min(v,V)-1:max(v,V)+2,min(u,U)-1:max(u,U)+2,3]
        face_alpha[version][face]=int(region.min())
        assert region.min()==255
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
old_qa=json.loads((old_folder/"GORE_GEOMETRY.json").read_bytes())
assert old_qa["runtime_sha256"]==sha(old)
assert all(not p["added"] for action in old_qa["actions"].values() for p in action["pairs"].values())
result={"previous_sha256":sha(old),"new_sha256":sha(new),"source_elements_changed":[label],
        "GLB_fields_changed":["meshes[pelvic cloth].primitives[0].attributes.TEXCOORD_0","append UV stream"],
        "unchanged_original_geometry_meshes":len(a["meshes"]),"same_animations":len(a["animations"]),"alpha_min_per_face_with_one_pixel_margin":face_alpha,
        "transferred_geometric_coverage":{"motion_count":len(old_qa["actions"]),"samples_per_clip":old_qa["samples_per_clip"],
           "tests_per_clip":old_qa["pairs_per_clip"],"source_report_sha256":sha(old_folder/"GORE_GEOMETRY.json")}}
(new_folder/"LINING_GEOMETRY_EQUIVALENCE.json").write_text(json.dumps(result,indent=2)+"\n",encoding="utf-8")
print(result)

