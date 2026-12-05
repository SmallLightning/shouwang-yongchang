"""Fit the raised linen face while keeping the belt, tabs, and nearby layers clear."""
from collections import Counter
from pathlib import Path
from hashlib import sha256
import json,runpy,sys

import numpy as np

repo,base,failed,record=map(Path,sys.argv[1:])
s=repo/"asset_records/models/3D-VMD-008_v01/runtime-attachment-v01"
pack=runpy.run_path(str(s/"equipment-follow/build-equipment-follow.py"))["fixture"]
h=runpy.run_path(str(repo/"asset_records/models/3D-ENM-004_v01/appearance-v14-review/fit-coat-motion.py"))
hit=runpy.run_path(str(s/"equipped-walk-v04/check-equipped-crossings.py"))["overlaps"]
m=object.__new__(h["Model"])
m.doc,m.data=pack.read_glb(base)
m.nodes=m.doc["nodes"]
m.ids={n["name"]:i for i,n in enumerate(m.nodes)}
m.parents={j:i for i,n in enumerate(m.nodes) for j in n.get("children",[])}
name="front fabric knot"
node=m.ids[name]
members={
  "front skirt panel R":47,"front skirt panel L":42,"upper trouser leg R":87,"upper trouser leg L":87,
  "outer trouser fold R":62,"outer trouser fold L":62,"v05 continuous crossbody hemp":92,
  "front sash pocket fold":86,"front sash pocket facing":89,"waist jacket":83,"front waist fold":69,
  "waist wrap upper edge":0,"linen waist wrap":0,"short sash tab":0,"tall sash tab":0,
  "dark wrist guard R":112,"dark wrist guard L":112,
}
joined_names={"linen waist wrap","short sash tab","tall sash tab"}
d=json.loads(failed.read_bytes())
def read(name):
    prim,=m.doc["meshes"][m.nodes[m.ids[name]]["mesh"]]["primitives"]
    a=m.acc(prim["attributes"]["POSITION"])*16
    f=m.acc(prim["indices"]).astype(int).reshape(-1,3)
    delta=(m.acc(prim["targets"][0]["POSITION"])*16)[f] if prim.get("targets") else np.zeros_like(a[f])
    return a[f],delta
old_mesh,_=read(name)
peers={k:read(k) for k in members}
old=[]
for clip in d["actions"]:
    bad=d["actions"][clip]
    times=set(range(0,481,48))|{240,480}
    for p,row in bad.items():
        if not row["added_indices"]:continue
        add=row["added_indices"]
        times.update([add[0],add[-1],add[len(add)//2]])
    curve=m.curves(clip)
    for i in sorted(times):
        t=i/480
        w=m.world(curve,t)
        W=np.linalg.inv(w[node])
        f=2*min(t,1-t) if clip=="DeepBend" else 0.
        table={}
        for n,(v,delta) in peers.items():
            T=W@w[m.ids[n]]
            a=(v+f*delta)@T[:3,:3].T+16*T[:3,3]
            table[n]=(a,a.min(axis=(0,1)),a.max(axis=(0,1)),bool(len(hit(old_mesh,a)[0])))
        old.append((clip,i,table))

# shoulder min/maximum y, depth, width and x-center of the front fold.
def params(p):
    lo,hi,z,w,x=p
    return [(-2.01,.60,.32,15.405,.045,0.0),
            (z,w,(hi-lo)/2,(hi+lo)/2,.078,x),
            (z-.169,w-.048,(hi-lo)/2-.060,(hi+lo)/2+.014,.064,x)]
def mesh(p):
    rings=[]
    for z,w,h,y,c,x in params(p):
        ring=[(-w+c,-h),(w-c,-h),(w,-h+c),(w,h-c),(w-c,h),(-w+c,h),(-w,h-c),(-w,-h+c)]
        rings.append(np.array([[u+x,v+y-15.585,z+2.285] for u,v in ring]))
    f=[]
    for j in range(8):
        k=(j+1)%8
        f.append([rings[0].mean(0),rings[0][j],rings[0][k]])
        f.append([rings[-1].mean(0),rings[-1][k],rings[-1][j]])
        for i in range(2):
            a,b,c,d=rings[i][j],rings[i+1][j],rings[i+1][k],rings[i][k]
            f.extend(([a,b,c],[a,c,d]))
    return np.array(f)
def score(p,more=False):
    geom=mesh(p)
    lo,hi=geom.min(axis=(0,1)),geom.max(axis=(0,1))
    bad=Counter()
    joins=Counter()
    lost=Counter()
    result=0.
    for clip,i,table in old:
        for n,(q,L,H,prior) in table.items():
            if (hi<L).any() or (lo>H).any(): found=False
            else: found=bool(len(hit(geom,q)[0]))
            if found and not prior and members[n]:
                bad[n]+=1
                result+=members[n]
            if n in joined_names:
                if found: joins[n]+=1
                if prior and not found:
                    lost[n]+=1
                    result+=480
    ideal=np.array([14.86,15.78,-2.60,.675,.0])
    result+=sum((p-ideal)**2*np.array([51,24,45,64,35]))
    return (float(result),dict(bad),dict(lost),dict(joins)) if more else float(result)
initial=np.array([14.80,15.76,-2.59,.662,0.])
pool=[]
for p in [initial,np.array([15.04,15.77,-2.66,.62,0.]),np.array([15.09,15.75,-2.65,.673,-.02]),
          np.array([14.92,15.68,-2.78,.68,-.02]),np.array([15.03,15.76,-2.52,.60,.028])]:
    pool.append((score(p),p))
pool.sort(key=lambda x:x[0])
rng=np.random.default_rng(241)
lim=np.array([.19,.16,.211,.075,.086])
for i in range(425):
    p=pool[rng.integers(min(len(pool),4))][1].copy()
    j=rng.choice(5,rng.choice((1,1,2,3,5)),replace=False)
    p[j]+=rng.normal(size=len(j))*lim[j]*max(.09,.68*(1-i/425))
    p=np.round(np.clip(p,[14.72,15.63,-2.89,.575,-.065],[15.18,15.81,-2.48,.689,.045]),6)
    value=score(p)
    if any(np.linalg.norm((p-t)/lim)<.047 for _,t in pool) and value>=pool[0][0]:continue
    pool=sorted([*pool,(value,p)],key=lambda v:v[0])[:8]
p=pool[0][1]
print("coarse samples",len(old),"best",p.tolist(),score(p,True),flush=True)
record.write_text(json.dumps({"input_sha256":sha256(base.read_bytes()).hexdigest(),"coarse_samples":len(old),
  "selected_sections":params(p),"findings":score(p,True),"lowered_variant_source":str(failed)},indent=2)+"\n",encoding="utf-8")

