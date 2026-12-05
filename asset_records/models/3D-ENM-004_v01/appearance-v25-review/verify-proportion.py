
from hashlib import sha256
import json
import os
from pathlib import Path
import runpy

import numpy as np

a = Path(os.environ["YC_ASSET"])
t = Path(os.environ["YC_TRIAL"])
z = runpy.run_path(str(a/"appearance-v14-review/ground-walk.py"))
h = runpy.run_path(str(a/"appearance-v14-review/fit-coat-motion.py"))
p = runpy.run_path(str(a/"appearance-v18-review/verify-continuous-clearance.py"))
old = a/"appearance-v24-review/character.glb"
new = t/"character.glb"
d0,b0 = z["glb"](old)
d1,b1 = z["glb"](new)
c0,c1 = z["exported_curves"](d0,b0),z["exported_curves"](d1,b1)
assert c0.keys() == c1.keys()
changed = []
for key, (interpolation, times, values) in c0.items():
    mode,new_time,new_values = c1[key]
    assert mode == interpolation and np.array_equal(times,new_time), key
    if not np.array_equal(values,new_values):
        changed.append([key[0],d0["nodes"][key[1]]["name"],key[2]])
assert set(map(tuple,changed)) == {("Walk","Hips","translation"),("DeepBend","SkirtL","translation")},changed
for name in ("indices", "TEXCOORD_0", "JOINTS_0", "WEIGHTS_0"):
    channels=[z["mesh_channels"](doc)[name] for doc in (d0,d1)]
    assert np.array_equal(z["accessor"](d0,b0,channels[0]),z["accessor"](d1,b1,channels[1])),name
assert list(z["image_blobs"](d0,b0))==list(z["image_blobs"](d1,b1))
walk={}
for key,path in (("v24",old),("v25",new)):
    walk[key]=z["sample"](path,479,16/33.585)
m=h["Model"](new)
m.boxes=p["enclose_exported_cubes"](m)
raw=m.curves
upper={}
for clip in m.doc["animations"]:
    name=clip["name"]
    track=raw(name)
    duration=max(float(t[-1]) for group in track.values() for t,_ in group.values())
    normalized={node:{field:(ts/duration,v) for field,(ts,v) in group.items()} for node,group in track.items()}
    m.curves=lambda _:normalized
    scopes=[
        ("sleeves_and_head",("UpperArmL","UpperArmR"),("Head","HairRoot")),
    ]
    if name == "CrossArms":
        scopes += [
            ("arms_body",("ForearmL","HandL","ForearmR","HandR"),("Chest","Spine","Hips","Neck","Head","HairRoot")),
            ("left_right",("ForearmL","HandL"),("ForearmR","HandR")),
            ("left_opposite_upper",("ForearmL","HandL"),("UpperArmR",)),
            ("right_opposite_upper",("ForearmR","HandR"),("UpperArmL",)),
        ]
    upper[name]={}
    for scope,left,right in scopes:
        h["SKIRTS"],h["LEGS"]=left,right
        result=p["analyze"](m,h,name,.1/16)
        upper[name][scope]=result["certified_projection_gap_lower_bound_blockbench_units"]
        assert upper[name][scope] is not None,(name,scope)
report={"candidate_sha256": sha256(new.read_bytes()).hexdigest(), "exported_channels":len(c1),
        "changed_translation_channels":changed, "uv_weights_image_and_indices_equal":True,
        "clip_clearance_minimum_bb":upper,"walk_metrics":{k:z["metrics"](v) for k,v in walk.items()},
        "walk_raw":walk}
(t/"MOTION_REGRESSION.json").write_text(json.dumps(report,indent=2)+"\n",encoding="utf-8")
print(report["walk_metrics"],upper,changed)
