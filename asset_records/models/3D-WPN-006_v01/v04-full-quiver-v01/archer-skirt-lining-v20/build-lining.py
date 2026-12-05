"""Give the fitted inner hip layer the same atlas entries as the existing trousers."""
from copy import deepcopy
import hashlib
import json
from pathlib import Path
import runpy
import sys

import numpy as np

repo,runtime,neutral,peak,new_glb,new_neutral,new_peak,record=map(Path,sys.argv[1:])
piece="pelvic cloth"
donor_name="upper trouser leg R"
sources={old:json.loads(old.read_bytes()) for old in (neutral,peak)}
uv_delta=None
for label,source in sources.items():
    nodes={e["name"]:e for e in source["elements"]}
    obj=nodes[piece]
    donor=nodes[donor_name]
    assert obj["type"]==donor["type"]=="cube"
    assert all(obj["faces"][side]["texture"]==f["texture"] and obj["faces"][side].get("rotation",0)==f.get("rotation",0)
                  for side,f in donor["faces"].items())
    difference={tuple(np.array(f["uv"])-np.array(obj["faces"][d]["uv"])) for d,f in donor["faces"].items()}
    assert len(difference)==1
    current=np.reshape(next(iter(difference)),(2,2))
    assert np.array_equal(current[0],current[1])
    if uv_delta is not None:
        assert np.array_equal(uv_delta,current[0])
    uv_delta=current[0]
    for d,f in donor["faces"].items():
        obj["faces"][d]["uv"]=deepcopy(f["uv"])

base=repo/"asset_records/models/3D-VMD-008_v01/runtime-attachment-v01"
pack=runpy.run_path(str(base/"equipment-follow/build-equipment-follow.py"))["fixture"]
accessor=runpy.run_path(str(repo/"asset_records/models/3D-ENM-004_v01/appearance-v14-review/fit-coat-motion.py"))["accessor"]
doc,buf=pack.read_glb(runtime)
def mesh(name):
    n=next(x for x in doc["nodes"] if x["name"]==name)
    x,=doc["meshes"][n["mesh"]]["primitives"]
    return x
uv_part=mesh(piece)
uv_leg=mesh(donor_name)
assert uv_part["material"]==uv_leg["material"]
baseuv=accessor(doc,buf,uv_part["attributes"]["TEXCOORD_0"])
donor=accessor(doc,buf,uv_leg["attributes"]["TEXCOORD_0"])
offset=donor.min(axis=0)-baseuv.min(axis=0)
assert np.allclose(abs(offset),uv_delta/512,atol=1e-7)
new_uv=baseuv+offset
def sorted_uv(uv):
    return uv[np.lexsort((uv[:,1],uv[:,0]))]
assert np.allclose(sorted_uv(new_uv),sorted_uv(donor),atol=1e-7)
attrs=uv_part["attributes"]
attrs["TEXCOORD_0"]=pack.append_accessor(doc,buf,new_uv.tolist(),"f","VEC2",5126,34962)
pack.write_glb(doc,buf,new_glb)
for dst,origin in ((new_neutral,neutral),(new_peak,peak)):
    dst.write_text(json.dumps(sources[origin],ensure_ascii=False,separators=(",",":"))+"\n",encoding="utf-8")
def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()
record.write_text(json.dumps({"base_glb_sha256":sha(runtime),"runtime_sha256":sha(new_glb),"neutral_source_sha256":sha(new_neutral),
    "peak_source_sha256":sha(new_peak),"copied_atlas_faces":list(sources[neutral]["elements"][next(i for i,e in enumerate(sources[neutral]["elements"]) if e["name"]==piece)]["faces"]),
    "mesh":piece,"same_fabric_as":donor_name,"texture_delta_px":uv_delta.tolist(),"actual_GLTF_UV_offset":offset.tolist()},
    indent=2)+"\n",encoding="utf-8")

