"""Assemble the four verified native inputs into the game's glTF shape tracks."""
import hashlib
import json
from pathlib import Path
import runpy
import sys

import numpy as np

repo,neutral,peak,reference,dest,report=map(Path,sys.argv[1:])
base=repo/"asset_records/models/3D-VMD-008_v01/runtime-attachment-v01"
pack=runpy.run_path(str(base/"equipment-follow/build-equipment-follow.py"))["fixture"]
h=runpy.run_path(str(repo/"asset_records/models/3D-ENM-004_v01/appearance-v14-review/fit-coat-motion.py"))
access=h["accessor"]
doc,buf=pack.read_glb(neutral)
other,other_data=pack.read_glb(peak)
old,old_data=pack.read_glb(reference)
assert doc["nodes"]==other["nodes"]
assert len(doc["meshes"])==len(other["meshes"])==120

def tracks(d,a):
    active=next(x for x in d["animations"] if x["name"]==a)
    return {
        (d["nodes"][c["target"]["node"]]["name"],c["target"]["path"]):active["samplers"][c["sampler"]]
        for c in active["channels"]
    }

for clip in [x["name"] for x in doc["animations"]]:
    left,right=tracks(doc,clip),tracks(other,clip)
    assert left.keys()==right.keys()
    assert all(all(np.array_equal(access(doc,buf,left[n][k]),access(other,other_data,right[n][k])) for k in ("input","output"))
               for n in left)
reference_tracks=tracks(old,"DeepBend")
reference_weights=next(s for (_,kind),s in reference_tracks.items() if kind=="weights")
times=access(old,old_data,reference_weights["input"])
values=access(old,old_data,reference_weights["output"])
assert np.allclose(times.ravel(),[0,.5,1]) and np.allclose(values.ravel(),[0,1,0])
duration=pack.append_accessor(doc,buf,times.tolist(),"f","SCALAR",5126,with_bounds=True)
weights=pack.append_accessor(doc,buf,values.tolist(),"f","SCALAR",5126)
clip=next(x for x in doc["animations"] if x["name"]=="DeepBend")
labels=[]
for index,node in enumerate(doc["nodes"]):
    if "mesh" not in node:
        continue
    name=node["name"]
    a=doc["meshes"][node["mesh"]]
    b=other["meshes"][node["mesh"]]
    p,=a["primitives"]
    q,=b["primitives"]
    assert np.array_equal(access(doc,buf,p["indices"]),access(other,other_data,q["indices"]))
    assert p["attributes"].keys()==q["attributes"].keys()
    original={k:access(doc,buf,n) for k,n in p["attributes"].items()}
    target={k:access(other,other_data,n) for k,n in q["attributes"].items()}
    assert all(np.array_equal(original[k],target[k]) for k in original if k not in {"POSITION","NORMAL"})
    if np.array_equal(original["POSITION"],target["POSITION"]):
        assert np.allclose(original["NORMAL"],target["NORMAL"],atol=1e-7)
        continue
    assert name in ("front skirt panel L","front skirt panel R","short sash tab","tall sash tab")
    assert not p.get("targets")
    labels.append(name)
    d=target["POSITION"]-original["POSITION"]
    n=target["NORMAL"]-original["NORMAL"]
    p["targets"]=[{"POSITION":pack.append_accessor(doc,buf,d.tolist(),"f","VEC3",5126,34962,True),
                   "NORMAL":pack.append_accessor(doc,buf,n.tolist(),"f","VEC3",5126,34962)}]
    a["weights"]=[0]
    clip["channels"].append({"sampler":len(clip["samplers"]),"target":{"node":index,"path":"weights"}})
    clip["samplers"].append({"input":duration,"output":weights,"interpolation":"LINEAR"})
assert set(labels)=={"front skirt panel L","front skirt panel R","short sash tab","tall sash tab"}
doc["asset"]["generator"]="Blockbench 5.2.2 native endpoints with four glTF shape channels"
pack.write_glb(doc,buf,dest)
def sha(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()
data={"native_neutral_sha256":sha(neutral),"native_peak_sha256":sha(peak),"baseline_sha256":sha(reference),
     "paired_runtime_sha256":sha(dest),"native_mesh_count":len(doc["meshes"]),"clip":"DeepBend","target_nodes":labels,
     "added_weight_keys":[[0,0],[.5,1],[1,0]],"retained_native_original_tracks":sum(len(c["channels"]) for c in doc["animations"])-len(labels)}
report.write_text(json.dumps(data,indent=2)+"\n",encoding="utf-8")


