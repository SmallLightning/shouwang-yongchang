
"""Check the closed layered sash from the exported production GLB."""
from collections import Counter
import hashlib
import json
from pathlib import Path
import runpy
import sys

import numpy as np

repo, glb, report=map(Path,sys.argv[1:])
base=repo/"asset_records/models/3D-VMD-008_v01/runtime-attachment-v01"
fixture=runpy.run_path(str(base/"equipment-follow/build-equipment-follow.py"))["fixture"]
access=runpy.run_path(str(repo/"asset_records/models/3D-ENM-004_v01/appearance-v14-review/fit-coat-motion.py"))["accessor"]
doc, raw=fixture.read_glb(glb)
node=next(row for row in doc["nodes"] if row["name"]=="linen waist wrap")
mesh,=doc["meshes"][node["mesh"]]["primitives"]
vertices=access(doc,raw,mesh["attributes"]["POSITION"]).astype(float)
faces=access(doc,raw,mesh["indices"]).astype(int).reshape(-1,3)
welded, mapping=np.unique(np.round(vertices,9),axis=0,return_inverse=True)
triangles=mapping[faces]
edges=Counter((a,b) for tri in triangles for a,b in zip(tri,np.roll(tri,-1),strict=True))
assert all(count==1 and edges[b,a]==1 for (a,b),count in edges.items())
a,b,c=(welded[triangles[:,i]] for i in range(3))
area=np.linalg.norm(np.cross(b-a,c-a),axis=1)
volume=np.einsum("ij,ij->i",a,np.cross(b,c)).sum()/6
assert np.min(area)>0 and volume>0
assert len(welded)-len(edges)//2+len(triangles)==2
report.write_text(json.dumps({"runtime_sha256":hashlib.sha256(glb.read_bytes()).hexdigest(),
  "mesh":node["name"],"welded_vertices":len(welded),"shared_boundary_edges":len(edges)//2,
  "triangles":len(triangles),"oriented_volume_model_units":float(volume),
  "min_triangle_area_model_units":float(np.min(area)/2),"euler_characteristic":2},
  indent=2)+"\n",encoding="utf-8")
