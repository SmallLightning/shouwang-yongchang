"""Audit the front drape and adjacent meshes with exact runtime geometry in seven clips."""
import hashlib
import io
import json
from pathlib import Path
import runpy
import sys
from collections import Counter

import numpy as np
from PIL import Image

repo,reference,neutral,target,runtime,record=map(Path,sys.argv[1:])
base=repo/"asset_records/models/3D-VMD-008_v01/runtime-attachment-v01"
h=runpy.run_path(str(repo/"asset_records/models/3D-ENM-004_v01/appearance-v14-review/fit-coat-motion.py"))
pack=runpy.run_path(str(base/"equipment-follow/build-equipment-follow.py"))["fixture"]
tests=runpy.run_path(str(base/"equipped-walk-v04/check-equipped-crossings.py"))
tests["positive_control"]()
cross=tests["overlaps"]
self_check=runpy.run_path(str(repo/"asset_records/models/3D-WPN-006_v01/v04-full-quiver-v01/quiver-profile-v06/check-ribbon-seams.py"))["self_check"]
src=json.loads(neutral.read_bytes())
dst=json.loads(target.read_bytes())
coat=tuple(f"{part} {s}" for part in ("front skirt panel","back skirt panel","outer skirt turn") for s in "LR")
animated=("front skirt panel L","front skirt panel R","short sash tab","tall sash tab")
ribbons=("short sash tab","tall sash tab")
panels=(*coat,*ribbons)
edited={"front skirt panel L","front skirt panel R"}
def read(p):
    m=object.__new__(h["Model"])
    m.doc,m.data=pack.read_glb(p)
    m.nodes=m.doc["nodes"]
    m.ids={n["name"]:i for i,n in enumerate(m.nodes)}
    m.parents={j:i for i,n in enumerate(m.nodes) for j in n.get("children",[])}
    return m

old,new=map(read,(reference,runtime))
from collections import Counter
def path(m,i):
    n=m.nodes[i]["name"]
    return path(m,m.parents[i])+"/"+n if i in m.parents else n
def node_paths(m):
    paths={path(m,i):i for i in range(len(m.nodes))}
    assert len(paths)==len(m.nodes)
    return paths
old_paths,new_paths=map(node_paths,(old,new))
assert old_paths.keys()==new_paths.keys()
def images(m):
    mapped={}
    for v in m.doc["textures"]:
        image=m.doc["images"][v["source"]]
        loc=m.doc["bufferViews"][image["bufferView"]]
        p=loc.get("byteOffset",0)
        a=np.asarray(Image.open(io.BytesIO(m.data[p:p+loc["byteLength"]])).convert("RGBA"))
        mapped[v["name"]]=(list(a.shape[:2]),hashlib.sha256(a.tobytes()).hexdigest(),int(a[...,3].max()))
    return mapped
before_images,after_images=map(images,(old,new))
assert before_images==after_images and len(before_images)==5
assert all(v[-1]>0 for v in after_images.values())
mesh_attr_max={}
for p,i in old_paths.items():
    lhs=old.nodes[i]
    rhs=new.nodes[new_paths[p]]
    assert lhs.keys()==rhs.keys()
    for k in ("translation","rotation","scale"):
        if k in lhs:
            assert np.allclose(lhs[k],rhs[k],atol=1e-8,rtol=0)
    if "mesh" not in lhs:
        continue
    a,=old.doc["meshes"][lhs["mesh"]]["primitives"]
    b,=new.doc["meshes"][rhs["mesh"]]["primitives"]
    assert np.array_equal(old.acc(a["indices"]),new.acc(b["indices"]))
    assert a["attributes"].keys()==b["attributes"].keys()
    for k in a["attributes"]:
        ra=old.acc(a["attributes"][k]); rb=new.acc(b["attributes"][k])
        d=float(np.max(np.abs(ra-rb)))
        mesh_attr_max[k]=max(mesh_attr_max.get(k,0),d)
        if lhs["name"] not in ribbons or k not in {"POSITION","NORMAL"}:
            assert d<3e-5,(p,k,d)
    if a.get("targets"):
        assert len(a["targets"])==len(b["targets"])==1
        ap=old.acc(a["targets"][0]["POSITION"]);bp=new.acc(b["targets"][0]["POSITION"])
        if lhs["name"] not in edited:
            assert np.allclose(ap,bp,atol=1e-7,rtol=0)
assert len(old.doc["meshes"])==len(new.doc["meshes"])==122
peers={"front sash pocket fold","front sash pocket facing","back waist rise","front waist fold","waist jacket",
       "pelvic cloth","waist wrap upper edge","linen waist wrap","v05 continuous crossbody hemp",
       "short sash tab","tall sash tab","front fabric knot","quiver_body","linen_harness","bow_grip","bow_stepped_body","bow_visual_string"}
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
    if name not in ribbons:
        assert np.allclose(a[0],b[0],atol=1e-7,rtol=0)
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
    if name in animated and name not in ribbons:
        assert np.all(deformed[new][name][mask]==0)
    if name not in ribbons:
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
    return (a in coat and (b in {"front waist fold","waist jacket","pelvic cloth","waist wrap upper edge","linen waist wrap"}
            or (b in coat and a[-1]==b[-1]))) or (a in ribbons and b in {"front fabric knot","linen waist wrap"})

all_actions={}
pose_delta={}
for clip in ["Idle","RaiseHand","BendKnee","TurnHead","Walk","CrossArms","DeepBend"]:
    motion={m:m.curves(clip) for m in (old,new)}
    weights={m:weights_for_clip(m,clip) for m in (old,new)}
    stats={m:{pair:[] for pair in pairs} for m in (old,new)}
    own={p:[] for p in panels}
    for i,t in enumerate(np.linspace(0,1,481)):
        W={m:m.world(motion[m],float(t)) for m in (old,new)}
        local_diff=max(float(np.max(np.abs(W[old][i]-W[new][new_paths[p]]))) for p,i in old_paths.items() )
        pose_delta[clip]=max(pose_delta.get(clip,0.),local_diff)
        assert local_diff<1e-5
        for m in (old,new):
            at={}
            for label in peers:
                xyz,f=mesh_sources[m][label]
                if label in weights[m]:
                    xs,ys=weights[m][label]
                    xyz=xyz+deformed[m][label]*np.interp(t,xs,ys)
                if m is new and label in panels and ((clip=="DeepBend" and label in weights[m]) or i==0):
                    if self_check(xyz[f],cross)["unintended_transverse_pairs"]:
                        own[label].extend((i,) if label in weights[m] else range(481))
                w=W[m][m.ids[label]]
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
        findings[a+" | "+b]={"previous":len(x),"candidate":len(y),"added":len(gains),"added_indices":gains,
                              "known_join":local_join(a,b),"old_phases":x,"new_phases":y}
    all_actions[clip]={"pairs":findings,"self_crossings":own}
    changed_counts={k:(v["previous"],v["candidate"],v["added"]) for k,v in findings.items() if not v["known_join"] and (v["previous"]!=v["candidate"] or v["added"])}
    print(clip,"external",changed_counts,"self",{k:len(v) for k,v in own.items() if v},flush=True)
out={"runtime_sha256":hashlib.sha256(runtime.read_bytes()).hexdigest(),
     "reference_sha256":hashlib.sha256(reference.read_bytes()).hexdigest(),"samples_per_clip":481,
     "pairs_per_clip":len(pairs),"fixed_local_top":anchor_info,"actions":all_actions,
     "max_pose_matrix_component_delta":pose_delta,"max_mesh_component_delta":mesh_attr_max,
     "decoded_textures_RGBA_sha256":after_images}
record.write_text(json.dumps(out,indent=2)+"\n",encoding="utf-8")

