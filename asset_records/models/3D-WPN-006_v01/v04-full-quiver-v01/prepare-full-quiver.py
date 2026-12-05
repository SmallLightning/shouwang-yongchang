"""Stage original R1 equipment and v04 quiver/bow transforms for Dora."""
import copy
import hashlib
import json
from pathlib import Path
import runpy
import shutil
import sys

WALK=Path("tasks/TEAM-ASSET-001/B/dora-preview-v01/walk-contact-v01")
ATTACH=Path("asset_records/models/3D-VMD-008_v01/runtime-attachment-v01/equipment-follow")
ASSET=Path("asset_records/models/3D-WPN-006_v01")


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def stage(repo,work,out):
    out.mkdir(parents=True,exist_ok=False)
    body=repo/WALK/"forward-travel-v04/candidates/3D-SOL-001/moving-contact.glb"
    originals={"actor.glb":body,"bow.glb":work/"bow.glb",
               "quiver.glb":repo/ASSET/"quiver-wear-motion-v01/wear-quiver.glb",
               "ground.glb":repo/WALK/"ground.glb"}
    for name,source in originals.items():
        shutil.copyfile(source,out/name)
    config=json.loads((repo/ASSET/"quiver-wear-motion-v01/INPUTS.json").read_bytes())
    bow_angle=json.loads((work/"BASE_SCAN.json").read_bytes())["bow_C4_yxz"]
    setup=runpy.run_path(str(repo/ATTACH/"build-equipment-follow.py"))
    setup["isolate_prop"](repo/ASSET/"full-quiver-check-v02/quiver-full-spaced.glb",out/"empty.glb",
                          ["quiver_body","linen_harness"],config["prop_pivot"])
    specs={"bow":{**copy.deepcopy(setup["PROPS"]["bow"]),"angle":bow_angle},
           "quiver":{"bone":"Chest",**config["setup"],"check_points":config["controls"]}}
    doc,data=setup["fixture"].read_glb(body)
    clips={x["name"]:x for x in doc["animations"]}
    lines=["return {rate=240,","props={"]
    def emit(values):
        return "{"+",".join(f"{j:.9f}" for j in values)+"}"
    for name,spec in specs.items():
        chain=setup["chain_for"](doc,spec["bone"])
        local_q=setup["rotation_yxz"](*spec["angle"])
        points=[setup["add"](spec["offset"],setup["fixture"].rotate(local_q,[j*spec["scale"] for j in pt]))
                for pt in spec["check_points"]]
        lines += [f"{name}={{angle={emit(spec['angle'])},scale={spec['scale']},",
                  "points={"+",".join(emit(p) for p in spec["check_points"])+"},","tracks={"]
        for label in (("Idle","Walk") if name=="bow" else config["clips"]):
            channels=setup["channels"](doc,data,clips[label],chain)
            samples=[]
            for i in range(241):
                bones=setup["sample_chain"](doc["nodes"],chain,channels,i/240)
                position=setup["point_world"](bones,spec["offset"])
                rotation=(0,0,0,1)
                for _,r in bones:
                    rotation=setup["product"](r,rotation)
                if samples and setup["fixture"].dot(rotation,samples[-1][3:7])<0:
                    rotation=tuple(-j for j in rotation)
                expected=tuple(v for p in points for v in setup["point_world"](bones,p))
                samples.append((*position,*rotation,*expected))
            lines += [label+"={",*(emit(x)+"," for x in samples),"},"]
        lines+=["},","},"]
    lines+=["},","}"]
    (out/"exterior-track.lua").write_text("\n".join(lines)+"\n",encoding="UTF-8")
    meta={"v04_actor":body.relative_to(repo).as_posix(),"full":config,"bow":specs["bow"],
          "input_sha256":{n:sha(p) for n,p in originals.items()},
          "empty_sha256":sha(out/"empty.glb"),"track_sha256":sha(out/"exterior-track.lua"),"track_hz":240}
    (out/"INPUTS.json").write_text(json.dumps(meta,indent=2)+"\n",encoding="UTF-8")


if __name__=="__main__":
    stage(*map(Path,sys.argv[1:]))
