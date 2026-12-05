"""Compare the layered waist sash against every other component of the original character."""
import hashlib,io,json,sys,runpy
from pathlib import Path

import numpy as np
from PIL import Image

repo,reference,runtime,report=map(Path,sys.argv[1:])
lib=repo/"asset_records/models/3D-VMD-008_v01/runtime-attachment-v01"
pack=runpy.run_path(str(lib/"equipment-follow/build-equipment-follow.py"))["fixture"]
rig=runpy.run_path(str(repo/"asset_records/models/3D-ENM-004_v01/appearance-v14-review/fit-coat-motion.py"))
t=runpy.run_path(str(lib/"equipped-walk-v04/check-equipped-crossings.py"))
hit=t["overlaps"]
t["positive_control"]()
own_check=runpy.run_path(str(repo/"asset_records/models/3D-WPN-006_v01/v04-full-quiver-v01/quiver-profile-v06/check-ribbon-seams.py"))["self_check"]
sash="linen waist wrap"
def model(f):
    m=object.__new__(rig["Model"])
    m.doc,m.data=pack.read_glb(f)
    m.nodes=m.doc["nodes"]
    m.parents={j:i for i,n in enumerate(m.nodes) for j in n.get("children",[])}
    m.ids={n["name"]:i for i,n in enumerate(m.nodes)}
    return m

def chain(m,j):
    n=m.nodes[j]["name"]
    return chain(m,m.parents[j])+"/"+n if j in m.parents else n
def names(m):
    return {chain(m,i):i for i in range(len(m.nodes))}
def geometry(m,i):
    p,=m.doc["meshes"][m.nodes[i]["mesh"]]["primitives"]
    return p,{k:m.acc(v) for k,v in p["attributes"].items()},m.acc(p["indices"]).astype(int).reshape(-1,3)
def channels(m):
    data={}
    for a in m.doc["animations"]:
        for c in a["channels"]:
            item=c["target"]
            s=a["samplers"][c["sampler"]]
            data[a["name"],chain(m,item["node"]),item["path"]]=tuple(m.acc(s[k]).tobytes() for k in ("input","output"))
    return data
def image_hashes(m):
    data={}
    for slot in m.doc["textures"]:
        image=m.doc["images"][slot["source"]]
        section=m.doc["bufferViews"][image["bufferView"]]
        start=section.get("byteOffset",0)
        raw=m.data[start:start+section["byteLength"]]
        data[slot["name"]]=hashlib.sha256(Image.open(io.BytesIO(raw)).convert("RGBA").tobytes()).hexdigest()
    return data
a,b=map(model,(reference,runtime))
A,B=map(names,(a,b))
assert A.keys()==B.keys() and channels(a)==channels(b)
assert image_hashes(a)==image_hashes(b)
for path in A:
    l,r=a.nodes[A[path]],b.nodes[B[path]]
    assert all(l.get(k)==r.get(k) for k in ("rotation","translation","scale"))
    if "mesh" not in l or path.endswith("/"+sash):
        continue
    left,lv,lf=geometry(a,A[path])
    right,rv,rf=geometry(b,B[path])
    assert lv.keys()==rv.keys() and np.array_equal(lf,rf)
    assert all(np.array_equal(lv[k],rv[k]) for k in lv)
    assert len(left.get("targets",()))==len(right.get("targets",()))
    for p,q in zip(left.get("targets",()),right.get("targets",()),strict=True):
        assert p.keys()==q.keys() and all(np.array_equal(a.acc(p[k]),b.acc(q[k])) for k in p)
idx_a=a.ids[sash];idx_b=b.ids[sash]
def fabric(m,i):
    g,d,f=geometry(m,i)
    return d["POSITION"],f
first,before= fabric(a,idx_a)
last,after= fabric(b,idx_b)
original_tri=first[before]
candidate_tri=last[after]
assert len(before)==12 and len(after)==52
assert not own_check(candidate_tri,hit)["unintended_transverse_pairs"]
peers={}
for path,i in A.items():
    if "mesh" not in a.nodes[i] or i==idx_a:continue
    p,d,f=geometry(a,i)
    blend=p.get("targets",[{}])[0].get("POSITION")
    delta=a.acc(blend)[f] if blend is not None else None
    peers[path]=(i,d["POSITION"][f],delta)
assert len(peers)==121
primary={"tall sash tab","short sash tab","front fabric knot","waist wrap upper edge","front sash pocket fold","front sash pocket facing","rear sash pocket fold","rear sash pocket facing","front skirt panel L","front skirt panel R","back skirt panel L","back skirt panel R","outer skirt turn L","outer skirt turn R","pelvic cloth"}
lookup={}
def placed(t,W):
    return t@W[:3,:3].T+W[:3,3]
for anim in a.doc["animations"]:
    clip=anim["name"]
    curve=a.curves(clip)
    av={p:[] for p in peers}
    bv={p:[] for p in peers}
    for i,phase in enumerate(np.linspace(0,1,481)):
        W=a.world(curve,float(phase))
        old=placed(original_tri,W[idx_a])
        new=placed(candidate_tri,W[idx_a])
        lower=np.minimum(old.min(axis=(0,1)),new.min(axis=(0,1)))
        upper=np.maximum(old.max(axis=(0,1)),new.max(axis=(0,1)))
        w=2*min(phase,1-phase) if clip=="DeepBend" else 0.
        for path,(j,r,d) in peers.items():
            z=placed(r if d is None else r+w*d,W[j])
            if (z.max(axis=(0,1))<lower).any() or (z.min(axis=(0,1))>upper).any():
                continue
            if len(hit(old,z)[0]):
                av[path].append(i)
            if len(hit(new,z)[0]):
                bv[path].append(i)
    entries={}
    for path in sorted(peers):
        diff=sorted(set(bv[path])-set(av[path]))
        entries[path]={"previous":len(av[path]),"candidate":len(bv[path]),"added_indices":diff,
                     "removed_indices":sorted(set(av[path])-set(bv[path])),
                     "existing_cloth_join":path.rsplit("/",1)[-1] in primary}
    print(clip,{k.rsplit("/",1)[-1]:(x["previous"],x["candidate"],len(x["added_indices"])) for k,x in entries.items()
        if x["previous"] or x["candidate"]},flush=True)
    lookup[clip]=entries
sha=lambda f:hashlib.sha256(f.read_bytes()).hexdigest()
report.write_text(json.dumps({"comparison_sha256":sha(reference),"runtime_sha256":sha(runtime),
     "mesh_path_count":len(peers)+1,"unchanged_meshes":len(peers),"same_track_count":len(channels(a)),
     "samples_per_clip":481,"tested_pairs_per_clip":len(peers),"source_and_new_triangle_counts":[len(before),len(after)],
     "sash_self_crossings":0,"actions":lookup},indent=2)+"\n",encoding="utf-8")

