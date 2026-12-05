"""Measure the actual native-derived hem directions in the animated hips basis."""
import hashlib,json,runpy,sys
from pathlib import Path
import numpy as np

repo,old,new,neutral,f=map(Path,sys.argv[1:])
r=repo/"asset_records/models/3D-VMD-008_v01/runtime-attachment-v01"
api=runpy.run_path(str(r/"equipment-follow/build-equipment-follow.py"))["fixture"]
h=runpy.run_path(str(repo/"asset_records/models/3D-ENM-004_v01/appearance-v14-review/fit-coat-motion.py"))
source=json.loads(neutral.read_bytes())
result={}
for file in (old,new):
    m=object.__new__(h["Model"])
    m.doc,m.data=api.read_glb(file)
    m.nodes=m.doc["nodes"]
    m.ids={n["name"]:i for i,n in enumerate(m.nodes)}
    m.parents={j:i for i,n in enumerate(m.nodes) for j in n.get("children",[])}
    W=m.world(m.curves("DeepBend"),.5)
    H=W[m.ids["Hips"]]
    for side in "LR":
        n="front skirt panel "+side
        node=m.ids[n]
        e=next(k for k in source["elements"] if k["name"]==n)
        p,=m.doc["meshes"][m.nodes[node]["mesh"]]["primitives"]
        p0=m.acc(p["attributes"]["POSITION"])
        d=m.acc(p["targets"][0]["POSITION"])
        x=np.array([[e["vertices"][f"p0-{row}-{col}"] for col in range(1,5)] for row in (0,1,2,3)])/16
        index=np.argmin(np.linalg.norm(x.reshape(-1,1,3)-p0,axis=-1),axis=1)
        assert np.allclose(p0[index],x.reshape(-1,3),atol=1e-7)
        w=np.linalg.solve(H,W[node])
        actual=((p0[index]+d[index])@w[:3,:3].T+ w[:3,3]).reshape(4,4,3)*16
        centers=actual.mean(axis=1)
        vectors=np.diff(centers,axis=0)
        angles=np.degrees(np.arctan2(-vectors[:,1],-vectors[:,2]))
        entry=result.setdefault(n,{})
        entry["v25" if file==old else "v26"]={"segment_angle_deg":angles.tolist(),"row_centers_BB":centers.tolist()}
for n,values in result.items():
    a,b=values["v25"],values["v26"]
    values["hem_lowered_BB"]=a["row_centers_BB"][3][1]-b["row_centers_BB"][3][1]
    values["angle_change_deg"]=(np.asarray(b["segment_angle_deg"])-a["segment_angle_deg"]).tolist()
    print(n,values,flush=True)
f.write_text(json.dumps({"runtime_sha256":hashlib.sha256(new.read_bytes()).hexdigest(),"clip":"DeepBend","seconds":.5,
 "measurement":"Adjacent row center vectors, averaged over outer-surface columns 1 through 4 in the hips Y/Z plane.",
 "panels":result},indent=2)+"\n",encoding="utf-8")
