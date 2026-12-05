
"""Compare the hem profile against all other runtime meshes through seven clips."""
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
tools=repo/"asset_records/models/3D-VMD-008_v01/runtime-attachment-v01"
fixture=runpy.run_path(str(tools/"equipment-follow/build-equipment-follow.py"))["fixture"]
rig=runpy.run_path(str(repo/"asset_records/models/3D-ENM-004_v01/appearance-v14-review/fit-coat-motion.py"))
crossings=runpy.run_path(str(tools/"equipped-walk-v04/check-equipped-crossings.py"))
crossings["positive_control"]()
hit=crossings["overlaps"]
clothes=repo/"asset_records/models/3D-WPN-006_v01/v04-full-quiver-v01"
self_test=runpy.run_path(str(clothes/"quiver-profile-v06/check-ribbon-seams.py"))["self_check"]
knot,short,long="front fabric knot","short sash tab","tall sash tab"
edited={f"{section} skirt panel {side}" for section in ("front","back") for side in "LR"}
moved_controls={"short sash follow","tall sash follow"}
allowed_nodes=set()

def read(path):
    m=object.__new__(rig["Model"])
    m.doc,m.data=fixture.read_glb(path)
    m.nodes=m.doc["nodes"]
    m.ids={n["name"]:i for i,n in enumerate(m.nodes)}
    m.parents={child:i for i,n in enumerate(m.nodes) for child in n.get("children",[])}
    return m

def hierarchy(m,j):
    name=m.nodes[j]["name"]
    return hierarchy(m,m.parents[j])+"/"+name if j in m.parents else name

def textures(m):
    output={}
    for tex in m.doc["textures"]:
        img=m.doc["images"][tex["source"]]
        view=m.doc["bufferViews"][img["bufferView"]]
        start=view.get("byteOffset",0)
        rgba=Image.open(io.BytesIO(m.data[start:start+view["byteLength"]])).convert("RGBA")
        output[tex["name"]]=hashlib.sha256(rgba.tobytes()).hexdigest()
    return output

def mesh_data(m,i):
    p,=m.doc["meshes"][m.nodes[i]["mesh"]]["primitives"]
    indices=m.acc(p["indices"]).astype(int).reshape(-1,3)
    values={k:m.acc(v) for k,v in p["attributes"].items()}
    targets=[{k:m.acc(v) for k,v in row.items()} for row in p.get("targets",[])]
    return indices,values,targets

def tracks(m):
    records={}
    for clip in m.doc["animations"]:
        for row in clip["channels"]:
            t=row["target"]
            s=clip["samplers"][row["sampler"]]
            key=(clip["name"],hierarchy(m,t["node"]),t["path"])
            records[key]=(s["interpolation"],m.acc(s["input"]).tobytes(),m.acc(s["output"]).tobytes())
    return records

old,new=map(read,(reference,runtime))
node_paths={m:{hierarchy(m,i):i for i in range(len(m.nodes))} for m in (old,new)}
assert node_paths[old].keys()==node_paths[new].keys()
assert textures(old)==textures(new) and len(textures(new))==5
track_data={m:tracks(m) for m in (old,new)}
assert track_data[old].keys()==track_data[new].keys() and len(track_data[old])==78
changed_tracks=[]
for key,entry in track_data[old].items():
    if entry==track_data[new][key]:
        continue
    assert key[1].rsplit("/",1)[-1] in moved_controls and key[2]=="translation",key
    assert entry[:2]==track_data[new][key][:2]
    changed_tracks.append(list(key))

assert not changed_tracks
tracked={old:{},new:{}}
for path,i in node_paths[old].items():
    j=node_paths[new][path]
    a,b=old.nodes[i],new.nodes[j]
    n=a["name"]
    if n not in allowed_nodes:
        assert all(np.allclose(a.get(k,initial),b.get(k,initial),atol=1e-7,rtol=0)
                   for k,initial in (("translation",[0,0,0]),("rotation",[0,0,0,1]),("scale",[1,1,1]))),path
    if "mesh" not in a:
        continue
    m0,m1=mesh_data(old,i),mesh_data(new,j)
    assert np.array_equal(m0[0],m1[0]) and m0[1].keys()==m1[1].keys(),path
    for key in m0[1]:
        if n not in edited or key not in {"POSITION","NORMAL"}:
            assert np.array_equal(m0[1][key],m1[1][key]),(path,key)
    assert len(m0[2])==len(m1[2])
    if n not in edited:
        assert all(x.keys()==y.keys() and all(np.array_equal(x[k],y[k]) for k in x)
                   for x,y in zip(m0[2],m1[2],strict=True)),path
    for m,j,mesh in ((old,i,m0),(new,j,m1)):
        f,attr,target=mesh
        verts=attr["POSITION"][f]
        difference=target[0]["POSITION"][f] if target else None
        tracked[m][path]=(j,verts,difference)
assert len(tracked[old])==len(tracked[new])==122
membership=sorted(tracked[old])
edited_paths={path for path in membership if path.rsplit("/",1)[-1] in edited}
assert len(edited_paths)==4
pairs=[(n,p) for n in sorted(edited_paths) for p in membership if n!=p and (p not in edited_paths or n<p)]
required={frozenset((p,"linen waist wrap")) for p in edited} | {frozenset((p,f"outer skirt turn {p[-1]}")) for p in edited}
summary={}
for action in old.doc["animations"]:
    clip=action["name"]
    angles={m:m.curves(clip) for m in (old,new)}
    records={m:{p:[] for p in pairs} for m in (old,new)}
    self_cross=Counter()
    for frame,t in enumerate(np.linspace(0,1,481)):
        weight=np.float64(2*min(t,1-t) if clip=="DeepBend" else 0)
        for m in (old,new):
            W=m.world(angles[m],float(t))
            placed={}
            for n,(i,rest,change) in tracked[m].items():
                cur=rest+weight*change if change is not None else rest
                if m is new and n in edited_paths and (clip=="DeepBend" or frame==0):
                    if self_test(cur,hit)["unintended_transverse_pairs"]:
                        self_cross[n]+=1
                T=W[i]
                world=cur@T[:3,:3].T+T[:3,3]
                placed[n]=(world,world.min((0,1)),world.max((0,1)))
            for p in pairs:
                (X,l,h),(Y,j,k)=(placed[n] for n in p)
                if (k<l).any() or (h<j).any():
                    continue
                if len(hit(X,Y)[0]):
                    records[m][p].append(frame)
    action_data={}
    for p in pairs:
        a,b=(records[m][p] for m in (old,new))
        gains=sorted(set(b)-set(a))
        action_data[" | ".join(p)]={"old_frames":a,"new_frames":b,"added_frames":gains,
                                   "required_connection":frozenset(n.rsplit("/",1)[-1] for n in p) in required}
    summary[clip]={"pairs":action_data,"self_crossings":dict(self_cross)}
    print(clip,
          {tuple(x.rsplit("/",1)[-1] for x in n.split(" | ")):len(v["added_frames"]) for n,v in action_data.items() if v["added_frames"]},
          {tuple(x.rsplit("/",1)[-1] for x in n.split(" | ")):len(v["new_frames"]) for n,v in action_data.items() if v["required_connection"]},
          "self",dict(self_cross),flush=True)
sha=lambda file:hashlib.sha256(file.read_bytes()).hexdigest()
output.write_text(json.dumps({"reference_sha256":sha(reference),"runtime_sha256":sha(runtime),
    "samples_per_clip":481,"pairs_per_clip":len(pairs),"unchanged_meshes":118,
    "unchanged_textures":textures(new),"changed_track_targets":changed_tracks,
    "unchanged_track_count":78-len(changed_tracks),"actions":summary},indent=2)+"\n",encoding="utf-8")
