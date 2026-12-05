"""Find a continuous hem and bevel that retain a visibly open side cut."""
from itertools import product
import json
from pathlib import Path
import runpy
import sys

import numpy as np

repo, runtime, neutral, peak, seam_checker, report=map(Path,sys.argv[1:])
p=repo/"asset_records/models/3D-VMD-008_v01/runtime-attachment-v01"
pack=runpy.run_path(str(p/"equipment-follow/build-equipment-follow.py"))["fixture"]
h=runpy.run_path(str(repo/"asset_records/models/3D-ENM-004_v01/appearance-v14-review/fit-coat-motion.py"))
hit=runpy.run_path(str(p/"equipped-walk-v04/check-equipped-crossings.py"))["overlaps"]
self_check=runpy.run_path(str(seam_checker))["self_check"]
m=object.__new__(h["Model"])
m.doc,m.data=pack.read_glb(runtime)
m.nodes=m.doc["nodes"]
m.ids={n["name"]:i for i,n in enumerate(m.nodes)}
m.parents={j:i for i,n in enumerate(m.nodes) for j in n.get("children",[])}
r=m.world({},0)
actor=r[m.ids["Hips"]]
base={e["name"]:e for e in json.loads(neutral.read_bytes())["elements"]}
target={e["name"]:e for e in json.loads(peak.read_bytes())["elements"]}
templates={}
for side in "LR":
    s=-1 if side=="L" else 1
    for part in ("front skirt panel","back skirt panel"):
        label=f"{part} {side}"
        n=m.ids[label]
        transform=np.linalg.solve(actor,r[n])[:3,:3]
        keys=list(base[label]["vertices"])
        starts=np.array([base[label]["vertices"][i] for i in keys])
        endpoints=np.array([target[label]["vertices"][i] for i in keys])
        indices=np.array([[int(y) for y in k[1:].split("-")] for k in keys])
        prim,=m.doc["meshes"][m.nodes[n]["mesh"]]["primitives"]
        P=m.acc(prim["attributes"]["POSITION"])*16
        F=m.acc(prim["indices"]).astype(int).reshape(-1,3)
        near=np.argmin(np.linalg.norm(P[:,None]-starts,axis=2),axis=1)
        assert np.allclose(P,starts[near],atol=1e-5)
        phase=[P+(endpoints-starts)[near]*f for f in (0,.25,.5,.75,1)] if part.startswith("front") else [P]
        z=1 if part.startswith("back") else -1
        templates[label]=(s,z,transform,indices[near,1],indices[near,2],F,phase)

def examine(label,candidate):
    s,z,rot,rows,cols,faces,frames=templates[label]
    width,hi,x,shape=candidate
    extent=np.array([0.,0.,0.,0.,shape*.2,shape,1.])[cols]
    amount=np.array([0.,.12,.54,1.])[rows]
    actor_delta=np.column_stack((s*extent*amount*x,extent*np.array([0.,.12,.85,1.])[rows]*hi,
                                 z*extent*amount*width))
    delta=actor_delta@rot
    for j,P in enumerate(frames):
        actual=((P+delta)/16).astype(np.float32)
        geometry=actual[faces]
        if self_check(geometry,hit)["unintended_transverse_pairs"]:
            return j
    return None

results={}
for name in templates:
    eligible=[]
    proposed=(.465,.21,-.1125,.49)
    test=examine(name,proposed)
    for width,hi,x,shape in product((.342,.40,.465),(.06,.12,.21,.26),(-.12,-.04,.04,.12,.20),(.36,.55,.71,.88)):
        candidate=width,hi,x,shape
        if examine(name,candidate) is None:
            loss=1.8*(width-.465)**2+1.2*(hi-.21)**2+.25*(x+.075)**2+.10*(shape-.49)**2
            eligible.append((loss,candidate))
    eligible.sort()
    selected=eligible[0][1] if eligible else None
    print(name,"original_t",test,"valid",len(eligible),"selected",selected,flush=True)
    results[name]={"original_self_crossing_check_index":test,"selected_actor_BB_profile":selected,"accepted":len(eligible),
                   "next_choices":[p for s,p in eligible[1:7]]}
report.write_text(json.dumps(results,indent=2)+"\n",encoding="utf-8")

