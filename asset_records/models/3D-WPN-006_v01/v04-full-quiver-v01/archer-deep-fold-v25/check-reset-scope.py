"""Prove the clip reset appends no changes to the existing geometry or animation controls."""
import json,runpy,sys,hashlib
from pathlib import Path
import numpy as np

repo,before,after,record=map(Path,sys.argv[1:])
root=repo/"asset_records/models/3D-VMD-008_v01/runtime-attachment-v01"
pack=runpy.run_path(str(root/"equipment-follow/build-equipment-follow.py"))["fixture"]
get=runpy.run_path(str(repo/"asset_records/models/3D-ENM-004_v01/appearance-v14-review/fit-coat-motion.py"))["accessor"]
d,x=pack.read_glb(before)
n,y=pack.read_glb(after)
assert d.keys()==n.keys()
assert x==y[:len(x)]
assert all(d[k]==n[k] for k in d if k not in {"animations","accessors","bufferViews","buffers"})
assert d["accessors"]==n["accessors"][:len(d["accessors"])]
assert d["bufferViews"]==n["bufferViews"][:len(d["bufferViews"])]
changed={}
total=0
for a,b in zip(d["animations"],n["animations"],strict=True):
    assert a["name"]==b["name"]
    total+=len(a["channels"])
    if a["name"]=="DeepBend":
        assert a==b
        continue
    assert a["channels"]==b["channels"][:len(a["channels"])]
    assert a["samplers"]==b["samplers"][:len(a["samplers"])]
    peers=set()
    for c in b["channels"][len(a["channels"]):]:
        target=c["target"]
        assert target["path"]=="weights"
        node=n["nodes"][target["node"]]
        assert n["meshes"][node["mesh"]]["weights"]==[0]
        s=b["samplers"][c["sampler"]]
        assert np.array_equal(get(n,y,s["input"]).ravel(),[0,1])
        assert np.array_equal(get(n,y,s["output"]).ravel(),[0,0])
        peers.add(node["name"])
    assert peers=={"front skirt panel L","front skirt panel R","tall sash tab","short sash tab"}
    changed[a["name"]]=sorted(peers)
sha=lambda f:hashlib.sha256(f.read_bytes()).hexdigest()
record.write_text(json.dumps({"unreset_sha256":sha(before),"reset_runtime_sha256":sha(after),
    "previous_tracks_preserved":total,"new_tracks":sum(map(len,changed.values())),"explicit_neutral_morph_tracks":changed,
    "meshes_unchanged":len(n["meshes"])},indent=2)+"\n",encoding="utf-8")

