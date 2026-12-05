"""Fit three new cancellation skirts, preserving the exact entry and idle endpoints."""
import json
from pathlib import Path
import runpy
import sys

import numpy as np

asset, trial=map(Path,sys.argv[1:])
old=asset/"appearance-v30-review"
h=runpy.run_path(str(asset/"appearance-v14-review/fit-coat-motion.py"))
fields=runpy.run_path(str(old/"author-stops.py"))
helper=runpy.run_path(str(old/"fit-stop-cloth.py"))
shapes=runpy.run_path(str(asset/"appearance-v18-review/verify-continuous-clearance.py"))
contact=runpy.run_path(str(asset/"appearance-v27-review/probe-drape.py"))["signed_gaps"]
reused=runpy.run_path(str(asset/"appearance-v31-review/fit-start-final.py"))
fit=reused["fit"]
fit.__globals__["TIMES"]=97
model=h["Model"](trial/"cancel-decimal.glb")
model.boxes=shapes["enclose_exported_cubes"](model)
raw=json.loads((trial/"cancel-decimal.bbmodel").read_bytes())
recipe=json.loads((trial/"CANCEL_RECIPE.json").read_bytes())
for entry in recipe["clips"]:
    name,duration=entry["clip"],entry["duration"]
    fit.__globals__["NAME"]=name
    clip,=(c for c in raw["animations"] if c["name"]==name)
    for bone in ("SkirtL","SkirtR"):
        values=fit(model,h,fields,contact,helper,bone,duration)
        node,=(n for n in clip["animators"].values() if n["name"]==bone)
        nodes=[]
        original=model.curves(name)
        i=model.ids[bone]
        node_rest=np.array(model.nodes[i]["translation"])
        for idx,row in enumerate(values):
            seconds=duration*idx/(len(values)-1)
            original_pos=h["interpolate"](*original[i]["translation"],seconds,False)
            pos=row[3:]+16*(original_pos-node_rest)
            for mode,vector in (("rotation",row[:3]),("position",pos)):
                key=fields["key"](name,bone,mode,idx,seconds,vector)
                key["data_points"]=[{axis:f"{float(v):.10f}" for axis,v in zip("xyz",vector)}]
                nodes.append(key)
        node["keyframes"]=nodes
        print(name,bone,"maximum adjustment BB",np.linalg.norm(values[:,3:],axis=1).max(),flush=True)
with (trial/"cancel-fitted.bbmodel").open("x",encoding="utf-8") as f:
    json.dump(raw,f,ensure_ascii=False,separators=(",",":"))
