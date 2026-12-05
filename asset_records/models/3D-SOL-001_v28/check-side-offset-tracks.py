
"""Verify that the six changed animation channels differ by rest offset only."""
import hashlib
import json
from pathlib import Path
import runpy
import sys

import numpy as np

repo, old, new, out=map(Path,sys.argv[1:])
base=repo/"asset_records/models/3D-VMD-008_v01/runtime-attachment-v01"
fixture=runpy.run_path(str(base/"equipment-follow/build-equipment-follow.py"))["fixture"]
access=runpy.run_path(str(repo/"asset_records/models/3D-ENM-004_v01/appearance-v14-review/fit-coat-motion.py"))["accessor"]

def channels(path):
    doc,raw=fixture.read_glb(path)
    result={}
    for clip in doc["animations"]:
        for channel in clip["channels"]:
            t=channel["target"]
            node=doc["nodes"][t["node"]]["name"]
            if node not in ("short sash follow","tall sash follow") or t["path"]!="translation":
                continue
            sampler=clip["samplers"][channel["sampler"]]
            result[clip["name"],node]=(access(doc,raw,sampler["input"]),access(doc,raw,sampler["output"]))
    return result

a,b=map(channels,(old,new))
assert a.keys()==b.keys() and len(a)==6
expected=np.array([-2.46,.275,-.148])/16
rows=[]
for key,(t,old_points) in a.items():
    t2,new_points=b[key]
    assert np.array_equal(t,t2)
    values=new_points.astype(float)-old_points
    error=np.max(np.abs(values-expected))
    assert error<1e-7,(key,error)
    rows.append({"clip":key[0],"controller":key[1],"key_count":len(t),"max_translation_error_BB":float(error*16)})
out.write_text(json.dumps({"runtime_sha256":hashlib.sha256(new.read_bytes()).hexdigest(),
    "constant_offset_BB":(expected*16).tolist(),"verified_channels":rows},indent=2)+"\n",encoding="utf-8")
