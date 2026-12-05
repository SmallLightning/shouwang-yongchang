"""Prepare same-version mounted gear for v03 and v04 pose review."""
import copy
import hashlib
import importlib.util
import json
from pathlib import Path
import subprocess
import sys

HEAD="5094230a73f653a0e32413176f2a62206837d970"
MODELS="asset_records/models"
ROLES=("3D-SOL-001","3D-SOL-002","3D-SOL-003")


def load(path):
    spec=importlib.util.spec_from_file_location(path.stem,path)
    mod=importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def read(repo,name):
    return subprocess.check_output(["git","-C",str(repo),"cat-file","blob",f"{HEAD}:{MODELS}/{name}"])


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def main(repo,output,scabbard_rear_shift=0.0,scabbard_out_shift=0.0):
    support=repo/"asset_records/models/3D-VMD-008_v01/runtime-attachment-v01"
    paths=repo/"tasks/TEAM-ASSET-001/B/dora-preview-v01/walk-contact-v01"
    module=load(support/"spear-shield-follow/build-spear-shield-follow.py")
    rig=module.fixture
    moves={name:copy.deepcopy(value) for name,value in rig.PROPS.items()}
    moves["scabbard"]["offset"][2]+=scabbard_rear_shift
    moves["scabbard"]["offset"][0]+=scabbard_out_shift
    mounts={
        "3D-SOL-001":moves,
        "3D-SOL-002":{"spear":copy.deepcopy(module.CASES["spear"][1])},
        "3D-SOL-003":{"shield":copy.deepcopy(module.CASES["shield"][1])},
    }
    output.mkdir(parents=True,exist_ok=False)
    raw=output/"source"
    raw.mkdir()
    info={"published_head":HEAD,"sample_track_hz":240,"scabbard_rear_shift_glb":scabbard_rear_shift,
          "scabbard_out_shift_glb":scabbard_out_shift,"cases":{}}
    rig.RATE=info["sample_track_hz"]
    for role in ROLES:
        folder=output/role
        folder.mkdir()
        old=paths/f"loop-v03/candidates/{role}/loop.glb"
        new=paths/f"forward-travel-v04/candidates/{role}/moving-contact.glb"
        (folder/"baseline.glb").write_bytes(old.read_bytes())
        (folder/"actor.glb").write_bytes(new.read_bytes())
        gear=mounts[role]
        rig.PROPS=gear
        props={}
        for key,item in gear.items():
            src=raw/item["source"]
            src.parent.mkdir(parents=True,exist_ok=True)
            src.write_bytes(read(repo,item["source"]))
            obj=folder/(key+".glb")
            rig.isolate_prop(src,obj,item["groups"],item["asset_pivot"])
            props[key]={**item,"original_sha256":sha(src),"isolated_sha256":sha(obj)}
        track=folder/"equipment_track.lua"
        channels=rig.write_track(new,track)
        info["cases"][role]={"baseline_sha256":sha(old),"candidate_sha256":sha(new),
                              "props":props,"track_sha256":sha(track),"channels":channels}
    (output/"INPUTS.json").write_text(json.dumps(info,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")


if __name__=="__main__":
    main(Path(sys.argv[1]),Path(sys.argv[2]),float(sys.argv[3]) if len(sys.argv)>3 else 0.0,
         float(sys.argv[4]) if len(sys.argv)>4 else 0.0)
