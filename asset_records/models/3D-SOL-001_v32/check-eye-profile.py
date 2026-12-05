
"""Audit the six eye and brow meshes throughout the seven runtime actions."""
from collections import Counter
import hashlib
import io
import json
from pathlib import Path
import runpy
import sys

import numpy as np
from PIL import Image

repo, reference, runtime, output=map(Path,sys.argv[1:])
base=repo/"asset_records/models/3D-VMD-008_v01/runtime-attachment-v01"
fixture=runpy.run_path(str(base/"equipment-follow/build-equipment-follow.py"))["fixture"]
rig=runpy.run_path(str(repo/"asset_records/models/3D-ENM-004_v01/appearance-v14-review/fit-coat-motion.py"))
crossings=runpy.run_path(str(base/"equipped-walk-v04/check-equipped-crossings.py"))
crossings["positive_control"]()
hit=crossings["overlaps"]
clothes=repo/"asset_records/models/3D-WPN-006_v01/v04-full-quiver-v01"
self_check=runpy.run_path(str(clothes/"quiver-profile-v06/check-ribbon-seams.py"))["self_check"]

def read(path):
    m=object.__new__(rig["Model"])
    m.doc,m.data=fixture.read_glb(path)
    m.nodes=m.doc["nodes"]
    m.ids={n["name"]:i for i,n in enumerate(m.nodes)}
    m.parents={child:i for i,n in enumerate(m.nodes) for child in n.get("children",[])}
    return m

def key(m,i):
    name=m.nodes[i]["name"]
    return key(m,m.parents[i])+"/"+name if i in m.parents else name

def tracks(m):
    r={}
    for clip in m.doc["animations"]:
        for ch in clip["channels"]:
            t=ch["target"]
            s=clip["samplers"][ch["sampler"]]
            r[clip["name"],key(m,t["node"]),t["path"]]=(
                s["interpolation"],m.acc(s["input"]).tobytes(),m.acc(s["output"]).tobytes())
    return r

def assets(m):
    r={}
    for t in m.doc["textures"]:
        im=m.doc["images"][t["source"]]
        bv=m.doc["bufferViews"][im["bufferView"]]
        k=bv.get("byteOffset",0)
        a=Image.open(io.BytesIO(m.data[k:k+bv["byteLength"]])).convert("RGBA")
        r[t["name"]]=hashlib.sha256(a.tobytes()).hexdigest()
    return r

def arrays(m,id):
    p,=m.doc["meshes"][m.nodes[id]["mesh"]]["primitives"]
    return (m.acc(p["indices"]).astype(int).reshape(-1,3),
            {n:m.acc(v) for n,v in p["attributes"].items()},
            tuple({n:m.acc(v) for n,v in target.items()} for target in p.get("targets",())))

old,new=map(read,(reference,runtime))
nodes={m:{key(m,i):i for i in range(len(m.nodes))} for m in (old,new)}
names=nodes[old].keys()-nodes[new].keys()
assert not names
assert nodes[new].keys()==nodes[old].keys()
assert tracks(old)==tracks(new) and len(tracks(new))==78
assert assets(old)==assets(new) and len(assets(new))==5
geometry={old:{},new:{}}
edited={f"{part} {side}" for part in ("eye white","eye iris","brow") for side in ("L","R")}
record={}
for m in (old,new):
    for path,id in nodes[m].items():
        node=m.nodes[id]
        if "mesh" not in node:
            continue
        f,v,d=arrays(m,id)
        geometry[m][path]=(id,v["POSITION"][f],d[0]["POSITION"][f] if d else None)
assert len(geometry[old])==len(geometry[new])==120

for path,j in nodes[new].items():
    leaf=path.rsplit("/",1)[-1]
    i=nodes[old][path]
    a,b=old.nodes[i],new.nodes[j]
    for attr,initial in (("translation",[0,0,0]),("rotation",[0,0,0,1]),("scale",[1,1,1])):
        if attr=="rotation" and leaf.startswith("brow "):
            assert np.allclose(b.get(attr,initial),initial,atol=1e-7,rtol=0),path
        else:
            assert np.allclose(a.get(attr,initial),b.get(attr,initial),atol=1e-7,rtol=0),path
    if "mesh" not in a or leaf in edited:
        continue
    x,y=arrays(old,i),arrays(new,j)
    assert np.array_equal(x[0],y[0]),path
    assert x[1].keys()==y[1].keys() and all(np.array_equal(v,y[1][k]) for k,v in x[1].items()),path
    assert len(x[2])==len(y[2]),path
    assert all(r.keys()==s.keys() and all(np.array_equal(v,s[k]) for k,v in r.items()) for r,s in zip(x[2],y[2],strict=True)),path

def closed(tri):
    unique,inverse=np.unique(np.round(tri.reshape(-1,3),9),axis=0,return_inverse=True)
    faces=inverse.reshape(-1,3)
    boundary=Counter((int(i),int(j)) for line in faces for i,j in zip(line,np.roll(line,-1),strict=True))
    assert all(v==1 and boundary[j,i]==1 for (i,j),v in boundary.items())
    a,b,c=(unique[faces[:,i]] for i in range(3))
    volume=np.einsum("ij,ij->i",a,np.cross(b,c)).sum()/6
    assert volume>0 and np.isfinite(volume)
    assert np.all(np.linalg.norm(np.cross(b-a,c-a),axis=1)>1e-9)
    assert len(unique)-len(boundary)//2+len(faces)==2
    return {"welded_vertices":len(unique),"triangles":len(faces),"oriented_volume":float(volume)}

focus={n:path for path in geometry[new] for n in edited if path.rsplit("/",1)[-1]==n}
assert len(focus)==6
for n,path in focus.items():
    _,tri,_=geometry[new][path]
    assert not self_check(tri,hit)["unintended_transverse_pairs"],n
    record[n]=closed(tri)
focus_paths=set(focus.values())
chosen=sorted(focus_paths)
pairs=[(p,q) for p in chosen for q in sorted(geometry[new]) if p!=q and (q not in focus_paths or p<q)]

must_join={frozenset((f"eye {p} {side}",mate)) for side in ("L","R") for p,mate in (("white","face block"),("iris",f"eye white {side}"))} | {frozenset((f"brow {side}","face block")) for side in ("L","R")}
def pack(q):
    return q,q.min((0,1)),q.max((0,1))
def touches(a,b):
    return not ((a[2]<b[1]).any() or (b[2]<a[1]).any()) and bool(len(hit(a[0],b[0])[0]))

results={}
for action in new.doc["animations"]:
    clip=action["name"]
    curves={m:m.curves(clip) for m in (old,new)}
    stats={m:{p:[] for p in pairs} for m in (old,new)}
    for i,phase in enumerate(np.linspace(0,1,481)):
        weight=np.float64(2*min(phase,1-phase) if clip=="DeepBend" else 0)
        for m in (old,new):
            W=m.world(curves[m],float(phase))
            shapes={}
            for path,(idx,p,d) in geometry[m].items():
                T=W[idx]
                q=(p+weight*d if d is not None else p)@T[:3,:3].T+T[:3,3]
                shapes[path]=pack(q)

            for pair in pairs:
                if touches(shapes[pair[0]],shapes[pair[1]]):
                    stats[m][pair].append(i)
    summary={}
    for p in pairs:
        prior,next=(stats[m][p] for m in (old,new))
        must=frozenset(x.rsplit("/",1)[-1] for x in p) in must_join
        summary[" | ".join(p)]={"old_frames":prior,"new_frames":next,"added_frames":sorted(set(next)-set(prior)),
                                 "required_anatomical_join":must}
    results[clip]=summary
    print(clip,
          "added",{tuple(p.rsplit("/",1)[-1] for p in k.split(" | ")):len(v["added_frames"])
                  for k,v in summary.items() if v["added_frames"]},
          "joins",{tuple(p.rsplit("/",1)[-1] for p in k.split(" | ")):len(v["new_frames"])
                  for k,v in summary.items() if v["required_anatomical_join"]},
          flush=True)

sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
output.write_text(json.dumps({"reference_sha256":sha(reference),"runtime_sha256":sha(runtime),
 "unchanged_animation_tracks":78,"unchanged_other_meshes":114,"old_meshes":120,"new_meshes":120,
 "samples_per_clip":481,"pairs_per_clip":len(pairs),"head_shell_topology":record,"actions":results},
 indent=2)+"\n",encoding="utf-8")
