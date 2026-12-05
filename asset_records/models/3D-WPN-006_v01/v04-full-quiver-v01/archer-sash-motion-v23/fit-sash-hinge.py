"""Fit a hinge near the short sash root in ordinary kneeling and walking."""
from collections import Counter
from pathlib import Path
import json,runpy,sys,hashlib
import numpy as np
repo,runtime,source,record=map(Path,sys.argv[1:5])
action=sys.argv[5]
assert action in ("BendKnee","Walk")
r=repo/"asset_records/models/3D-VMD-008_v01/runtime-attachment-v01"
pack=runpy.run_path(str(r/"equipment-follow/build-equipment-follow.py"))["fixture"]
h=runpy.run_path(str(repo/"asset_records/models/3D-ENM-004_v01/appearance-v14-review/fit-coat-motion.py"))
qa=runpy.run_path(str(r/"equipped-walk-v04/check-equipped-crossings.py"))
qa["positive_control"]()
hit=qa["overlaps"]
m=object.__new__(h["Model"])
m.doc,m.data=pack.read_glb(runtime)
m.nodes=m.doc["nodes"]
m.ids={n["name"]:i for i,n in enumerate(m.nodes)}
m.parents={k:i for i,n in enumerate(m.nodes) for k in n.get("children",[])}
group="short sash follow"
name="short sash tab"
knot="front fabric knot"
group_i=m.ids[group]
ids=m.ids
assert m.parents[ids[name]]==group_i
def mesh(n):
    p,=m.doc["meshes"][m.nodes[ids[n]]["mesh"]]["primitives"]
    x=m.acc(p["attributes"]["POSITION"])*16
    f=m.acc(p["indices"]).astype(int).reshape(-1,3)
    return x,f
sash,F=mesh(name)
source=json.loads(source.read_bytes())
e=next(e for e in source["elements"] if e["name"]==name)
root=np.array([v for k,v in e["vertices"].items() if k.split("-")[1]=="0"]).mean(0)
W=m.world({},0)
T=np.linalg.solve(W[group_i],W[ids[name]])
geom=(sash@T[:3,:3].T+16*T[:3,3])[F]
pivot=root@T[:3,:3].T+16*T[:3,3]

peers={"front skirt panel R":61,"front skirt panel L":85,"outer skirt turn R":40,"back skirt panel R":60,
  "upper trouser leg R":145,"upper trouser leg L":145,"outer trouser fold R":104,"outer trouser fold L":101,
  "tall sash tab":80,"front sash pocket fold":92,"front sash pocket facing":92,
  "v05 continuous crossbody hemp":82,"waist jacket":32,"waist wrap upper edge":6,"linen waist wrap":0,
  "bare forearm R":110,"dark wrist guard R":95,"bare forearm L":110,"dark wrist guard L":95,
  knot:0}
if action=="Walk":
    peers.update(dict(bow_grip=95,bow_stepped_body=95,bow_visual_string=95))
meshes={k:mesh(k) for k in peers}
indices=sorted(set(range(0,481,12))|{1,2,5,8,119,120,121,338,339,340,341,342,471,475,478,479,480})
track=m.curves(action)
frames=[]
for i in indices:
    t=i/480
    w=m.world(track,t)
    table={}
    for n,(p,f) in meshes.items():
        x=np.linalg.solve(w[group_i],w[ids[n]])
        geom_peer=(p@x[:3,:3].T+16*x[:3,3])[f]
        table[n]=(geom_peer,geom_peer.min(axis=(0,1)),geom_peer.max(axis=(0,1)))
    frames.append((t,table))

def weight(t):
    if action=="Walk":
        return .5+.5*np.cos(t*np.pi*2)
    return max(0.,np.sin(t*np.pi))**.46

def rotation(r):
    x,y,z=np.deg2rad(r)
    sx,cx,sy,cy,sz,cz=np.sin(x),np.cos(x),np.sin(y),np.cos(y),np.sin(z),np.cos(z)
    return np.array([[cz*cy,cz*sy*sx-sz*cx,cz*sy*cx+sz*sx],
                     [sz*cy,sz*sy*sx+cz*cx,sz*sy*cx-cz*sx],[-sy,cy*sx,cy*cx]])

baseline={}
def value(p,mark=False,stat=False):
    records=Counter()
    new=Counter()
    knot_loss=0
    total=0.
    for i,(t,table) in enumerate(frames):
        f=weight(t)
        R=rotation(p[:3]*f)
        v=(geom-pivot)@R.T+pivot+p[3:]*f
        lo,hi=v.min(axis=(0,1)),v.max(axis=(0,1))
        for n,(target,L,H) in table.items():
            if (hi<L).any() or (lo>H).any(): num=0
            else: num=len(hit(v,target)[0])
            if mark: baseline[i,n]=bool(num)
            if n==knot and not mark and baseline[i,n] and not num:
                knot_loss+=1
                total+=515
            if not num:continue
            records[n]+=1
            total+=peers[n]+min(num,24)*.047*bool(peers[n])
            if not mark and not baseline[i,n]:
                new[n]+=1
                total+=peers[n]+18
    total+=3.6*np.square(p/np.array([14,14,14,.15,.14,.2])).sum()
    return {"cost":float(total),"hit_samples":dict(records),"new_samples":dict(new),"lost_knot_samples":knot_loss} if stat else total
zero=np.zeros(6)
base=value(zero,mark=True,stat=True)
rng=np.random.default_rng(231 if action=="Walk" else 232)
limit=np.array([26,22,22,.31,.23,.33])
guesses=[zero,np.array([16,0,0,0,0,-.1]),np.array([-13,0,0,.1,.03,-.14]),
         np.array([10,-10,12,-.09,0,-.16]),np.array([-10,13,-7,.1,.09,-.17])]
pool=sorted(((value(p),p) for p in guesses),key=lambda a:a[0])
for i in range(520 if len(sys.argv)==6 else 0):
    prev=pool[rng.integers(min(4,len(pool)))][1].copy()
    q=rng.choice(6,rng.choice((1,1,2,3,6)),replace=False)
    prev[q]+=rng.normal(size=len(q))*limit[q]*max(.06,.45*(1-i/520))
    p=np.round(np.clip(prev,-limit,limit),5)
    val=value(p)
    if any(np.linalg.norm((p-o)/limit)<.033 for _,o in pool) and val>=pool[0][0]:continue
    pool=sorted([*pool,(val,p)],key=lambda o:o[0])[:7]
p=pool[0][1] if len(sys.argv)==6 else np.array([float(n) for n in sys.argv[6:]])
print(action,p.tolist(),"base",base,"final",value(p,stat=True),flush=True)
record.write_text(json.dumps({"baseline_sha256":hashlib.sha256(runtime.read_bytes()).hexdigest(),
    "clip":action,"control_peak":p.tolist(),"hinge_local_BB":pivot.tolist(),"sample_indices":indices,
    "old":base,"candidate":value(p,stat=True)},indent=2)+"\n",encoding="utf-8")

