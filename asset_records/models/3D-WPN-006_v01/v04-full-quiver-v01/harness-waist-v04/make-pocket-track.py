"""Record the v04 sash pocket transform from the unchanged animated Hips node."""
import json
from pathlib import Path
import runpy
import sys
import numpy as np

RIG=Path("asset_records/models/3D-VMD-008_v01/runtime-attachment-v01/equipment-follow/build-equipment-follow.py")
POINTS=((.147,.996,-.136875),(.147,1.014,-.1575),(.139,1.008,.154))

def make(repo,actor,out):
    p=runpy.run_path(str(repo/RIG))
    api=p["fixture"]
    doc,buffer=api.read_glb(actor)
    stack=p["chain_for"](doc,"Hips")
    def rotation(rows):
        q=(0,0,0,1)
        for _,r in rows:
            q=p["product"](r,q)
        return q
    rest=p["sample_chain"](doc["nodes"],stack,{},0)
    original=np.asarray(p["point_world"](rest,(0,0,0)))
    q=rotation(rest)
    undo=(-q[0],-q[1],-q[2],q[3])

    def vec(values):
        return "{"+",".join(f"{v:.10f}" for v in values)+"}"

    lines=["return {rate=240,","controls={"+",".join(vec(v) for v in POINTS)+"},","tracks={"]
    for anim in doc["animations"]:
        curves=p["channels"](doc,buffer,anim,stack)
        lines.append(anim["name"]+"={")
        previous=None
        for i in range(241):
            bones=p["sample_chain"](doc["nodes"],stack,curves,i/240)
            quat=p["product"](rotation(bones),undo)
            if previous is not None and api.dot(previous,quat)<0:
                quat=tuple(-x for x in quat)
            previous=quat
            drift=np.asarray(p["point_world"](bones,(0,0,0)))-api.rotate(quat,original)
            lines.append(vec((*drift,*quat))+",")
        lines.append("},")
    lines+=["},","}"]
    (out/"pocket-track.lua").write_text("\n".join(lines)+"\n",encoding="UTF-8")
    (out/"CONTROL_POINTS.json").write_text(json.dumps({"bone":"Hips","sample_rate":240,
        "control_inputs":POINTS,"meaning":"source model coordinates to verify rendered Hips attachment"},indent=2)+"\n",encoding="UTF-8")

if __name__=="__main__":
    make(*map(Path,sys.argv[1:]))
