
"""Measure the waist and hem profile from the final runtime in the same hips frame."""
from pathlib import Path
import hashlib
import json
import runpy
import sys

import numpy as np

repo,old,new,source0,source1,out=map(Path,sys.argv[1:])
lib=repo/"asset_records/models/3D-VMD-008_v01/runtime-attachment-v01"
fixture=runpy.run_path(str(lib/"equipment-follow/build-equipment-follow.py"))["fixture"]
rig=runpy.run_path(str(repo/"asset_records/models/3D-ENM-004_v01/appearance-v14-review/fit-coat-motion.py"))
pairs=tuple(f"{side} skirt panel {direction}" for side in ("front","back") for direction in "LR")
linked=tuple(f"outer skirt turn {side}" for side in "LR")
size={}
deep={}
for name,file,src in (("v29",old,source0),("v30",new,source1)):
    doc=json.loads(src.read_bytes())
    m=object.__new__(rig["Model"])
    m.doc,m.data=fixture.read_glb(file)
    m.nodes=m.doc["nodes"]
    m.ids={n["name"]:i for i,n in enumerate(m.nodes)}
    m.parents={j:i for i,n in enumerate(m.nodes) for j in n.get("children",[])}
    W=m.world(m.curves("Idle"),.25)
    H=W[m.ids["Hips"]]
    peak=m.world(m.curves("DeepBend"),.5)
    def position(n):
        node=m.nodes[m.ids[n]]
        p,=m.doc["meshes"][node["mesh"]]["primitives"]
        return p,m.acc(p["attributes"]["POSITION"])
    def hips_transform(n):
        return np.linalg.solve(H,W[m.ids[n]])

    span={}
    contours={}
    for n in (*pairs,*linked,"linen waist wrap"):
        p,v=position(n)
        M=hips_transform(n)
        pts=(v@M[:3,:3].T+M[:3,3])*16
        span[n]=[float(pts[:,0].min()),float(pts[:,0].max())]
        if n not in pairs:
            continue
        src_element=next(e for e in doc["elements"] if e["name"]==n)
        requested=np.array([src_element["vertices"][f"p0-3-{k}"] for k in range(7)])/16
        idx=np.argmin(np.linalg.norm(v[:,None]-requested,axis=-1),axis=0)
        assert np.allclose(v[idx],requested,atol=1e-7,rtol=0)
        y=pts[idx,1]
        contours[n]={"center_lower_hem_vertical_span_BB":float(np.ptp(y[:4])),
                    "outer_notch_height_vs_neighbors_BB":float(y[4]-(y[3]+y[5])/2)}
        if n.startswith("front "):
            p,=m.doc["meshes"][m.nodes[m.ids[n]]["mesh"]]["primitives"]
            A=peak[m.ids[n]]
            d=m.acc(p["targets"][0]["POSITION"])
            deep[name,n]=((v+d)@A[:3,:3].T+A[:3,3])*16
    skirt=max(span[n][1] for n in (*pairs,*linked))-min(span[n][0] for n in (*pairs,*linked))
    belt=span["linen waist wrap"][1]-span["linen waist wrap"][0]
    size[name]={"max_skirt_width_BB":skirt,"waist_wrap_width_BB":belt,"width_ratio":skirt/belt,"profiles":contours}
peak_delta={n:float(np.max(np.abs(deep["v29",n]-deep["v30",n]))) for n in pairs if n.startswith("front ")}
assert max(peak_delta.values())<2.e-5
out.write_text(json.dumps({"runtime_sha256":hashlib.sha256(new.read_bytes()).hexdigest(),
 "standing_pose":["Idle",.25],"relative_hips":size,"peak_front_mesh_world_xyz_max_delta_BB":peak_delta},
 indent=2)+"\n",encoding="utf-8")
