"""Fit the right forward hem near the wrist using the full native component geometry."""
from collections import Counter
import hashlib,json,runpy,sys
from pathlib import Path
import numpy as np

repo,runtime,neutral,peak,seams,report=map(Path,sys.argv[1:])
r=repo/"asset_records/models/3D-VMD-008_v01/runtime-attachment-v01"
pack=runpy.run_path(str(r/"equipment-follow/build-equipment-follow.py"))["fixture"]
h=runpy.run_path(str(repo/"asset_records/models/3D-ENM-004_v01/appearance-v14-review/fit-coat-motion.py"))
tests=runpy.run_path(str(r/"equipped-walk-v04/check-equipped-crossings.py"))
hit=tests["overlaps"]
tests["positive_control"]()
self_check=runpy.run_path(str(seams))["self_check"]
m=object.__new__(h["Model"])
m.doc,m.data=pack.read_glb(runtime)
m.nodes=m.doc["nodes"]
m.parents={c:i for i,n in enumerate(m.nodes) for c in n.get("children",[])}
m.ids={n["name"]:i for i,n in enumerate(m.nodes)}
track=m.curves("DeepBend")
name="front skirt panel R"
i_node=m.ids[name]
a,b=(json.loads(f.read_bytes()) for f in (neutral,peak))

def mesh(name):
    p,=m.doc["meshes"][m.nodes[m.ids[name]]["mesh"]]["primitives"]
    v=m.acc(p["attributes"]["POSITION"])
    f=m.acc(p["indices"]).astype(int).reshape(-1,3)
    d=m.acc(p["targets"][0]["POSITION"]) if p.get("targets") else np.zeros_like(v)
    return v*16,d*16,f

P,D,F=mesh(name)
source=next(e for e in a["elements"] if e["name"]==name)
goal=next(e for e in b["elements"] if e["name"]==name)
keys=list(source["vertices"])
cloud=np.array([source["vertices"][k] for k in keys])
peak_xyz=np.array([goal["vertices"][k] for k in keys])
mapping=np.argmin(np.linalg.norm(P[:,None]-cloud,axis=2),axis=1)
assert np.allclose(P,cloud[mapping],atol=1e-6)
assert np.allclose((P+D),peak_xyz[mapping],atol=1e-6)
rows,cols=np.array([[int(x) for x in s[1:].split("-")[1:]] for s in keys]).T
rig=m.world(track,.5)
relative=np.linalg.solve(rig[m.ids["Hips"]],rig[i_node])[:3,:3]
weights={"dark wrist guard R":200,"bare forearm R":150,"upper trouser leg R":110,
         "outer trouser fold R":100,"front sash pocket fold":83,"front sash pocket facing":81,
         "v05 continuous crossbody hemp":76,"outer skirt turn R":0,"back skirt panel R":45,
         "front skirt panel L":70,"short sash tab":53,"tall sash tab":53,
         "waist jacket":5,"front waist fold":5}
data={k:mesh(k) for k in weights}
# Include endpoints and both sides of the wrist threshold in the half-clip search.
stages=sorted(set([0,4,8,28,47,63,81,105,128,142,158,169,182,195,202,212,215,219,
                   221,222,223,225,229,234,240]))
frames=[]
for i in stages:
    t=i/480
    w=m.world(track,t)
    W=w[i_node]
    others={}
    for label,(v,d,f) in data.items():
        transform=np.linalg.solve(W,w[m.ids[label]])
        triangles=((v+d*(2*t))@transform[:3,:3].T+transform[:3,3]*16)[f]
        others[label]=(triangles,triangles.min(axis=(0,1)),triangles.max(axis=(0,1)))
    frames.append((t,others))

def shape(profile,taper):
    local=np.array([[0,0,0],profile[:3]*.16,profile[:3],profile[3:]])
    mask=taper[cols,None]
    return (local[rows]*mask)@relative

base_sets={}
def sample(profile,cue,baseline=False,explain=False):
    v=shape(profile,cue)[mapping]
    for w in (.35,.65,1.):
        xyz=((P+(D+v)*w)/16).astype(np.float32)
        if self_check(xyz[F],hit)["unintended_transverse_pairs"]:
            return 1e9
    score=0.
    hits=Counter()
    new=Counter()
    states={n:set() for n in weights}
    for j,(t,table) in enumerate(frames):
        draw=(P+(D+v)*(2*t))[F]
        lo,hi=draw.min(axis=(0,1)),draw.max(axis=(0,1))
        for n,(p,a,b) in table.items():
            if not explain and not weights[n]:
                continue
            if (hi<a).any() or (lo>b).any():
                continue
            cross,_=hit(draw,p)
            if len(cross):
                hits[n]+=1
                states[n].add(j)
                score+=weights[n]+min(len(cross),20)*.08
                if not baseline and j not in base_sets[n]:
                    new[n]+=1
                    score+=weights[n]+12
    score+=8*np.square(profile).sum()+6*np.square(profile[:3]-profile[3:]).sum()
    if explain:
        return {"cost":float(score),"hits":dict(hits),"new":dict(new),
                "indices":{n:sorted(v) for n,v in states.items()}}
    return score

cue=np.array([0.,0.,0.,0.,.13,.52,1.])
zero=np.zeros(6)
before=sample(zero,cue,baseline=True,explain=True)
base_sets={k:set(v) for k,v in before["indices"].items()}
rng=np.random.default_rng(2201)
bounds=np.array([.52,.45,.58,.69,.55,.66])
pool=[(sample(zero,cue),zero)]
for start in ((-.21,-.11,-.09,-.27,-.14,.02),(-.35,.05,-.18,-.35,-.05,-.29),
              (-.16,-.24,.14,-.16,-.26,.22),(-.23,-.12,.22,-.25,-.20,.24)):
    z=np.array(start)
    pool.append((sample(z,cue),z))
pool.sort(key=lambda x:x[0])
for run in range(420):
    old=pool[rng.integers(min(len(pool),4))][1]
    trial=old.copy()
    ix=rng.choice(6,rng.choice((1,1,2,3,6)),replace=False)
    trial[ix]+=rng.normal(size=len(ix))*bounds[ix]*max(.06,.47*(1-run/420))
    trial=np.round(np.clip(trial,-bounds,bounds),5)
    val=sample(trial,cue)
    if any(np.linalg.norm(trial-p)<.023 for _,p in pool) and val>=pool[0][0]:
        continue
    pool=sorted([*pool,(val,trial)],key=lambda x:x[0])[:6]
best=pool[0][1]
res=sample(best,cue,explain=True)
print("base",before["hits"],"after",res["hits"],"new",res["new"],"profile",best.tolist(),flush=True)
report.write_text(json.dumps({"baseline_runtime_sha256":hashlib.sha256(runtime.read_bytes()).hexdigest(),"name":name,
    "half_cycle_indices":stages,"maximum_goal_shift_BB_in_hips":best.tolist(),"before":before,"candidate":res,
    "peak_delta_BB":dict(zip(keys,shape(best,cue).tolist(),strict=True))},indent=2)+"\n",encoding="utf-8")

