
"""Measure the runtime clearance of lateral sash placement trials."""
from collections import Counter
import hashlib
import json
from pathlib import Path
import runpy
import sys

import numpy as np

repo, runtime, record=map(Path,sys.argv[1:4])
base=repo/"asset_records/models/3D-VMD-008_v01/runtime-attachment-v01"
fixture=runpy.run_path(str(base/"equipment-follow/build-equipment-follow.py"))["fixture"]
rig=runpy.run_path(str(repo/"asset_records/models/3D-ENM-004_v01/appearance-v14-review/fit-coat-motion.py"))
test=runpy.run_path(str(base/"equipped-walk-v04/check-equipped-crossings.py"))
hit=test["overlaps"]
test["positive_control"]()
m=object.__new__(rig["Model"])
m.doc,m.data=fixture.read_glb(runtime)
m.nodes=m.doc["nodes"]
m.ids={n["name"]:i for i,n in enumerate(m.nodes)}
m.parents={j:i for i,n in enumerate(m.nodes) for j in n.get("children",[])}
members=("front fabric knot","short sash tab","tall sash tab")
controls=("short sash follow","tall sash follow")
parent=m.parents[m.ids[members[0]]]
assert all(m.parents[m.ids[g]]==parent for g in controls)
nearby={"linen waist wrap","waist wrap upper edge","waist jacket","front waist fold","pelvic cloth",
 "front sash pocket fold","front sash pocket facing","v05 continuous crossbody hemp","bow_grip","bow_stepped_body","bow_visual_string"}
for side in ("L","R"):
    nearby.update(f"{mesh} {side}" for mesh in ("front skirt panel","back skirt panel","outer skirt turn",
      "upper trouser leg","outer trouser fold","lower leg","dark wrist guard","bare forearm"))
all_names=(*members,*sorted(nearby))
def triangles(name):
    node=m.nodes[m.ids[name]]
    mesh,=m.doc["meshes"][node["mesh"]]["primitives"]
    idx=m.acc(mesh["indices"]).astype(int).reshape(-1,3)
    points=m.acc(mesh["attributes"]["POSITION"])[idx]
    if mesh.get("targets"):
        target,=mesh["targets"]
        return points,m.acc(target["POSITION"])[idx]
    return points,np.zeros_like(points)
meshes={name:triangles(name) for name in all_names}
cache=[]
dense="--dense" in sys.argv
sample=range(481) if dense else (0,31,62,96,132,167,195,214,228,234,238,240,242,246,252,266,285,313,347,381,414,448,480)
for act in m.doc["animations"]:
    clip=act["name"]
    curve=m.curves(clip)
    for i in sample:
        t=i/480
        w=m.world(curve,t)
        s=np.float64(2*min(t,1-t) if clip=="DeepBend" else 0)
        local={}
        for n,(p,target) in meshes.items():
            W=w[m.ids[n]]
            q=(p+s*target)@W[:3,:3].T+W[:3,3]
            local[n]=(q,q.min(axis=(0,1)),q.max(axis=(0,1)))
        cache.append((clip,i,w[parent][:3,:3],local))
baseline={}

def compare(dx,dy,dz,save=False):
    counts=Counter()
    added=Counter()
    lost=Counter()
    for clip,i,direction,parts in cache:
        push=direction@np.array([dx,dy,dz])/16
        for member in members:
            old,L,H=parts[member]
            a,L,H=old+push,L+push,H+push
            for n in nearby:
                b,p,q=parts[n]
                present=False if (q<L).any() or (p>H).any() else bool(len(hit(a,b)[0]))
                key=clip,i,member,n
                if save: baseline[key]=present
                else:
                    if present: counts[clip,member,n]+=1
                    if present and not baseline[key]: added[clip,member,n]+=1
                    if not present and baseline[key]: lost[clip,member,n]+=1
    return counts,added,lost
compare(0,0,0,save=True)
shifts=[tuple(float(v) for v in arg.split(",")) for arg in sys.argv[4:] if "," in arg]
rows=[]
for shift in shifts:
    contacts,extras,losses=compare(*shift)
    joined=sum(v for (_,member,peer),v in losses.items() if member==members[0] and peer=="linen waist wrap")
    severe=sum(v for (_,member,peer),v in extras.items() if not peer.startswith(("front skirt panel","back skirt panel")))
    row={"delta_BB":shift,"lost_knot_belt_contacts":joined,"new_non_skirt_contacts":severe,
         "new":[[*k,v] for k,v in sorted(extras.items())],"lost":[[*k,v] for k,v in sorted(losses.items())],
         "contacts":[[*k,v] for k,v in sorted(contacts.items())]}
    rows.append(row)
    print(shift,"lost knot attachment",joined,"new non-skirt",severe,"new",row["new"],flush=True)
record.write_text(json.dumps({"reference_sha256":hashlib.sha256(runtime.read_bytes()).hexdigest(),
 "samples_per_clip":list(sample),"trials":rows},indent=2)+"\n",encoding="utf-8")
