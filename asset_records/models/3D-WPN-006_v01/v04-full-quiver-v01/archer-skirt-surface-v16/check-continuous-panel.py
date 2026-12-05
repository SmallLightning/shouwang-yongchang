"""Compare the decoded morphing surface throughout the actual DeepBend curve."""
import hashlib
import json
from pathlib import Path
import runpy
import sys

import numpy as np

repo,folder,probe=map(Path,sys.argv[1:])
base=repo/"asset_records/models/3D-VMD-008_v01/runtime-attachment-v01"
h=runpy.run_path(str(repo/"asset_records/models/3D-ENM-004_v01/appearance-v14-review/fit-coat-motion.py"))
pack=runpy.run_path(str(base/"equipment-follow/build-equipment-follow.py"))["fixture"]
tests=runpy.run_path(str(base/"equipped-walk-v04/check-equipped-crossings.py"))
tests["positive_control"]()
hit=tests["overlaps"]
baseline=folder/"3D-SOL-001_v15_TAIL_DORA.glb"
runtime=probe/"3D-SOL-001_v16_PANEL_DORA.glb"
doc,binary=pack.read_glb(runtime)
old,original=pack.read_glb(baseline)
assert binary[:len(original)]==original
assert doc["nodes"]==old["nodes"]
assert doc["materials"]==old["materials"]
m=object.__new__(h["Model"])
m.doc,m.data=old,original
m.nodes=old["nodes"]
m.parents={child:i for i,item in enumerate(m.nodes) for child in item.get("children",[])}
m.ids={node["name"]:i for i,node in enumerate(m.nodes)}
track=m.curves("DeepBend")
name="front skirt panel R"
active=m.ids[name]
body=doc["meshes"][m.nodes[active]["mesh"]]["primitives"][0]
morph=h["accessor"](doc,binary,body["targets"][0]["POSITION"])
each=next(a for a in doc["animations"] if a["name"]=="DeepBend")
channel,=[c for c in each["channels"] if c["target"]["path"]=="weights"]
assert channel["target"]["node"]==active
sampler=each["samplers"][channel["sampler"]]
times=h["accessor"](doc,binary,sampler["input"]).ravel()
values=h["accessor"](doc,binary,sampler["output"]).ravel()
assert each["channels"][:-1]==next(a for a in old["animations"] if a["name"]=="DeepBend")["channels"]
target_names=(
    "upper trouser leg R","upper trouser leg L","outer trouser fold R","outer trouser fold L",
    "back skirt panel R","outer skirt turn R","front skirt panel L","short sash tab","tall sash tab",
    "front sash pocket fold","front sash pocket facing","v05 continuous crossbody hemp",
    "waist jacket","front waist fold","waist wrap upper edge","linen waist wrap","pelvic cloth")
names=(name,*target_names)
geo={}
for label in names:
    pm,=old["meshes"][m.nodes[m.ids[label]]["mesh"]]["primitives"]
    verts=m.acc(pm["attributes"]["POSITION"])
    faces=m.acc(pm["indices"]).astype(int).reshape(-1,3)
    geo[label]=(verts,faces)
verts,faces=geo[name]
source=json.loads((folder/"3D-SOL-001_v15_TAIL_EDITABLE.bbmodel").read_bytes())
info=next(e for e in source["elements"] if e["name"]==name)
roots=np.array([point for key,point in info["vertices"].items() if key.split("-")[1]=="0"])/16
target_doc=json.loads((probe/"3D-SOL-001_v16_PANEL_TARGET.bbmodel").read_bytes())
assert all(source[k]==target_doc[k] for k in source if k!="elements")
assert [a["name"] for a,b in zip(source["elements"],target_doc["elements"],strict=True) if a!=b]==[name]
target=next(e for e in target_doc["elements"] if e["name"]==name)
labels=list(info["vertices"])
source_points=np.asarray([info["vertices"][k] for k in labels])/16
target_points=np.asarray([target["vertices"][k] for k in labels])/16
nearest=np.argmin(np.linalg.norm(verts[:,None]-source_points,axis=2),axis=1)
assert np.allclose(source_points[nearest],verts,atol=1e-7)
assert np.allclose(target_points[nearest],verts+morph,atol=6e-8)
self_check=runpy.run_path(str(probe.parent/"quiver-profile-v06/check-ribbon-seams.py"))["self_check"]
self_hits=[]
mask=np.min(np.linalg.norm(verts[:,None]-roots,axis=2),axis=1)<1e-6
assert np.count_nonzero(mask)>0 and np.all(morph[mask]==0)
stats={label:{"v15":[],"probe":[]} for label in target_names}
volume_folds=[]
base_tris=verts[faces]
normal=np.cross(base_tris[:,1]-base_tris[:,0],base_tris[:,2]-base_tris[:,0])
min_ratio=10.
for j,t in enumerate(np.linspace(0,1,481)):
    pose=m.world(track,float(t))
    mats={label:pose[m.ids[label]] for label in names}
    def current(label, points):
        tr=mats[label]
        return points@tr[:3,:3].T+tr[:3,3]
    points=verts+morph*np.interp(t,times,values)
    check_tris=points[faces]
    qn=np.cross(check_tris[:,1]-check_tris[:,0],check_tris[:,2]-check_tris[:,0])
    ratio=np.einsum("ij,ij->i",qn,normal)/np.einsum("ij,ij->i",normal,normal)
    min_ratio=min(min_ratio,float(ratio.min()))
    if ratio.min()<=0:
        volume_folds.append(j)
    trouble=self_check(check_tris,hit)["unintended_transverse_pairs"]
    if trouble:
        self_hits.append({"phase_index":j,"triangle_pairs":trouble})
    prev=current(name,verts)[faces]
    new=current(name,points)[faces]
    for label in target_names:
        v,f=geo[label]
        collider=current(label,v)[f]
        for version,cloth in (("v15",prev),("probe",new)):
            crossings,_=hit(cloth,collider)
            if len(crossings):
                stats[label][version].append(j)
table={label:{**s,"new_indices":sorted(set(s["probe"])-set(s["v15"]))} for label,s in stats.items()}
report={"samples":481,"tested_peer_meshes":len(table),
    "locked_top_render_vertices":int(mask.sum()),"min_normal_projected_area_ratio":min_ratio,
    "face_reversal_phases":volume_folds,"self_crossing_phases":self_hits,"runtime_sha256":hashlib.sha256(runtime.read_bytes()).hexdigest(),"pairs":table}
for label,s in table.items():
    print(label,len(s["v15"]),len(s["probe"]),len(s["new_indices"]))
probe.joinpath("CONTINUOUS_PANEL_GEOMETRY.json").write_text(json.dumps(report,indent=2)+"\n",encoding="utf-8")

