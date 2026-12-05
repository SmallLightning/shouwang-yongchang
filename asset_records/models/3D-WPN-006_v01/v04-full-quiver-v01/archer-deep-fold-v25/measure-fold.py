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
        x=np.array([[e["vertices"][f"p0-{row}-{col}"] for col in range(5)] for row in (2,3)])/16
        index=np.argmin(np.linalg.norm(x.reshape(-1,1,3)-p0,axis=-1),axis=1)
        assert np.allclose(p0[index],x.reshape(-1,3),atol=1e-7)
        w=np.linalg.solve(H,W[node])
        actual=((p0[index]+d[index])@w[:3,:3].T+ w[:3,3]).reshape(2,5,3)*16
        y0,y1=actual.mean(axis=1)
        v=y1-y0
        entry=result.setdefault(n,{})
        entry["v24" if file==old else "v25"]={"inclination_from_horizontal_deg":float(np.degrees(np.arctan2(-v[1],-v[2]))),
               "hem_mean_height_hips_BB":float(y1[1]),"mean_segment_vector_hips_BB":v.tolist()}
for n,values in result.items():
    a,b=values["v24"],values["v25"]
    values["hem_lowered_BB"]=a["hem_mean_height_hips_BB"]-b["hem_mean_height_hips_BB"]
    values["angle_change_deg"]=b["inclination_from_horizontal_deg"]-a["inclination_from_horizontal_deg"]
    print(n,values,flush=True)
f.write_text(json.dumps({"runtime_sha256":hashlib.sha256(new.read_bytes()).hexdigest(),"clip":"DeepBend","seconds":.5,
 "measurement":"Average vector from rows 2 to 3 over outer-surface columns 0..4, projected to the local hips YZ plane.",
 "panels":result},indent=2)+"\n",encoding="utf-8")

