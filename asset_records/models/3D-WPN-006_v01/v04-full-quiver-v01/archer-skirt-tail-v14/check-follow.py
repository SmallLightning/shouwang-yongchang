"""Audit v14's actual meshes, full rig preservation, and changed-part clearance."""
from collections import Counter
import hashlib
import json
from pathlib import Path
import re
import runpy
import sys
import numpy as np
from PIL import Image

repo, old_doc, old_glb, out=map(Path,sys.argv[1:5])
new_doc=out/"3D-SOL-001_v14_FOLLOW_EDITABLE.bbmodel"
new_glb=out/"3D-SOL-001_v14_FOLLOW_DORA.glb"
r=repo/"asset_records/models/3D-VMD-008_v01/runtime-attachment-v01"
helpers=runpy.run_path(str(repo/"asset_records/models/3D-ENM-004_v01/appearance-v14-review/fit-coat-motion.py"))
pack=runpy.run_path(str(r/"equipment-follow/build-equipment-follow.py"))["fixture"]
tests=runpy.run_path(str(r/"equipped-walk-v04/check-equipped-crossings.py"))
tests["positive_control"]()
hit=tests["overlaps"]
changed=frozenset(("front skirt panel L","front skirt panel R","back skirt panel R","short sash tab","tall sash tab"))
self_check=runpy.run_path(str(out.parent/"quiver-profile-v06/check-ribbon-seams.py"))["self_check"]

def sha(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()

def load(p):
    m=object.__new__(helpers["Model"])
    m.doc,m.data=pack.read_glb(p)
    m.nodes=m.doc["nodes"]
    m.parents={child:i for i,item in enumerate(m.nodes) for child in item.get("children",[])}
    m.ids={item["name"]:i for i,item in enumerate(m.nodes)}
    assert not m.doc.get("skins")
    return m

def tracks(m,clip):
    result={}
    for channel in clip["channels"]:
        target=channel["target"]
        s=clip["samplers"][channel["sampler"]]
        result[(m.nodes[target["node"]]["name"],target["path"])]=(
          s.get("interpolation","LINEAR"),m.acc(s["input"]).tobytes(),m.acc(s["output"]).tobytes())
    return result

def read_mesh(m,i):
    return [{**{key:m.acc(ix) for key,ix in p["attributes"].items()},
        "indices":m.acc(p["indices"]).astype(int).reshape(-1,3),"material":p["material"]}
        for p in m.doc["meshes"][m.nodes[i]["mesh"]]["primitives"]]

src_a,src_b=(json.loads(p.read_bytes()) for p in (old_doc,new_doc))
for k in src_a.keys()-{"groups","outliner","animations"}:
    assert src_a[k]==src_b[k],k
assert src_b["groups"][:len(src_a["groups"])]==src_a["groups"]
meta=json.loads((out/"FOLLOW_EXPORT.json").read_bytes())
group_labels=set(meta["added_render_groups"].values())
source_ids={g["uuid"] for g in src_b["groups"] if g["name"] in group_labels}
def unwrap(seq):
    children=[]
    for item in seq:
        if isinstance(item,dict):
            values=unwrap(item["children"])
            if item["uuid"] in source_ids:
                children.extend(values)
            else:
                children.append({**item,"children":values})
        else:
            children.append(item)
    return children
assert unwrap(src_b["outliner"])==src_a["outliner"]
for a,b in zip(src_a["animations"],src_b["animations"],strict=True):
    assert {k:v for k,v in a.items() if k!="animators"}=={k:v for k,v in b.items() if k!="animators"}
    assert a["animators"]=={x:y for x,y in b["animators"].items() if x not in source_ids}
old,new=load(old_glb),load(new_glb)
assert len(old.doc["meshes"])==len(new.doc["meshes"])==122
assert old.doc["meshes"]==new.doc["meshes"]
assert bytes(new.data[:len(old.data)])==bytes(old.data)
assert len(new.nodes)==len(old.nodes)+len(group_labels)
aliases={i:node["children"][0] for i,node in enumerate(new.nodes) if node["name"] in group_labels}
for i,(a,b) in enumerate(zip(old.nodes,new.nodes)):
    prop=dict(b)
    if "children" in prop:
        prop["children"]=[aliases.get(n,n) for n in prop["children"]]
    if a["name"] in changed:
        wrapper=new.nodes[new.parents[i]]
        assert wrapper["children"]==[i]
        prop["translation"]=wrapper["translation"]
    assert a==prop,(i,a,prop)
for c,d in zip(old.doc["animations"],new.doc["animations"],strict=True):
    assert c["name"]==d["name"] and tracks(old,c)=={k:v for k,v in tracks(new,d).items() if k[0] not in group_labels},c["name"]
rest1,rest2=(m.world({},0) for m in (old,new))
assert all(np.allclose(rest1[i],rest2[i],atol=1e-12) for i in rest1)
clips=[clip["name"] for clip in new.doc["animations"]]
assert old.doc["materials"]==new.doc["materials"]
def image_bytes(m, image):
    view=m.doc["bufferViews"][image["bufferView"]]
    off=view.get("byteOffset",0)
    return m.data[off:off+view["byteLength"]]
assert all(image_bytes(old,x)==image_bytes(new,y)
           for x,y in zip(old.doc["images"],new.doc["images"],strict=True))

raw={m:{} for m in (old,new)}
topo={}
names={}
for i,n in enumerate(old.nodes):
    if "mesh" not in n:
        continue
    label=n["name"]
    if label in ("palm","thumb"):
        current=i
        while old.nodes[current]["name"] not in ("HandL","HandR"):
            current=old.parents[current]
        label+=" "+old.nodes[current]["name"][-1]
    names[i]=label
    a,b=(read_mesh(m,i) for m in (old,new))
    for x,y in zip(a,b,strict=True):
        assert x.keys()==y.keys() and all(np.array_equal(x[k],y[k]) for k in x),label
    for m,data in ((old,a),(new,b)):
        raw[m][i]=np.concatenate([part["POSITION"][part["indices"]] for part in data])

# Retain dependent local join pairs in a separate table, including original fixed shoulder field.
role_names=(
  "chest jacket","upper shoulder drape","waist jacket","front waist fold","back waist rise",
  "linen waist wrap","waist wrap upper edge","short linen collar","cross linen collar","rear neck piping",
  "inset neckline","neck","face block","chin","ear left","ear right","v05 continuous crossbody hemp",
  "front sash pocket facing","rear sash pocket facing","front fabric knot","tall sash tab","short sash tab",
  "quiver_body","linen_harness","bow_stepped_body","bow_grip","bow_visual_string",
)+tuple(f"arrow_slot_{i}" for i in range(1,6))+tuple(
    f"{label} {s}" for label in ("olive sleeve","shoulder sleeve facet","shoulder roll","folded linen hem",
        "bare forearm","dark wrist guard","guard upper rim","guard lower rim","palm","thumb",
        "front skirt panel","back skirt panel","outer skirt turn","upper trouser leg",
        "outer trouser fold","lower leg","cuffed trouser hem","ankle wrap") for s in "LR")+(
        "pelvic cloth","front sash pocket fold","rear sash pocket fold")
allowed=set()
def permit(a,b):
    allowed.add(frozenset((a,b)))
for s in "LR":
    # Neighboring surfaces, recorded individually.
    for a,b in (("upper shoulder drape","olive sleeve "+s),("upper shoulder drape","shoulder roll "+s),
                ("upper shoulder drape","shoulder sleeve facet "+s),("shoulder roll "+s,"olive sleeve "+s),
                ("shoulder roll "+s,"shoulder sleeve facet "+s),("shoulder roll "+s,"chest jacket"),
                ("shoulder sleeve facet "+s,"olive sleeve "+s),("bare forearm "+s,"folded linen hem "+s),
                ("folded linen hem "+s,"olive sleeve "+s),("folded linen hem "+s,"shoulder sleeve facet "+s),
                ("bare forearm "+s,"olive sleeve "+s),("bare forearm "+s,"dark wrist guard "+s),
                ("bare forearm "+s,"guard upper rim "+s),("bare forearm "+s,"guard lower rim "+s),
                ("bare forearm "+s,"palm "+s),("bare forearm "+s,"thumb "+s)):
        permit(a,b)
for k in ("chest jacket","neck","short linen collar","cross linen collar","rear neck piping","inset neckline"):
    permit("upper shoulder drape",k)
for s in "LR":
    skirt=("front skirt panel "+s,"back skirt panel "+s,"outer skirt turn "+s)
    for i,n in enumerate(skirt):
        for other in (*skirt[i+1:],"pelvic cloth","linen waist wrap","waist wrap upper edge"):
            permit(n,other)
for tail in ("short sash tab","tall sash tab"):
    for part in ("front fabric knot","linen waist wrap"):
        permit(tail,part)
pairs=[]
for i,a in names.items():
    if a not in changed:
        continue
    for j,b in names.items():
        if i==j or b not in role_names or b in changed and j<i:
            continue
        local=frozenset((a,b)) in allowed
        pairs.append((i,j,a+"|"+b,local))
targets=set(i for i,j,k,l in pairs)|set(j for i,j,k,l in pairs)
samples=481

def phase_set(m,clip):
    pairs_active=[v for v in pairs if clip in ("Idle","Walk") or not names[v[0]].startswith("bow_") and not names[v[1]].startswith("bow_")]
    curve=m.curves(clip)
    events={}
    totals=Counter()
    local_keys={k for _,_,k,local in pairs_active if local}
    for j,t in enumerate(np.linspace(0,1,samples)):
        w=m.world(curve,float(t))
        poses={}
        bounds={}
        for i in targets:
            transform=w[i]
            tri=raw[m][i]@transform[:3,:3].T+transform[:3,3]
            poses[i]=tri
            bounds[i]=(tri.min(axis=(0,1)),tri.max(axis=(0,1)))
        for i,k,label,_ in pairs_active:
            a,b=bounds[i],bounds[k]
            if np.any(a[0]>b[1]+1e-7) or np.any(b[0]>a[1]+1e-7):
                continue
            h,_=hit(poses[i],poses[k])
            if len(h):
                events.setdefault(label,set()).add(j)
                totals[label]+=len(h)
    return events,totals,local_keys

motion={}
for clip in clips:
    prev,prev_total,local=phase_set(old,clip)
    now,now_total,_=phase_set(new,clip)
    gains={k:sorted(v-prev.get(k,set())) for k,v in now.items() if v-prev.get(k,set())}
    motion[clip]={"samples":samples,
        "local_interfaces":sorted(local),
        "v12_phase_counts":{k:len(v) for k,v in sorted(prev.items())},
        "v14_phase_counts":{k:len(v) for k,v in sorted(now.items())},
        "v12_triangle_pairs":dict(sorted(prev_total.items())),"v14_triangle_pairs":dict(sorted(now_total.items())),
        "test_pair_count":len(pairs),
        "new_phase_indices_at_other_pairs":{k:v for k,v in sorted(gains.items()) if k not in local},
        "new_phase_counts_at_local_pairs":{k:len(v) for k,v in sorted(gains.items()) if k in local}}
    pants={k for k in (*prev,*now) if "trouser" in k}
    print(clip,"external new",{k:len(v) for k,v in gains.items() if k not in local},
          "trouser intersections",{k:[len(prev.get(k,())),len(now.get(k,()))] for k in sorted(pants)},flush=True)

raw_report={"source_sha256":sha(new_doc),"native_sha256":sha(new_glb),"same_clips":clips,
  "mesh_count":122,"unchanged_meshes":122,"motion_adjusted_meshes":sorted(changed),"motion":motion}
(out/"FOLLOW_GEOMETRY.json").write_text(json.dumps(raw_report,indent=2)+"\n",encoding="utf-8")

if "--geometry-only" in sys.argv:
    sys.exit()

poses={}
files={}
for line in (out/"DORA_FOLLOW.txt").read_text(encoding="utf-8-sig").splitlines():
    m=re.search(r"\[FOLLOW\] POSE (\S+) (\S+) (\S+) (\S+)",line)
    if m:
        key,clip,t,tag=m.groups()
        poses[key]={"clip":clip,"t":float(t),"variant":tag}
    m=re.search(r"\[FOLLOW\] FRAME (\S+) (\S+) (\d+)x(\d+)",line)
    if m:
        key,clock,w,h=m.groups()
        files[key]={"clock":float(clock),"viewport_size":[int(w),int(h)],
                    "size":list(Image.open(out/"frames"/(key+".png")).size),
                    "sha256":sha(out/"frames"/(key+".png"))}
assert files.keys()==poses.keys() and len(poses)==22
adjacent={}
for label in sorted({n.rsplit("_",1)[0] for n in poses}):
    a,b=label+"_OLD",label+"_NEW"
    assert abs(poses[a]["t"]-poses[b]["t"])<0.0001 and poses[a]["clip"]==poses[b]["clip"]
    pics=[np.asarray(Image.open(out/"frames"/(x+".png")).convert("RGB")) for x in (a,b)]
    py,px=np.where(np.any(pics[0]!=pics[1],axis=2))
    width,height=files[b]["size"]
    assert files[a]["size"]==[width,height]
    assert pics[0].shape==pics[1].shape==(height,width,3)
    if label=="IDLE":
        assert not len(px),label
    box=[int(x) for x in (px.min(),py.min(),px.max(),py.max())] if len(px) else []
    adjacent[label]={"pose":poses[b],"changed_pixels":len(px),"box":box}
(out/"FOLLOW_CAPTURES.json").write_text(json.dumps({"same_pose":adjacent,"native_frames":files},
    indent=2)+"\n",encoding="utf-8")

