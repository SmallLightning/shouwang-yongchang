"""Fit lower hem curl in the posed hips frame with preserved waist and side-opening anchors."""
from collections import Counter
import hashlib,json,runpy,sys
from pathlib import Path
import numpy as np

repo,model,base,peak,seams,dest=map(Path,sys.argv[1:7])
side=sys.argv[7]
assert side in ("L","R")
r=repo/"asset_records/models/3D-VMD-008_v01/runtime-attachment-v01"
api=runpy.run_path(str(r/"equipment-follow/build-equipment-follow.py"))["fixture"]
h=runpy.run_path(str(repo/"asset_records/models/3D-ENM-004_v01/appearance-v14-review/fit-coat-motion.py"))
t=runpy.run_path(str(r/"equipped-walk-v04/check-equipped-crossings.py"))
hit=t["overlaps"]
self_check=runpy.run_path(str(seams))["self_check"]
m=object.__new__(h["Model"])
m.doc,m.data=api.read_glb(model)
m.nodes=m.doc["nodes"]
m.ids={n["name"]:i for i,n in enumerate(m.nodes)}
m.parents={j:i for i,n in enumerate(m.nodes) for j in n.get("children",[])}
track=m.curves("DeepBend")
n=f"front skirt panel {side}"
node=m.ids[n]
other="R" if side=="L" else "L"
d0,d1=(json.loads(p.read_bytes()) for p in (base,peak))
def source(d):
    return next(p for p in d["elements"] if p["name"]==n)
keys=list(source(d0)["vertices"])
xyz=np.array([source(d0)["vertices"][key] for key in keys])
end=np.array([source(d1)["vertices"][key] for key in keys])
def mesh(name):
    p,=m.doc["meshes"][m.nodes[m.ids[name]]["mesh"]]["primitives"]
    v=m.acc(p["attributes"]["POSITION"])*16
    f=m.acc(p["indices"]).astype(int).reshape(-1,3)
    d=m.acc(p["targets"][0]["POSITION"])*16 if p.get("targets") else np.zeros_like(v)
    return v,d,f
P,D,F=mesh(n)
match=np.argmin(np.linalg.norm(P[:,None]-xyz,axis=2),axis=1)
assert np.allclose(xyz[match],P,atol=1e-6)
assert np.allclose(end[match],P+D,atol=1e-6)
grid=np.array([[int(x) for x in k[1:].split("-")] for k in keys])
rows,cols=grid[:,1],grid[:,2]
peak_pose=m.world(track,.5)
local=np.linalg.solve(peak_pose[m.ids["Hips"]],peak_pose[node])
original=end@local[:3,:3].T+16*local[:3,3]
reg=original[np.array([keys.index(f"p0-{rr}-{c}") for rr in (2,3) for c in range(5)])].reshape(2,5,3)
hinge=reg[1]-reg[0]
def inclination(v):
    m=v.mean(0)
    return np.degrees(np.arctan2(-m[1],-m[2]))
before_deg=inclination(hinge)


n2="front waist fold"
Q,E,G=mesh(n2)
recipe=json.loads(Path(sys.argv[8]).read_bytes())
repair=np.array([recipe["endpoint_delta_BB"][k] for k in keys])
indices=range(208,273)
checks={}
positions=P/16
for i in indices:
    t=i/480
    W=m.world(track,t)
    w=np.float64(2*min(t,1-t))
    organ=W[m.ids[n2]]
    peer=((Q/16+(E/16)*w)@organ[:3,:3].T+organ[:3,3])[G]
    checks[i]=(w,W[node],peer)

def crossings(delta):
    goal=np.asarray(np.round(end[match]+delta[match],9)/16,dtype=np.float32)
    motion=goal-positions
    hits={}
    for i,(w,mat,peer) in checks.items():
        xyz=positions+motion*w
        layers=(xyz@mat[:3,:3].T+mat[:3,3])[F]
        crossed=hit(layers,peer)[0]
        if len(crossed): hits[i]=crossed
    return hits
old=crossings(np.zeros_like(repair))
now=crossings(repair)
extra=sorted(now.keys()-old.keys())
print("baseline",len(old),"draft",len(now),"added",extra)
assert len(old)==40 and extra==[238,242], "Raw fitting metrics must reproduce the actual run-unit crossings"
for i in extra:
    specs=[(list(zip([keys[k] for k in match[F[a]]],[repair[k].tolist() for k in match[F[a]]])),int(b)) for a,b in now[i]]
    print(i,specs)
grid=np.array([[int(k) for k in key[1:].split("-")] for key in keys])
possible=[]
for cols in ([0],[1],[0,1],[0,1,2]):
 for rows in ([1],):
  mask=np.isin(grid[:,2],cols)&np.isin(grid[:,1],rows)
  for f in (.90,.8,.7,.6,.5,.42,.34,.26,.19,.13,.08,.02,0):
   trial=repair.copy()
   trial[mask]*=f
   hits=crossings(trial)
   if hits.keys()-old.keys():
       continue
   possible.append((np.linalg.norm(trial-repair),trial,cols,rows,f,sorted(old.keys()-hits.keys())))
if not possible:
    raise SystemExit("No local taper removed added phases")
score,trial,cols,rows,f,removed=min(possible,key=lambda x:x[0])
mask=np.isin(grid[:,2],cols)&np.isin(grid[:,1],rows)
print("repair",score,cols,rows,f,removed,flush=True)
pe=trial@local[:3,:3].T
flat=original+pe
metrics=[]
for r in range(3):
    standard=np.array([flat[keys.index(f"p0-{r+1}-{c}")]-flat[keys.index(f"p0-{r}-{c}")] for c in range(1,5)])
    metrics.append(inclination(standard))
recipe["picked"]["row1_to_2_angle_deg"]=metrics[1]
recipe["picked"]["row2_to_3_angle_deg"]=metrics[2]
recipe["picked"]["row_average_displacement_BB"]=[pe[[keys.index(f"p0-{r}-{c}") for c in range(1,5)]].mean(axis=0).tolist() for r in (1,2,3)]
recipe["endpoint_delta_BB"]=dict(zip(keys,trial.tolist(),strict=True))
recipe["waist_fold_taper"]={"checked_indices":list(indices),"old_crossing_indices":list(old),
    "first_fit_added_crossing_indices":extra,"final_crossing_indices":list(crossings(trial)),
    "removed_baseline_indices":removed,"columns":cols,"rows":rows,"scale":f}
dest.write_text(json.dumps(recipe,indent=2)+"\n",encoding="utf-8")
