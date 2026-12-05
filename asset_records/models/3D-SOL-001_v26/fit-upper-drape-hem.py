"""Fit upper panel drape in the posed hips frame with preserved waist and side-opening anchors."""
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


# The target tucks rows 2 and 3 toward the thigh surface at the raised pose.
# The waist row and the outer opening edge stay fixed on the v25 placement.
shape_ids=np.array([[keys.index(f"p0-{r}-{c}") for c in range(1,5)] for r in range(4)])
reference_top=original[shape_ids][2]-original[shape_ids][1]
reference_bottom=original[shape_ids][3]-original[shape_ids][2]
def incline(v):
    y,z=v.mean(axis=0)[1:]
    return np.degrees(np.arctan2(-y,-z))

rules={
    "front sash pocket fold":80,"front sash pocket facing":80,"front waist fold":26,
    "waist jacket":24,"pelvic cloth":10,"waist wrap upper edge":12,"linen waist wrap":14,
    "v05 continuous crossbody hemp":90,"short sash tab":92,"tall sash tab":92,
    "front fabric knot":93,"bow_grip":128,"bow_stepped_body":128,"bow_visual_string":128,
}
for hand in ("L","R"):
    for part,weight in (("upper trouser leg",150),("outer trouser fold",122),("lower leg",125),
                        ("bare forearm",110),("dark wrist guard",125),("back skirt panel",70),
                        ("outer skirt turn",50),("front skirt panel",120)):
        peer=f"{part} {hand}"
        if peer!=n: rules[peer]=weight
peers={name:mesh(name) for name in rules}
frames=[]
samples=(0,20,46,77,108,137,162,184,200,212,221,228,234,239,240,255,267,286,314,345,380,421,460)
for i in samples:
    t=i/480
    W=m.world(track,t)
    own=W[node]
    w=2*min(t,1-t)
    tables={}
    for name,(p,d,f) in peers.items():
        x=np.linalg.solve(own,W[m.ids[name]])
        a=((p+d*w)@x[:3,:3].T+16*x[:3,3])[f]
        tables[name]=(a,a.min(axis=(0,1)),a.max(axis=(0,1)))
    frames.append((w,tables))

sign=1 if side=="R" else -1
cols_weight=np.array([1,.98,1,1,.91,.59,0.])
target=np.array([[-sign*.02,-.03,.07],[-sign*.1,-.36,.47],[-sign*.12,-.27,.45]])
pattern=np.array([.66,.91,1.08,1.14,1.05,.71,0])
def field(v):
    matrix=v.reshape(3,2,3)
    mat=np.concatenate([np.zeros((1,2,3)),matrix])
    x=cols[:,None]/6
    return (mat[rows,0]*(1-x)+mat[rows,1]*x)*cols_weight[cols,None]

def stats(delta):
    warp=delta[shape_ids]
    top=reference_top+warp[2]-warp[1]
    bottom=reference_bottom+warp[3]-warp[2]
    return np.array([incline(top),incline(bottom)]),warp[1:].mean(axis=1)

nom=(P+D)[F]
norm=np.cross(nom[:,1]-nom[:,0],nom[:,2]-nom[:,0])
n2=np.sum(norm**2,axis=1)
baseline=set()
def check(vec,mode="score"):
    delta=field(vec)
    motion=D+(delta@local[:3,:3])[match]
    faces=(P+motion)[F]
    qn=np.cross(faces[:,1]-faces[:,0],faces[:,2]-faces[:,0])
    if np.any(np.sum(qn*norm,axis=1)<.29*n2):
        return 1.e10
    if self_check(faces/16,hit)["unintended_transverse_pairs"]:
        return 1.e10
    angles,positions=stats(delta)
    # Penalize drift from the intended curve and a hard reverse fold at the hem.
    shape_loss=(np.square(positions-target)*[38,175,148]).sum()+2.9*np.square(vec).sum()
    shape_loss+=max(0,angle0[0]+15-angles[0])**2*.55
    shape_loss+=max(0,angle0[1]-.35-angles[1])**2*9.5
    shape_loss+=max(0,positions[2,1]+.025)**2*1800
    score=shape_loss
    extra=Counter()
    contacts=Counter()
    for i,(w,others) in enumerate(frames):
        q=(P+motion*w)[F]
        low,high=q.min(axis=(0,1)),q.max(axis=(0,1))
        for name,(o,a,b) in others.items():
            if (high<a).any() or (b<low).any():
                continue
            hits=len(hit(q,o)[0])
            if not hits: continue
            contacts[name]+=1
            key=i,name
            if mode=="baseline": baseline.add(key)
            elif key not in baseline:
                extra[name]+=1
                score+=4*rules[name]
                if mode=="score": return score
    if mode=="score": return score
    return {"loss":float(score),"contacts":dict(contacts),"new":dict(extra),
            "row1_to_2_angle_deg":angles[0],"row2_to_3_angle_deg":angles[1],
            "row_average_displacement_BB":positions.tolist()}

zero=np.zeros(18)
angle0,_=stats(field(zero))
baseline_result=check(zero,"baseline")
print(n,baseline_result,flush=True)
aim=np.stack([target*.86,target*1.16],axis=1).ravel()
budget=np.array([[.24,.26,.28],[.27,.47,.58],[.30,.53,.64]])
bound=np.stack((budget,budget),axis=1).ravel()
seeds=[zero,*[aim*k for k in (.12,.25,.35,.48,.62,.8,1.0)]]
rng=np.random.default_rng(262+int(side=="R"))
chosen=sorted(((check(s),s) for s in seeds),key=lambda row:row[0])[:5]
for i in range(420):
    center=chosen[rng.integers(min(3,len(chosen)))][1]
    v=center.copy()
    indices=rng.choice(18,rng.choice((1,2,3,4,6)),replace=False)
    v[indices]+=rng.normal(size=len(indices))*bound[indices]*max(.047,.22*(1-i/420))
    v=np.round(np.clip(v,-bound,bound),5)
    if any(np.linalg.norm((v-x)/bound)<.026 for _,x in chosen):
        continue
    loss=check(v)
    chosen=sorted([*chosen,(loss,v)],key=lambda row:row[0])[:5]
result=chosen[0][1]
picked=check(result,"report")
assert not picked["new"]
print(n,picked,flush=True)
delta=field(result)@local[:3,:3]
dest.write_text(json.dumps({"baseline_sha256":hashlib.sha256(model.read_bytes()).hexdigest(),
    "side":side,"panel":n,"sample_indices":samples,"baseline":baseline_result,"picked":picked,
    "endpoint_delta_BB":dict(zip(keys,delta.tolist(),strict=True))},indent=2)+"\n",encoding="utf-8")
