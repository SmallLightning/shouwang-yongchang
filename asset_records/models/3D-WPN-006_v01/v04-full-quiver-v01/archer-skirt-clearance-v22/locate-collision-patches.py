"""Map known DeepBend hits back to native-authored fabric vertices."""
import json,runpy,sys
from pathlib import Path
import numpy as np
repo,glb,source,report=map(Path,sys.argv[1:])
paths=repo/"asset_records/models/3D-VMD-008_v01/runtime-attachment-v01"
h=runpy.run_path(str(repo/"asset_records/models/3D-ENM-004_v01/appearance-v14-review/fit-coat-motion.py"))
pack=runpy.run_path(str(paths/"equipment-follow/build-equipment-follow.py"))["fixture"]
tests=runpy.run_path(str(paths/"equipped-walk-v04/check-equipped-crossings.py"))
m=object.__new__(h["Model"])
m.doc,m.data=pack.read_glb(glb)
m.nodes=m.doc["nodes"]
m.ids={n["name"]:i for i,n in enumerate(m.nodes)}
m.parents={c:i for i,n in enumerate(m.nodes) for c in n.get("children",[])}
track=m.curves("DeepBend")
names=("front skirt panel R","dark wrist guard R","short sash tab","tall sash tab")
source=json.loads(source.read_bytes())
vtx_names={}
points={}
for name in names:
    n=m.nodes[m.ids[name]]
    p,=m.doc["meshes"][n["mesh"]]["primitives"]
    base=m.acc(p["attributes"]["POSITION"])
    delta=m.acc(p["targets"][0]["POSITION"]) if p.get("targets") else np.zeros_like(base)
    indices=m.acc(p["indices"]).astype(int).reshape(-1,3)
    points[name]=(base,delta,indices)
    if name=="dark wrist guard R":
        continue
    e=next(x for x in source["elements"] if x["name"]==name)
    keys=list(e["vertices"])
    target=np.array([e["vertices"][key] for key in keys])/16
    match=np.argmin(np.linalg.norm(base[:,None]-target,axis=2),axis=1)
    assert np.allclose(target[match],base,atol=1e-7)
    vtx_names[name]=[keys[i] for i in match]
out={}
panel=names[0]
for i in (0,4,8,24,216,222,230,240,250,258,264,456,472,480):
 t=i/480
 w=m.world(track,t)
 actual={}
 for name,(verts,delta,indices) in points.items():
    mat=w[m.ids[name]]
    pose=verts+delta*2*min(t,1-t)
    actual[name]=(pose@mat[:3,:3].T+mat[:3,3])[indices]
 for coll in names[1:]:
    hits,_=tests["overlaps"](actual[panel],actual[coll])
    if len(hits):
        j=sorted({vtx_names[panel][ix] for face in points[panel][2][hits[:,0]] for ix in face})
        k=sorted({vtx_names[coll][ix] for face in points[coll][2][hits[:,1]] for ix in face}) if coll in vtx_names else []
        print(i,coll,len(hits),j,k)
        out[f"{i}/{coll}"]={"panel_vertices":j,"counterpart_vertices":k,"triangle_face_pairs":hits.tolist()}
report.write_text(json.dumps(out,indent=2)+"\n",encoding="utf-8")

