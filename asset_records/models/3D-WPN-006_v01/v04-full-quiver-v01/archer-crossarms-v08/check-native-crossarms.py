"""Check native arm clearance, exact asset parity and paired Dora captures."""
from collections import Counter
import hashlib
import json
from pathlib import Path
import re
import runpy
import sys
import numpy as np
from PIL import Image

repo, old_source, old_glb, out=map(Path,sys.argv[1:])
new_source=out/"3D-SOL-001_v08_CROSSARMS_EDITABLE.bbmodel"
new_glb=out/"3D-SOL-001_v08_CROSSARMS_NATIVE.glb"
pose=runpy.run_path(str(Path(__file__).with_name("pose-clearance.py")))
first,second=(pose["Scene"](repo,p) for p in (old_glb,new_glb))
def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()
source_a,source_b=(json.loads(p.read_bytes()) for p in (old_source,new_source))
for key in source_a.keys()-{"animations"}:
    assert source_a[key]==source_b[key],key
clip_names=[clip["name"] for clip in source_a["animations"]]
assert clip_names==[clip["name"] for clip in source_b["animations"]]
for a,b in zip(source_a["animations"],source_b["animations"],strict=True):
    if a["name"]!="CrossArms":
        assert a==b
        continue
    assert a["animators"].keys()==b["animators"].keys()
    for key,bone in b["animators"].items():
        assert a["animators"][key]["keyframes"][0]==bone["keyframes"][0]
        assert a["animators"][key]["keyframes"][-1]==bone["keyframes"][-1]

old,new=first.model,second.model
for key in ("asset","nodes","meshes","materials","textures","samplers"):
    assert old.doc[key]==new.doc[key],key
assert not new.doc.get("skins")
assert len(new.doc["meshes"])==122
def get_image(m,j):
    info=m.doc["bufferViews"][m.doc["images"][j]["bufferView"]]
    start=info.get("byteOffset",0)
    return m.data[start:start+info["byteLength"]]
for i in range(len(old.doc["images"])):
    assert get_image(old,i)==get_image(new,i),i
for a,b in zip(old.doc["meshes"],new.doc["meshes"],strict=True):
    for ap,bp in zip(a["primitives"],b["primitives"],strict=True):
        slots=tuple(ap["attributes"])+("indices",)
        for name in slots:
            ixA=ap["indices"] if name=="indices" else ap["attributes"][name]
            ixB=bp["indices"] if name=="indices" else bp["attributes"][name]
            assert np.array_equal(old.acc(ixA),new.acc(ixB)),name

def track_set(m,label):
    clip,=(a for a in m.doc["animations"] if a["name"]==label)
    output={}
    for chan in clip["channels"]:
        target=chan["target"]
        sampler=clip["samplers"][chan["sampler"]]
        output[(m.nodes[target["node"]]["name"],target["path"])]=(
          sampler.get("interpolation","LINEAR"),m.acc(sampler["input"]).tobytes(),
          m.acc(sampler["output"]).tobytes())
    return output

for clip in clip_names:
    ta,tb=(track_set(m,clip) for m in (old,new))
    if clip=="CrossArms":
        assert set(ta)==set(tb)=={(name,"rotation") for name in pose["joints"]}
        assert all(ta[k]!=tb[k] for k in ta)
    else:
        assert ta==tb,clip

data=json.loads((out/"POSE_CANDIDATE.json").read_bytes())
keys=(0,.235,.5,.765,1)
for i,n in enumerate(data["joints"]):
    time,quats=second.original[n]
    assert np.allclose(time,keys,atol=1e-7)
    expected=np.array([pose["quat"](value) for value in
        ([0,0,0],data["middle"][i],data["peak"][i],data["middle"][i],[0,0,0])])
    assert np.max(np.abs(expected-quats))<2e-6,(n,expected,quats)

def cross_w(m,t):
    return m.world(m.curves("CrossArms"),t)
def baseline_match(scene,model):
    for t in (0,.079,.235,.317,.5,.765,.953,1):
        w=cross_w(model,t)
        _,h,e=scene.placed(scene.original,t)
        for side in "LR":
            assert np.max(np.abs(h[side]-w[model.ids["Hand"+side]][:3,3]))<1e-8
            assert np.max(np.abs(e[side]-w[model.ids["Forearm"+side]][:3,3]))<1e-8
baseline_match(first,old)
baseline_match(second,new)
for t in (0,1):
    va,vb=(cross_w(m,t) for m in (old,new))
    assert all(np.array_equal(va[i],vb[i]) for i in va)

expected_seams={("olive sleeve L","upper shoulder drape"),
                ("olive sleeve R","upper shoulder drape")}
samples=961
def sweep(scene):
    counts,severity,idx=scene.sweep(scene.original,samples)
    assert all(k in counts for k in expected_seams)
    return counts,severity,idx
def dict_keys(values):
    return {"|".join(k):v for k,v in sorted(values.items())}
def description(scene,t):
    stats,hand,elbow=scene.crossings(scene.original,t)
    arms,_,_=scene.placed(scene.original,t)
    left=arms["palm L"].reshape(-1,3)
    right=arms["palm R"].reshape(-1,3)
    return {"hand_pivots_bb":{n:(v*16).tolist() for n,v in hand.items()},
       "elbow_bb":{n:(v*16).tolist() for n,v in elbow.items()},
       "left_palm_most_right_x_bb":float(left[:,0].max()*16),
       "right_palm_most_left_x_bb":float(right[:,0].min()*16),
       "other_intersections":dict_keys({k:v for k,v in stats.items() if k not in expected_seams}),
       "remaining_seam_triangle_pairs":dict_keys({k:v for k,v in stats.items() if k in expected_seams})}

a,b=(sweep(s) for s in (first,second))
assert any(k not in expected_seams for k in a[0])
pre=description(first,.5)
post=description(second,.5)
assert post["left_palm_most_right_x_bb"]>0 and post["right_palm_most_left_x_bb"]<0
summary={"samples":samples,"interval_sec":[0,1],"epsilon":1e-7,"native_model_sha256":sha(new_glb),
 "native_source_sha256":sha(new_source),"paired_shoulder_seams":dict_keys({k:b[0][k] for k in expected_seams}),
 "v07":{key:dict_keys(value) for key,value in zip(("phase_counts","triangle_pair_totals","sample_indices"),a)},
 "v08":{key:dict_keys(value) for key,value in zip(("phase_counts","triangle_pair_totals","sample_indices"),b)},
 "v08_nonseam":dict_keys({k:v for k,v in b[0].items() if k not in expected_seams}),
 "additional_pair_samples":dict_keys({k:sorted(set(v)-set(a[2].get(k,[]))) for k,v in b[2].items()
    if k not in expected_seams and set(v)-set(a[2].get(k,[]))}),
 "old_at_half":pre,"new_at_half":post,"unchanged_clips":[c for c in clip_names if c!="CrossArms"]}
print("old cuff, torso and guard phases",summary["v07"]["phase_counts"],flush=True)
print("new excluding shoulder seams",summary["v08_nonseam"],flush=True)

poses={}
frames={}
for line in (out/"DORA_CROSSARMS.txt").read_text(encoding="utf-8-sig").splitlines():
    match=re.search(r"\[CROSSARM\] POSE (\S+) (\S+) (\S+) (\S+)",line)
    if match:
        name,clip,t,mode=match.groups()
        poses[name]={"clip":clip,"time":float(t),"mode":mode}
    match=re.search(r"\[CROSSARM\] FRAME (\S+) (\S+) 1280x720",line)
    if match:
        name,t=match.groups()
        file=out/"frames"/(name+".png")
        frames[name]={"capture_time":float(t),"sha256":sha(file)}
assert len(poses)==len(frames)==22 and poses.keys()==frames.keys()
pairs={}
for label in sorted({n.rsplit("_",1)[0] for n in poses}):
    k1,k2=label+"_OLD",label+"_NEW"
    assert poses[k1]["clip"]==poses[k2]["clip"] and poses[k1]["time"]==poses[k2]["time"]
    arr=[np.asarray(Image.open(out/"frames"/(k+".png")).convert("RGB")) for k in (k1,k2)]
    assert arr[0].shape==arr[1].shape==(720,1280,3)
    pixel_count=int(np.count_nonzero(np.any(arr[0]!=arr[1],axis=2)))
    assert (pixel_count==0)==(label in ("IDLE","WALK"))
    pairs[label]={"phase":poses[k1]["time"],"different_pixels":pixel_count,"clip":poses[k1]["clip"]}
    if poses[k1]["clip"]=="CrossArms":
        pairs[label]["actual_native_phase_geometry"]=description(second,poses[k1]["time"])
summary.update({"native_capture_pairs":pairs,"native_frames":frames})
(out/"NATIVE_CROSSARMS_RESULTS.json").write_text(json.dumps(summary,indent=2)+"\n",encoding="utf-8")
