"""Locate residual crossings under the exact v15 animated geometry."""
import json
from pathlib import Path
import runpy
import sys
from collections import Counter

import numpy as np

repo,out=map(Path,sys.argv[1:])
base=repo/"asset_records/models/3D-VMD-008_v01/runtime-attachment-v01"
h=runpy.run_path(str(repo/"asset_records/models/3D-ENM-004_v01/appearance-v14-review/fit-coat-motion.py"))
pack=runpy.run_path(str(base/"equipment-follow/build-equipment-follow.py"))["fixture"]
hit=runpy.run_path(str(base/"equipped-walk-v04/check-equipped-crossings.py"))["overlaps"]
m=object.__new__(h["Model"])
m.doc,m.data=pack.read_glb(out/"3D-SOL-001_v15_TAIL_DORA.glb")
m.nodes=m.doc["nodes"]
m.parents={child:i for i,item in enumerate(m.nodes) for child in item.get("children",[])}
m.ids={node["name"]:i for i,node in enumerate(m.nodes)}
track=m.curves("DeepBend")
sources=("short sash tab","front skirt panel R","front skirt panel L")
pairs=[(sources[0],sources[1]),(sources[0],"front fabric knot"),(sources[0],"tall sash tab"),
       (sources[1],"upper trouser leg R"),(sources[1],"outer trouser fold R"),
       (sources[1],"front sash pocket fold"),(sources[1],"v05 continuous crossbody hemp"),
       (sources[2],"upper trouser leg L")]
def triangles(name):
    pieces=[]
    n=m.nodes[m.ids[name]]
    for p in m.doc["meshes"][n["mesh"]]["primitives"]:
        points=m.acc(p["attributes"]["POSITION"])
        faces=m.acc(p["indices"]).astype(int).reshape(-1,3)
        pieces.append(points[faces])
    return np.concatenate(pieces)

points={n:triangles(n) for pair in pairs for n in pair}
facets={n:np.round((tri.mean(axis=1)*16)[:,1],2) for n,tri in points.items()}
events={k:{"phase_indices":[],"local_y_BB_centroid_triangle_hits":Counter(),"peak_pose_local_y_BB":[]}
        for k in pairs}
for j,t in enumerate(np.linspace(0,1,481)):
    world=m.world(track,float(t))
    poses={}
    for n,data in points.items():
        mat=world[m.ids[n]]
        poses[n]=data@mat[:3,:3].T+mat[:3,3]
    for key in pairs:
        a,b=key
        intersections,_=hit(poses[a],poses[b])
        if len(intersections):
            entry=events[key]
            entry["phase_indices"].append(j)
            bounds=np.unique(facets[a][intersections[:,0]])
            entry["local_y_BB_centroid_triangle_hits"].update(str(float(p)) for p in bounds)
            if j==240:
                entry["peak_pose_local_y_BB"]=bounds.tolist()
result={}
for key,item in events.items():
    name=" | ".join(key)
    result[name]=item
    i=item["phase_indices"]
    print(name,len(i), (i[0],i[-1]) if i else None, item["peak_pose_local_y_BB"],flush=True)
for src in sources:
    i=m.ids[src]
    ancestry=[src]
    while i in m.parents:
        i=m.parents[i]
        ancestry.append(m.nodes[i]["name"])
    print(src," / ".join(ancestry))
out.joinpath("TAIL_AND_SKIRT_CONTACTS.json").write_text(json.dumps({"samples":481,"events":result},indent=2)+"\n",encoding="utf-8")

