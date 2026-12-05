"""Tune inner hem depth against the v17 long-sash phase baseline."""
import json
from pathlib import Path
import runpy
import sys
import numpy as np

repo,runtime,neutral,report,out=map(Path,sys.argv[1:])
base=repo/"asset_records/models/3D-VMD-008_v01/runtime-attachment-v01"
h=runpy.run_path(str(repo/"asset_records/models/3D-ENM-004_v01/appearance-v14-review/fit-coat-motion.py"))
pack=runpy.run_path(str(base/"equipment-follow/build-equipment-follow.py"))["fixture"]
hit=runpy.run_path(str(base/"equipped-walk-v04/check-equipped-crossings.py"))["overlaps"]
m=object.__new__(h["Model"])
m.doc,m.data=pack.read_glb(runtime)
m.nodes=m.doc["nodes"]
m.ids={node["name"]:i for i,node in enumerate(m.nodes)}
m.parents={j:i for i,n in enumerate(m.nodes) for j in n.get("children",[])}
audit=json.loads(report.read_bytes())["actions"]
label="front skirt panel R"
peer="tall sash tab"
pane=m.ids[label]
elt=next(e for e in json.loads(neutral.read_bytes())["elements"] if e["name"]==label)
keys=list(elt["vertices"])
cloud=np.array(list(elt["vertices"].values()))/16
def get(k):
    prim,=m.doc["meshes"][m.nodes[k]["mesh"]]["primitives"]
    return m.acc(prim["attributes"]["POSITION"]),m.acc(prim["indices"]).astype(int).reshape(-1,3),prim
P,F,prim=get(pane)
D=m.acc(prim["targets"][0]["POSITION"])
tracking=np.argmin(np.linalg.norm(P[:,None]-cloud,axis=2),axis=1)
assert np.allclose(P,cloud[tracking],atol=1e-7)
rings,cols=np.array([[int(i) for i in s[1:].split("-")[1:]] for s in keys])[tracking].T
spread=np.array([0,0,.22,1.])[rings]*np.array([1.,.45,0,0,0,0,0])[cols]/16
basev,basef,_=get(m.ids[peer])
rest=m.world({},0)
actor=np.linalg.solve(rest[m.ids["Hips"]],rest[pane])[:3,:3]
rot=m.curves
frames=[]
for clip,rows in audit.items():
    old=set(rows["pairs"][label+" | "+peer]["old_phases"])
    curve=rot(clip)
    for i,t in enumerate(np.linspace(0,1,481)):
        if i in old:
            continue
        W=m.world(curve,float(t))
        w=np.linalg.solve(W[pane],W[m.ids[peer]])
        other=(basev@w[:3,:3].T+w[:3,3])[basef]
        factor=(2*min(t,1-t) if clip=="DeepBend" else 0)
        panel=P+D*factor
        base=p=panel[F]
        if ((p.max(axis=(0,1))+0.021<other.min(axis=(0,1))).any()
          or (p.min(axis=(0,1))-0.021>other.max(axis=(0,1))).any()):
            continue
        frames.append((clip,i,p,(spread[F]*(1-factor))[:,:,None],other))
print("coarse lookup candidates after rest bounds",len(frames))
def lookup(val):
    vector=np.array((0,0,val))@actor
    return [(clip,i) for clip,i,p,f,other in frames if len(hit(p+f*vector,other)[0])]
outcomes=[]
for v in np.arange(-.24,.241,.015):
    rs=lookup(v)
    outcomes.append((len(rs)+abs(float(v))*.03,v,rs))
a,v,hits=min(outcomes,key=lambda row: row[0])
print("selected",round(v,5),"remaining",hits)
out.write_text(json.dumps({"selected_depth_BB":round(float(v),5),"right_depth_rows":[0,0,.22,1],
    "depth_cols":[1,.45,0,0,0,0,0],"still_new_sash_frames":hits,
    "candidates":[{"depth":round(float(v),5),"unplanned_sash_frames":len(r)} for _,v,r in outcomes]},
    indent=2)+"\n",encoding="utf-8")

