"""Close the conspicuous standing center gap without reshaping the side openings."""
import hashlib
import json
from pathlib import Path
import runpy
import sys

import numpy as np

repo, bbg, source, neutral, glb, report=map(Path,sys.argv[1:7])
amount=float(sys.argv[7])
depth=json.loads(Path(sys.argv[8]).read_bytes()) if len(sys.argv)>8 else None
p=repo/"asset_records/models/3D-VMD-008_v01/runtime-attachment-v01"
pack=runpy.run_path(str(p/"equipment-follow/build-equipment-follow.py"))["fixture"]
h=runpy.run_path(str(repo/"asset_records/models/3D-ENM-004_v01/appearance-v14-review/fit-coat-motion.py"))
m=object.__new__(h["Model"])
m.doc,m.data=pack.read_glb(bbg)
m.nodes=m.doc["nodes"]
m.ids={n["name"]:i for i,n in enumerate(m.nodes)}
m.parents={j:i for i,n in enumerate(m.nodes) for j in n.get("children",[])}
rest=m.world({},0)
pose=m.world(m.curves("Idle"),.27)
body=rest[m.ids["Hips"]]
reference={}
src=json.loads(source.read_bytes())
for side in "LR":
    name=f"front skirt panel {side}"
    e=next(p for p in src["elements"] if p["name"]==name)
    index=m.ids[name]
    rot=np.linalg.solve(body,rest[index])[:3,:3]
    sign=1. if side=="R" else -1.
    mesh=m.doc["meshes"][m.nodes[index]["mesh"]]
    prim,=mesh["primitives"]
    points=m.acc(prim["attributes"]["POSITION"])
    faces=m.acc(prim["indices"]).astype(int).reshape(-1,3)
    keys=list(e["vertices"])
    values=np.array(list(e["vertices"].values()))/16
    names=np.array([[int(k) for k in key[1:].split("-")] for key in keys])
    match=np.argmin(np.linalg.norm(points[:,None]-values,axis=2),axis=1)
    assert np.allclose(values[match],points,atol=1e-7)
    _,ring,col=names.T
    row_factor=np.array([0,.60,.88,1.])
    col_factor=np.array([1.,.23,0,0,0,0,0])
    delta=(np.array([-sign*amount,0,0])@rot)*row_factor[ring,None]*col_factor[col,None]
    if depth is not None and side=="R":
        correction=np.array([0.,0.,depth["selected_depth_BB"]])@rot
        delta+=correction*np.array(depth["right_depth_rows"])[ring,None]*np.array(depth["depth_cols"])[col,None]
    edited=np.round(values*16+delta,8)
    xyz=points+delta[match]/16
    tri=xyz[faces]
    normals_raw=np.cross(tri[:,1]-tri[:,0],tri[:,2]-tri[:,0])
    lens=np.linalg.norm(normals_raw,axis=1)
    assert np.min(lens)>1e-8
    normals=np.empty_like(points)
    normals[faces.ravel()]=np.repeat(normals_raw/lens[:,None],3,axis=0)
    prim["attributes"]["POSITION"]=pack.append_accessor(m.doc,m.data,xyz.tolist(),"f","VEC3",5126,34962,True)
    prim["attributes"]["NORMAL"]=pack.append_accessor(m.doc,m.data,normals.tolist(),"f","VEC3",5126,34962)
    e["vertices"]={k:v for k,v in zip(keys,edited.tolist(),strict=True)}
    i=keys.index("p0-3-0")
    relative=np.linalg.solve(pose[m.ids["Hips"]],pose[index])
    before,after=(p@relative[:3,:3].T+relative[:3,3]*16 for p in (values[i]*16,edited[i]))
    reference[name]={"hem_center_edge_before_BB_in_hips":before.tolist(),"hem_center_edge_after_BB_in_hips":after.tolist(),
        "moved_source_vertices":int(np.count_nonzero(np.linalg.norm(delta,axis=1))),"unchanged_side_columns":[2,3,4,5,6]}
m.doc["asset"]["generator"]="v18 center closure Render mesh regenerated from Blockbench neutral source"
pack.write_glb(m.doc,m.data,glb)
neutral.write_text(json.dumps(src,ensure_ascii=False,separators=(",",":"))+"\n",encoding="utf-8")
report.write_text(json.dumps({"center_adjustment_BB":amount,"inner_right_sash_depth":depth,"pose_for_dimensions":"Idle .27 seconds",
     "controls":reference,"original_runtime_sha256":hashlib.sha256(bbg.read_bytes()).hexdigest()},indent=2)+"\n",encoding="utf-8")

