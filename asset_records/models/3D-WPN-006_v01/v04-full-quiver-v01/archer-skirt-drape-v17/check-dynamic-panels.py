"""Audit both animated panels using the actual position accessors and original rig motion."""
import hashlib
import json
from pathlib import Path
import runpy
import sys

import numpy as np

repo,reference,neutral,target,runtime,record=map(Path,sys.argv[1:])
base=repo/"asset_records/models/3D-VMD-008_v01/runtime-attachment-v01"
h=runpy.run_path(str(repo/"asset_records/models/3D-ENM-004_v01/appearance-v14-review/fit-coat-motion.py"))
pack=runpy.run_path(str(base/"equipment-follow/build-equipment-follow.py"))["fixture"]
tests=runpy.run_path(str(base/"equipped-walk-v04/check-equipped-crossings.py"))
tests["positive_control"]()
cross=tests["overlaps"]
self_check=runpy.run_path(str(record.parent.parent/"quiver-profile-v06/check-ribbon-seams.py"))["self_check"]
src=json.loads(neutral.read_bytes())
dst=json.loads(target.read_bytes())
panels=("front skirt panel L","front skirt panel R")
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
assert set(deformed[new])==set(panels)
for name in peers:
    a,b=(mesh_sources[m][name] for m in (old,new))
    assert all(np.array_equal(v,w) for v,w in zip(a,b,strict=True))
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
    assert np.allclose(data+deformed[new][name],target_xyz[match],atol=1e-7)
    mask=np.array([names[i].split("-")[1]=="0" for i in match])
    assert np.all(deformed[new][name][mask]==0)
    anchor_info[name]={"fixed_top_render_vertices":int(mask.sum())}

def weight_curves(m):
    clip=next(a for a in m.doc["animations"] if a["name"]=="DeepBend")
    tracks={}
    for ch in clip["channels"]:
        tar=ch["target"]
        if tar["path"]!="weights":
            continue
        s=clip["samplers"][ch["sampler"]]
        assert s["interpolation"]=="LINEAR"
        name=m.nodes[tar["node"]]["name"]
        tracks[name]=(m.acc(s["input"]).ravel(),m.acc(s["output"]).ravel())
    return tracks

pairs=[(panel,n) for panel in panels for n in sorted(peers-{panel}) if n not in panels or panel< n]
stats={}
for m in (old,new):
    weight=weight_curves(m)
    assert set(weight)==set(deformed[m])
    rows={pair:[] for pair in pairs}
    own={p:[] for p in panels}
    for i,t in enumerate(np.linspace(0,1,481)):
        W=m.world(curves[m],float(t))
        at={}
        for label,(data,f) in mesh_sources[m].items():
            moved=data
            if label in weight:
                xs,ys=weight[label]
                moved=moved+deformed[m][label]*np.interp(t,xs,ys)
                if m is new and self_check(moved[f],cross)["unintended_transverse_pairs"]:
                    own[label].append(i)
            w=W[m.ids[label]]
            tri=(moved@w[:3,:3].T+w[:3,3])[f]
            at[label]=(tri,tri.min(axis=(0,1)),tri.max(axis=(0,1)))
        for pair in pairs:
            (a,b,c),(x,y,z)=(at[k] for k in pair)
            if (c<y).any() or (b>z).any():
                continue
            hit,_=cross(a,x)
            if len(hit):
                rows[pair].append(i)
    stats[m]=rows
for p in panels:
    anchor_info[p]["self_crossing_phases"]=own[p]

local_targets={"front waist fold","waist jacket","pelvic cloth","waist wrap upper edge","linen waist wrap"}
check={}
for a,b in pairs:
    x,y=(stats[m][(a,b)] for m in (old,new))
    ns=sorted(set(y)-set(x))
    local=b in local_targets or b.replace("front skirt panel","outer skirt turn")==f"outer skirt turn {a[-1]}" or b==f"back skirt panel {a[-1]}"
    check[a+" | "+b]={"v16":len(x),"v17":len(y),"added":len(ns),"added_indices":ns,"join_peer":local,
                     "old_phases":x,"candidate_phases":y}
    if len(x)!=len(y) or ns:
        print(a,b,len(x),len(y),len(ns), "join" if local else "screen",flush=True)
result={"runtime_sha256":hashlib.sha256(runtime.read_bytes()).hexdigest(),
        "reference_sha256":hashlib.sha256(reference.read_bytes()).hexdigest(),
        "sampled_clip":"DeepBend","samples":481,"compared_mesh_pairs":len(pairs),"panels":anchor_info,
        "surface_crossings":check}
record.write_text(json.dumps(result,indent=2)+"\n",encoding="utf-8")

