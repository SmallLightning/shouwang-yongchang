
"""Find a local eyelid bevel that preserves the archer's existing equipment clearance."""
from pathlib import Path
import hashlib
import json
import runpy
import sys

import numpy as np

repo,old,candidate,source,result=map(Path,sys.argv[1:])
root=repo/"asset_records/models/3D-VMD-008_v01/runtime-attachment-v01"
tools=runpy.run_path(str(root/"equipment-follow/build-equipment-follow.py"))["fixture"]
rig=runpy.run_path(str(repo/"asset_records/models/3D-ENM-004_v01/appearance-v14-review/fit-coat-motion.py"))
hit=runpy.run_path(str(root/"equipped-walk-v04/check-equipped-crossings.py"))["overlaps"]
name="eye white L"
bow="bow_stepped_body"
def read(file):
    m=object.__new__(rig["Model"])
    m.doc,m.data=tools.read_glb(file)
    m.nodes=m.doc["nodes"]
    m.ids={n["name"]:i for i,n in enumerate(m.nodes)}
    m.parents={j:i for i,n in enumerate(m.nodes) for j in n.get("children",[])}
    return m
former,trial=map(read,(old,candidate))
def points(m,n):
    primitive,=m.doc["meshes"][m.nodes[m.ids[n]]["mesh"]]["primitives"]
    return m.acc(primitive["attributes"]["POSITION"]),m.acc(primitive["indices"]).astype(int).reshape(-1,3)

source_data=json.loads(source.read_bytes())
elements={e["name"]:e for e in source_data["elements"]}
e=elements[name]
keys=tuple(e["vertices"])
src=np.array([e["vertices"][k] for k in keys])
xyz,F=points(trial,name)
mapping=np.argmin(np.linalg.norm(xyz[:,None]-src[None]/16,axis=-1),axis=1)
assert np.allclose(xyz,src[mapping]/16,atol=1e-7,rtol=0)
def local_delta(part,y,z):
    v=np.array(list(part["vertices"].values()))
    w=np.clip((v[:,1]+part["origin"][1]-29.335)/.126,0,1)
    fronts=v[:,2]+part["origin"][2] < -3.24
    delta=np.zeros_like(v)
    delta[:,1]=-y*w
    delta[:,2]=z*w*fronts
    return delta
loops={}
baseline=set()
initial=set()
for m,n in ((former,baseline),(trial,initial)):
    eye,tri=points(m,name)
    accessory,faces=points(m,bow)
    curves=m.curves("CrossArms")
    for i,t in enumerate(np.linspace(0,1,481)):
        W=m.world(curves,float(t))
        N,B=W[m.ids[name]],W[m.ids[bow]]
        b=(accessory@B[:3,:3].T+B[:3,3])[faces]
        a=(eye@N[:3,:3].T+N[:3,3])[tri]
        if len(hit(a,b)[0]):
            n.add(i)
        if m is trial:
            loops[i]=N,b
assert initial-baseline=={228,252},(initial,baseline)
def new_times(y,z):
    edits=np.asarray((src+local_delta(e,y,z))/16,dtype=np.float32)[mapping]
    hits=set()
    for i,(M,b) in loops.items():
        a=(edits@M[:3,:3].T+M[:3,3])[F]
        if len(hit(a,b)[0]):
            hits.add(i)
    return hits
choices=[]
for down in (0,.026,.042,.056,.074,.091):
    for inward in (0,.02,.035,.052,.073,.094,.119):
        actual=new_times(down,inward)
        if not actual-baseline:
            choices.append((np.hypot(down,inward),down,inward,actual))
if not choices:
    raise SystemExit("The upper eyelid trials do not clear both new contacts")
_,dy,dz,phase=min(choices,key=lambda x:x[0])
edits={}
for q in ("eye white L","eye white R"):
    el=elements[q]
    pattern=local_delta(el,dy,dz)
    edits[q]={k:v.tolist() for k,v in zip(el["vertices"],pattern,strict=True) if any(v)}
result.write_text(json.dumps({"reference_runtime_sha256":hashlib.sha256(old.read_bytes()).hexdigest(),
 "first_eye_candidate_sha256":hashlib.sha256(candidate.read_bytes()).hexdigest(),
 "bow_crossarms_reference_frames":sorted(baseline),"bow_crossarms_candidate_frames":sorted(initial),
 "bow_crossarms_proposed_frames":sorted(phase),"upper_rim_down_BB":dy,"upper_rim_inset_BB":dz,
 "vertex_delta_BB":edits},indent=2)+"\n",encoding="utf-8")
print(dy,dz,sorted(phase),flush=True)
