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

rules={
 f"dark wrist guard {side}":115,f"dark wrist guard {other}":100,f"bare forearm {side}":112,
 f"upper trouser leg {side}":150,f"upper trouser leg {other}":150,
 f"outer trouser fold {side}":105,f"outer trouser fold {other}":105,
 "short sash tab":86,"tall sash tab":84,"front sash pocket fold":82,"front sash pocket facing":80,
 "v05 continuous crossbody hemp":95,f"front skirt panel {other}":94,"front fabric knot":0,
 f"outer skirt turn {side}":0,f"back skirt panel {side}":53,"waist jacket":17,"front waist fold":14,
 "waist wrap upper edge":0,"pelvic cloth":0,"linen waist wrap":0,
}
design_angle=before_deg+(18 if side=="R" else 13)
offset_goal=.31 if side=="R" else .24
peers={name:mesh(name) for name in rules}
frames=[]
samples=[0,14,28,45,61,79,96,111,126,139,151,165,177,188,197,204,212,218,221,224,229,234,238,240]
for i in samples:
    t=i/480
    W=m.world(track,t)
    own=W[node]
    tables={}
    for name,(p,d,f) in peers.items():
        x=np.linalg.solve(own,W[m.ids[name]])
        a=((p+d*(2*t))@x[:3,:3].T+16*x[:3,3])[f]
        tables[name]=(a,a.min(axis=(0,1)),a.max(axis=(0,1)))
    frames.append((t,tables))
expected={}
def field(vec):
    table=np.concatenate((np.zeros((1,2,3)),vec.reshape(3,2,3)))
    x=cols[:,None]/6
    warp=table[rows,0]*(1-x)+table[rows,1]*x
    # Taper the change through the last column so the skinned side-opening join remains aligned.
    warp*=np.array([1,1,1,1,.87,.78,.42])[cols,None]
    return warp
nom=(P+D)[F]
norm=np.cross(nom[:,1]-nom[:,0],nom[:,2]-nom[:,0])
n2=np.sum(norm**2,axis=1)
def gate(vec,mark=False,detail=False):
    delta=field(vec)
    v=D+(delta@local[:3,:3])[match]
    n=(P+v)[F]
    qn=np.cross(n[:,1]-n[:,0],n[:,2]-n[:,0])
    if np.any(np.sum(qn*norm,axis=1)<.26*n2):
        return 1e9
    if self_check(n/16,hit)["unintended_transverse_pairs"]:
        return 2e9
    total=0.
    contact=Counter()
    extra=Counter()
    for j,(t,others) in enumerate(frames):
        q=(P+v*2*t)[F]
        lo,hi=q.min(axis=(0,1)),q.max(axis=(0,1))
        for name,(other,L,H) in others.items():
            if rules[name]==0 and not detail:
                continue
            if (hi<L).any() or (lo>H).any():
                touched=0
            else:
                touched=len(hit(q,other)[0])
            if mark:expected[name,j]=bool(touched)
            if touched:
                contact[name]+=1
                score=rules[name]
                if score and not mark and not expected[name,j]:
                    total+=2.4*score
                    extra[name]+=1
                total+=score+min(touched,23)*.055*bool(score)
    test=np.array([keys.index(f"p0-{rr}-{c}") for rr in (2,3) for c in range(5)])
    dr=delta[test].reshape(2,5,3)
    angle=inclination(hinge+dr[1]-dr[0])
    mean_down=-dr[1,:,1].mean()
    y_diffs=vec.reshape(3,2,3)
    distance=np.mean(np.abs(np.linalg.norm(hinge+dr[1]-dr[0],axis=1)-np.linalg.norm(hinge,axis=1)))
    total+= .65*(angle-design_angle)**2+220*(mean_down-offset_goal)**2+21*distance**2
    total+= 2.1*np.square(vec).sum()+4.7*np.square(np.diff(np.concatenate([np.zeros((1,2,3)),y_diffs]),n=2,axis=0)).sum()
    return {"loss":float(total),"contact":dict(contact),"new":dict(extra),"hem_angle_deg":angle,"hem_vertical_drop_BB":float(mean_down),
            "mean_lower_segment_stretch_BB":float(distance)} if detail else total

zero=np.zeros(18)
baseline=gate(zero,mark=True,detail=True)
rng=np.random.default_rng(251+int(side=="R"))
sign=1 if side=="R" else -1
limit=np.array([.38,.43,.50,.47,.45,.57,.54,.69,.76,.64,.69,.81,.64,.88,.93,.78,.9,.94])
aim=np.array([[0,.015,-.03],[sign*.06,-.02,-.03],[sign*.04,.03,-.1],[sign*.12,-.01,-.08],
              [sign*.11,-offset_goal,.21],[sign*.18,-offset_goal*.75,.22]]).ravel()
tries=[zero,aim,aim*.5,aim*.25,aim*1.35,aim*np.tile([1.,.66,-.53],6)]
pool=sorted(((gate(p),p) for p in tries),key=lambda a:a[0])[:6]
for i in range(565):
    a=pool[rng.integers(min(4,len(pool)))][1].copy()
    k=rng.choice(18,rng.choice((1,2,2,3,5,8,18)),replace=False)
    a[k]+=rng.normal(size=len(k))*limit[k]*max(.06,.35*(1-i/565))
    a=np.round(np.clip(a,-limit,limit),5)
    result=gate(a)
    if any(np.linalg.norm((a-b)/limit)<.055 for _,b in pool) and result>=pool[0][0]:continue
    pool=sorted([*pool,(result,a)],key=lambda x:x[0])[:7]
q=pool[0][1]
ans=gate(q,detail=True)
print(n,baseline,ans,flush=True)
delta=field(q)@local[:3,:3]
dest.write_text(json.dumps({"baseline_sha256":hashlib.sha256(model.read_bytes()).hexdigest(),"side":side,"panel":n,
 "sample_indices_in_half_cycle":samples,"baseline":baseline,"picked":ans,
 "target_angle_deg":design_angle,"target_drop_BB":offset_goal,
 "endpoint_delta_BB":dict(zip(keys,delta.tolist(),strict=True))},indent=2)+"\n",encoding="utf-8")

