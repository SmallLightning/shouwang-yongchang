"""Select a compact forward offset around the two remaining bend transition windows."""
from pathlib import Path
import hashlib,json,runpy,sys
import numpy as np

repo,model,proof,out=map(Path,sys.argv[1:])
r=repo/"asset_records/models/3D-VMD-008_v01/runtime-attachment-v01"
t=runpy.run_path(str(r/"equipment-follow/build-equipment-follow.py"))["fixture"]
h=runpy.run_path(str(repo/"asset_records/models/3D-ENM-004_v01/appearance-v14-review/fit-coat-motion.py"))
hit=runpy.run_path(str(r/"equipped-walk-v04/check-equipped-crossings.py"))["overlaps"]
m=object.__new__(h["Model"])
m.doc,m.data=t.read_glb(model)
m.nodes=m.doc["nodes"]
m.ids={n["name"]:i for i,n in enumerate(m.nodes)}
m.parents={j:i for i,n in enumerate(m.nodes) for j in n.get("children",[])}
sash="short sash tab"
knot="front fabric knot"
parent=m.parents[m.ids["short sash follow"]]
group=m.ids[sash]
roles={"front skirt panel R","front skirt panel L","upper trouser leg R","upper trouser leg L",
       "outer trouser fold R","outer trouser fold L","dark wrist guard R","bare forearm R","tall sash tab",
       "front sash pocket fold","front sash pocket facing","v05 continuous crossbody hemp",knot}
def mesh(name):
 p,=m.doc["meshes"][m.nodes[m.ids[name]]["mesh"]]["primitives"]
 return m.acc(p["attributes"]["POSITION"])[m.acc(p["indices"]).astype(int).reshape(-1,3)]
p=mesh(sash)
meshes={n:mesh(n) for n in roles}
a=json.loads(proof.read_bytes())
assert a["runtime_sha256"]==hashlib.sha256(model.read_bytes()).hexdigest()
pairs=a["actions"]["BendKnee"]["pairs"]
prior={}
for other in roles:
 left=sash+" | "+other
 right=other+" | "+sash
 prior[other]=set(pairs[left if left in pairs else right]["new_phases"])
assert len(prior["front skirt panel R"])==16
track=m.curves("BendKnee")
frames=[]
support=.13
for j in range(481):
    x=j/480
    start=min(x,1-x)
    if start>=support:
        continue
    factor=np.sin(np.pi*start/support)**2
    W=m.world(track,x)
    inv=np.linalg.inv(W[parent])
    self=inv@W[group]
    lhs=p@self[:3,:3].T+self[:3,3]
    peers={}
    for n,v in meshes.items():
        move=inv@W[m.ids[n]]
        q=v@move[:3,:3].T+move[:3,3]
        peers[n]=(q,q.min(axis=(0,1)),q.max(axis=(0,1)))
    frames.append((j,factor,lhs,peers))

def evaluate(z):
    bad=[]
    misses=[]
    new=[]
    for j,f,base,peers in frames:
        v=base+np.array([0,0,z])*f/16
        lo,hi=v.min(axis=(0,1)),v.max(axis=(0,1))
        for n,(q,L,H) in peers.items():
            crossing=False
            if not ((hi<L).any() or (lo>H).any()):
                crossing=bool(len(hit(v,q)[0]))
            if n==knot:
                if not crossing and j in prior[n]:misses.append(j)
            elif crossing:
                if n=="front skirt panel R":bad.append(j)
                if j not in prior[n]:new.append((n,j))
    return {"residual":bad,"new_external":new,"lost_knot":misses}
candidates=[]
for z in (0.,-.004,-.008,-.012,-.016,-.020,-.024,-.028,-.035,-.045,-.060,.02):
    a=evaluate(z)
    candidates.append((len(a["new_external"])+len(a["lost_knot"]),len(a["residual"]),abs(z),z,a))
s=min(candidates,key=lambda q:q[:3])
print(s[3],s[4])
out.write_text(json.dumps({"clip":"BendKnee","phase_support_seconds":support,"fore_aft_peak_BB":s[3],"candidate":s[4],
  "source_runtime_sha256":hashlib.sha256(model.read_bytes()).hexdigest(),
  "counts":[[v,len(a["residual"]),len(a["new_external"]),len(a["lost_knot"])] for n,k,b,v,a in candidates]},indent=2)+"\n",encoding="utf-8")

