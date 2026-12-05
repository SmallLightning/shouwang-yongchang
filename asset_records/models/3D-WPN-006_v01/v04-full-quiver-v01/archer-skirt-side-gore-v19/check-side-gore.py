"""Audit the six changed coat surfaces with exact runtime geometry in seven clips."""
import hashlib
import json
from pathlib import Path
import runpy
import sys
from collections import Counter

import numpy as np

repo,reference,neutral,target,runtime,record=map(Path,sys.argv[1:])
base=repo/"asset_records/models/3D-VMD-008_v01/runtime-attachment-v01"
h=runpy.run_path(str(repo/"asset_records/models/3D-ENM-004_v01/appearance-v14-review/fit-coat-motion.py"))
pack=runpy.run_path(str(base/"equipment-follow/build-equipment-follow.py"))["fixture"]
tests=runpy.run_path(str(base/"equipped-walk-v04/check-equipped-crossings.py"))
tests["positive_control"]()
cross=tests["overlaps"]
self_check=runpy.run_path(str(Path(__file__).parent.parent/"quiver-profile-v06/check-ribbon-seams.py"))["self_check"]
src=json.loads(neutral.read_bytes())
dst=json.loads(target.read_bytes())
panels=tuple(f"{part} {s}" for part in ("front skirt panel","back skirt panel","outer skirt turn") for s in "LR")
animated=("front skirt panel L","front skirt panel R")
def read(p):
    m=object.__new__(h["Model"])
    m.doc,m.data=pack.read_glb(p)
    m.nodes=m.doc["nodes"]
    m.ids={n["name"]:i for i,n in enumerate(m.nodes)}
    m.parents={j:i for i,n in enumerate(m.nodes) for j in n.get("children",[])}
    return m

old,new=map(read,(reference,runtime))
assert old.nodes==new.nodes
assert old.doc["materials"]==new.doc["materials"] and old.doc["images"]==new.doc["images"]
def histories(m,clip,include_shape=False):
    result={}
    for ch in clip["channels"]:
        target=ch["target"]
        if not include_shape and target["path"]=="weights":
            continue
        solve=clip["samplers"][ch["sampler"]]
        result[(m.nodes[target["node"]]["name"],target["path"])]=(solve["interpolation"],
            m.acc(solve["input"]).tobytes(),m.acc(solve["output"]).tobytes())
    return result
for a,b in zip(old.doc["animations"],new.doc["animations"],strict=True):
    assert a["name"]==b["name"]
    assert histories(old,a)==histories(new,b)
    if a["name"]!="DeepBend":
        assert histories(old,a,True)==histories(new,b,True)
mesh_names={n["mesh"]:n["name"] for n in old.nodes if "mesh" in n}
assert len(mesh_names)==len(old.doc["meshes"])==len(new.doc["meshes"])==122
for i in mesh_names:
    if mesh_names[i] not in panels:
        assert old.doc["meshes"][i]==new.doc["meshes"][i]
peers={"front sash pocket fold","front sash pocket facing","back waist rise","front waist fold","waist jacket",
       "pelvic cloth","waist wrap upper edge","linen waist wrap","v05 continuous crossbody hemp",
       "short sash tab","tall sash tab","front fabric knot","quiver_body","linen_harness"}
for side in "LR":
    for part in ("upper trouser leg","outer trouser fold","lower leg","front skirt panel","back skirt panel",
                 "outer skirt turn","bare forearm","dark wrist guard"):
        peers.add(f"{part} {side}")
mesh_sources={}
curves={}
deformed={}
for m in (old,new):
    meshes={}
    shape={}
    for name in peers:
        prim,=m.doc["meshes"][m.nodes[m.ids[name]]["mesh"]]["primitives"]
        points=m.acc(prim["attributes"]["POSITION"])
        tris=m.acc(prim["indices"]).astype(int).reshape(-1,3)
        meshes[name]=(points,tris)
        if prim.get("targets"):
            d,=prim["targets"]
            shape[name]=m.acc(d["POSITION"])
    mesh_sources[m]=meshes
    deformed[m]=shape
    curves[m]=m.curves("DeepBend")
assert set(deformed[new])==set(animated)
for name in peers:
    a,b=(mesh_sources[m][name] for m in (old,new))
    assert np.array_equal(a[1],b[1])
    if name not in panels:
        assert np.array_equal(a[0],b[0])
anchor_info={}
for name in panels:
    source=next(e for e in src["elements"] if e["name"]==name)
    goal=next(e for e in dst["elements"] if e["name"]==name)
    names=list(source["vertices"])
    base_xyz=np.array([source["vertices"][k] for k in names])/16
    target_xyz=np.array([goal["vertices"][k] for k in names])/16
    data=mesh_sources[new][name][0]
    match=np.argmin(np.linalg.norm(data[:,None]-base_xyz,axis=2),axis=1)
    assert np.allclose(data,base_xyz[match],atol=1e-7)
    assert np.allclose(data+deformed[new].get(name,np.zeros_like(data)),target_xyz[match],atol=1e-7)
    mask=np.array([names[i].split("-")[1]=="0" for i in match])
    if name in animated:
        assert np.all(deformed[new][name][mask]==0)
    anchor_info[name]={"fixed_top_render_vertices":int(mask.sum())}

def weights_for_clip(m,name):
    clip=next(a for a in m.doc["animations"] if a["name"]==name)
    tracks={}
    for ch in clip["channels"]:
        tar=ch["target"]
        if tar["path"]!="weights":
            continue
        s=clip["samplers"][ch["sampler"]]
        assert s["interpolation"]=="LINEAR"
        n=m.nodes[tar["node"]]["name"]
        tracks[n]=(m.acc(s["input"]).ravel(),m.acc(s["output"]).ravel())
    return tracks

pairs=[(panel,n) for panel in panels for n in sorted(peers-{panel}) if n not in panels or panel<n]
def local_join(a,b):
    return b in {"front waist fold","waist jacket","pelvic cloth","waist wrap upper edge","linen waist wrap"} or (b in panels and a[-1]==b[-1])

all_actions={}
for clip in ["Idle","RaiseHand","BendKnee","TurnHead","Walk","CrossArms","DeepBend"]:
    motion=old.curves(clip)
    weights={m:weights_for_clip(m,clip) for m in (old,new)}
    stats={m:{pair:[] for pair in pairs} for m in (old,new)}
    own={p:[] for p in panels}
    for i,t in enumerate(np.linspace(0,1,481)):
        W=old.world(motion,float(t))
        cache={}
        for name,(vertices,faces) in mesh_sources[old].items():
            if name in panels:
                continue
            w=W[old.ids[name]]
            tri=(vertices@w[:3,:3].T+w[:3,3])[faces]
            cache[name]=(tri,tri.min(axis=(0,1)),tri.max(axis=(0,1)))
        for m in (old,new):
            at=dict(cache)
            for label in panels:
                xyz,f=mesh_sources[m][label]
                if label in weights[m]:
                    xs,ys=weights[m][label]
                    xyz=xyz+deformed[m][label]*np.interp(t,xs,ys)
                if m is new and (label in weights[m] or i==0):
                    if self_check(xyz[f],cross)["unintended_transverse_pairs"]:
                        own[label].extend((i,) if label in weights[m] else range(481))
                w=W[m.ids[label]]
                tri=(xyz@w[:3,:3].T+w[:3,3])[f]
                at[label]=(tri,tri.min(axis=(0,1)),tri.max(axis=(0,1)))
            for pair in pairs:
                (a,b,c),(x,y,z)=(at[k] for k in pair)
                if (c<y).any() or (b>z).any():
                    continue
                hit,_=cross(a,x)
                if len(hit):
                    stats[m][pair].append(i)
    findings={}
    for a,b in pairs:
        x,y=(stats[m][(a,b)] for m in (old,new))
        gains=sorted(set(y)-set(x))
        findings[a+" | "+b]={"v18":len(x),"v19":len(y),"added":len(gains),"added_indices":gains,
                              "known_join":local_join(a,b),"old_phases":x,"new_phases":y}
    all_actions[clip]={"pairs":findings,"self_crossings":own}
    print(clip,{k:(v["v18"],v["v19"],v["added"]) for k,v in findings.items() if v["added"] and not v["known_join"]},flush=True)
out={"runtime_sha256":hashlib.sha256(runtime.read_bytes()).hexdigest(),
     "reference_sha256":hashlib.sha256(reference.read_bytes()).hexdigest(),"samples_per_clip":481,
     "pairs_per_clip":len(pairs),"fixed_local_top":anchor_info,"actions":all_actions}
record.write_text(json.dumps(out,indent=2)+"\n",encoding="utf-8")

