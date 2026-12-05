
"""Fit a straighter lower hem and visible side notch in the runtime's coordinate units."""
from collections import Counter
import hashlib
import json
from pathlib import Path
import runpy
import sys

import numpy as np

repo=Path(sys.argv[3])
lib=repo/"asset_records/models/3D-VMD-008_v01/runtime-attachment-v01"
fixture=runpy.run_path(str(lib/"equipment-follow/build-equipment-follow.py"))["fixture"]
rig=runpy.run_path(str(repo/"asset_records/models/3D-ENM-004_v01/appearance-v14-review/fit-coat-motion.py"))
check=runpy.run_path(str(lib/"equipped-walk-v04/check-equipped-crossings.py"))
hit=check["overlaps"]
check["positive_control"]()

source_file,actual=map(Path,sys.argv[1:3])
seam=runpy.run_path(str(repo/"asset_records/models/3D-WPN-006_v01/v04-full-quiver-v01/quiver-profile-v06/check-ribbon-seams.py"))
doc,raw=fixture.read_glb(actual)
access=rig["accessor"]
n="front skirt panel L"
node=next(r for r in doc["nodes"] if r["name"]==n)
p,=doc["meshes"][node["mesh"]]["primitives"]
a=access(doc,raw,p["attributes"]["POSITION"])
idx=access(doc,raw,p["indices"]).astype(int).reshape(-1,3)
element=next(e for e in json.loads(source_file.read_bytes())["elements"] if e["name"]==n)
keys=tuple(element["vertices"])
src=np.array([element["vertices"][key] for key in keys])/16
match=np.argmin(np.linalg.norm(a[:,None]-src[None],axis=-1),axis=1)
assert np.allclose(a,src[match],atol=1e-7,rtol=0)
dist=access(doc,raw,p["targets"][0]["POSITION"])

import copy
fit=Path(sys.argv[4])
dest=Path(sys.argv[5])
data=json.loads(fit.read_bytes())
candidates={
 "inner_upper_and_lower":{"p1-2-3":.8,"p1-2-4":.9,"p1-3-3":1.,"p1-3-4":1.},
 "inner_seam_taper":{"p1-2-2":.25,"p1-2-3":.7,"p1-2-4":1.,"p1-2-5":.25,
                     "p1-3-2":.25,"p1-3-3":1.,"p1-3-4":1.,"p1-3-5":.25},
}
old_peak=a+dist
# Test low morph weights at high resolution because the original crossing disappears by w=.12.
weights=np.concatenate([np.linspace(0,.17,45),np.linspace(.18,1.,24)])
solution=[]
for name,mapping in candidates.items():
    field=np.array([mapping.get(k,0.) for k in keys])
    for size in (.044,.064,.082,.103,.128,.16,.20,.24,.29):
        v=a.copy()
        v[:,2]+=np.asarray((field[match]*size)/16,dtype=np.float32)
        new_delta=old_peak-v
        if any(seam["self_check"]((v+w*new_delta)[idx],hit)["unintended_transverse_pairs"] for w in weights):
            continue
        solution.append((float(np.linalg.norm(field*size)),name,size,mapping))
        break
if not solution:
    raise SystemExit("No inner-surface treatment clears the fold")
_,name,size,mapping=min(solution,key=lambda x:x[0])
for key,factor in mapping.items():
    edits=data["neutral_delta_BB"][n].setdefault(key,[0.,0.,0.])
    edits[2]+=size*factor
data["left_front_inner_surface_refinement"]={"initial_runtime_sha256":hashlib.sha256(actual.read_bytes()).hexdigest(),
 "recipe":name,"maximum_inward_offset_BB":size,"inner_vertices_weight":mapping,"morph_weights_tested":weights.tolist()}
dest.write_text(json.dumps(data,indent=2)+"\n",encoding="utf-8")
print(name,size,flush=True)
