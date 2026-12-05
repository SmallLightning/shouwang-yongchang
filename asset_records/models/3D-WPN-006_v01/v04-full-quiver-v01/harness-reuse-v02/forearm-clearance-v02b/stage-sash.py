"""Stage the same wearer and bow with both native quiver poses and the fitted sash."""
import hashlib
import json
from pathlib import Path
import runpy
import shutil
import sys

import numpy as np

def digest(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()

def stage(repo,old,inputs,out):
    out.mkdir(parents=True,exist_ok=False)
    keep=("actor.glb","ground.glb","bow.glb","quiver.glb","exterior-track.lua")
    for name in keep:
        shutil.copyfile(old/name,out/name)
    for name in ("baseline-harness","refined-harness"):
        shutil.copyfile(inputs/(name+".glb"),out/(name+".glb"))
    shutil.copyfile(old/"quiver.glb",out/"quiver-baseline.glb")
    assembly=json.loads((inputs/"REFINED_FIT.json").read_bytes())
    offset=np.asarray(assembly["quiver_offset"])
    offset_0=np.asarray(assembly["old_quiver_offset"])
    cfg=json.loads((repo/"asset_records/models/3D-WPN-006_v01/quiver-wear-motion-v01/INPUTS.json").read_bytes())
    helper=runpy.run_path(str(repo/"asset_records/models/3D-VMD-008_v01/runtime-attachment-v01/equipment-follow/build-equipment-follow.py"))
    pack=helper["fixture"]
    doc,raw=pack.read_glb(out/"actor.glb")
    stack=helper["chain_for"](doc,"Chest")
    acts={act["name"]:act for act in doc["animations"]}
    controls=[assembly["front"][1],assembly["rear"][0],assembly["shoulder_top"]]

    def q_chain(chain):
        rotation=(0,0,0,1)
        for _,r in chain:
            rotation=helper["product"](r,rotation)
        return rotation

    neutral=helper["sample_chain"](doc["nodes"],stack,{},0)
    origin=np.asarray(helper["point_world"](neutral,(0,0,0)))
    nr=q_chain(neutral)
    inverse=(-nr[0],-nr[1],-nr[2],nr[3])
    configs={
        "strap":{"angle":[0,0,0],"scale":1,"points":controls},
        "quiver":{"angle":cfg["setup"]["angle"],"scale":cfg["setup"]["scale"],"points":cfg["controls"]}
    }
    local_q=helper["rotation_yxz"](*configs["quiver"]["angle"])
    q_points=np.asarray([pack.rotate(local_q,np.asarray(p)*configs["quiver"]["scale"])
                         for p in cfg["controls"]])+offset
    def vec(vals):
        return "{"+",".join(f"{v:.9f}" for v in vals)+"}"
    def collect(name):
        spec=configs[name]
        lines=[f"{name}={{rate=240,angle={vec(spec['angle'])},scale={spec['scale']},",
               "points={"+",".join(vec(p) for p in spec["points"])+"},","tracks={"]
        for action in ("Idle","Walk","RaiseHand","CrossArms","TurnHead"):
            channels=helper["channels"](doc,raw,acts[action],stack)
            lines.append(action+"={")
            prev=None
            for i in range(241):
                bones=helper["sample_chain"](doc["nodes"],stack,channels,i/240)
                q=q_chain(bones)
                if name=="strap":
                    q=helper["product"](q,inverse)
                    pos=np.asarray(helper["point_world"](bones,(0,0,0)))-pack.rotate(q,origin)
                    expected=[pos+pack.rotate(q,p) for p in controls]
                else:
                    pos=helper["point_world"](bones,offset)
                    expected=[helper["point_world"](bones,p) for p in q_points]
                if prev and pack.dot(q,prev)<0:
                    q=tuple(-x for x in q)
                prev=q
                lines.append(vec((*pos,*q,*(v for p in expected for v in p)))+",")
            lines.append("},")
        lines+=["},","},"]
        return lines
    track=out/"updated-track.lua"
    track.write_text("\n".join(["return {",*collect("strap"),*collect("quiver"),"}"])+"\n",encoding="UTF-8")
    results={p.name:digest(p) for p in out.iterdir()}
    assert results["quiver.glb"]==results["quiver-baseline.glb"]
    (out/"INPUTS.json").write_text(json.dumps({"input_sha256":results,"old_offset":offset_0.tolist(),
             "updated_offset":offset.tolist(),"measure_controls":controls},indent=2)+"\n",encoding="UTF-8")

if __name__=="__main__":
    stage(*map(Path,sys.argv[1:]))
