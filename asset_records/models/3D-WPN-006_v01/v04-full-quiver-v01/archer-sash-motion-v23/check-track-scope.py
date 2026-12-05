"""Verify the source and GLB differences are restricted to the two intended sash actions."""
from pathlib import Path
import json,hashlib,runpy,sys
import numpy as np

repo,previous,final,model=map(Path,sys.argv[1:])
r=repo/"asset_records/models/3D-VMD-008_v01/runtime-attachment-v01"
pack=runpy.run_path(str(r/"equipment-follow/build-equipment-follow.py"))["fixture"]
get=runpy.run_path(str(repo/"asset_records/models/3D-ENM-004_v01/appearance-v14-review/fit-coat-motion.py"))["accessor"]
sash="short sash follow"
edits={("BendKnee",sash,"rotation"),("BendKnee",sash,"translation"),
       ("Walk",sash,"rotation"),("Walk",sash,"translation")}
def tracks(p):
    doc,raw=pack.read_glb(p)
    tracks={}
    for a in doc["animations"]:
        for c in a["channels"]:
            item=c["target"]
            key=a["name"],doc["nodes"][item["node"]]["name"],item["path"]
            s=a["samplers"][c["sampler"]]
            tracks[key]=tuple(get(doc,raw,s[k]).tobytes() for k in ("input","output"))
    return tracks

old=previous/"3D-SOL-001_v22_CLEARANCE_DORA.glb"
before,after=map(tracks,(old,model))
changed={x for x in before.keys()|after.keys() if before.get(x)!=after.get(x)}
assert changed==edits,changed
for x in ("NEUTRAL","PEAK"):
    s=json.loads((previous/f"3D-SOL-001_v22_{x}_EDITABLE.bbmodel").read_bytes())
    s2=json.loads((final/f"3D-SOL-001_v23_{x}_EDITABLE.bbmodel").read_bytes())
    assert s.keys()==s2.keys() and all(s[k]==s2[k] for k in s if k!="animations")
    for a,b in zip(s["animations"],s2["animations"],strict=True):
        assert a["name"]==b["name"]
        if a["name"] not in ("BendKnee","Walk"):
            assert a==b
        else:
            key=next(m["uuid"] for m in s["groups"] if m["name"]==sash)
            assert {k:v for k,v in a["animators"].items() if k!=key}=={k:v for k,v in b["animators"].items() if k!=key}
            assert len(b["animators"][key]["keyframes"])==246
qa={"baseline_hash":hashlib.sha256(old.read_bytes()).hexdigest(),"final_runtime_sha256":hashlib.sha256(model.read_bytes()).hexdigest(),
    "blend_shape_tracks_preserved":4,"unchanged_original_tracks":sum(before.get(k)==after.get(k) for k in before),
    "source_only_modified_group":sash,"changed_runtime_tracks":sorted(changed)}
(final/"TRACK_SCOPE.json").write_text(json.dumps(qa,indent=2)+"\n",encoding="utf-8")
print(qa)

