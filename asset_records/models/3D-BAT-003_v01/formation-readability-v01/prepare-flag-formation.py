"""Prepare the same four PR roles and both published flag shapes without editing their geometry."""
import hashlib
import importlib.util
import json
from pathlib import Path
import subprocess
import sys

HEAD = "5094230a73f653a0e32413176f2a62206837d970"
MODELS = "asset_records/models"
ROLES = ("3D-SOL-001","3D-SOL-002","3D-SOL-003","3D-ENM-001")
FLAG = "3D-BAT-003_v01/3D-BAT-003_flags_DRAFT_v01.glb"
GROUND_SHA = "1b8ea93a69b30d51027611d9c1b1964729e8ffdba22c93217ecf2289967d8958"


def sha(data):
    return hashlib.sha256(data).hexdigest()


def blob(repo, name):
    return subprocess.check_output(["git","-C",str(repo),"cat-file","blob",f"{HEAD}:{MODELS}/{name}"])


def main(repo, ground, output):
    output.mkdir(parents=True,exist_ok=False)
    glb=repo/MODELS/"3D-VMD-008_v01/runtime-attachment-v01/equipment-follow/build-equipment-follow.py"
    spec=importlib.util.spec_from_file_location("prop_fixture",glb)
    module=importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    material={"published_head":HEAD,"ground_sha256":GROUND_SHA,"actors":{},"flags":{}}
    terrain=ground.read_bytes()
    assert sha(terrain)==GROUND_SHA
    (output/"ground.glb").write_bytes(terrain)
    for role in ROLES:
        source=f"{role}_v01/assembly/character.glb"
        role_blob=blob(repo,source)
        (output/f"{role}.glb").write_bytes(role_blob)
        material["actors"][role]={"path":f"{MODELS}/{source}","sha256":sha(role_blob)}
    flag=output/"source-flags.glb"
    flag.write_bytes(blob(repo,FLAG))
    material["flag_source"]={"path":f"{MODELS}/{FLAG}","sha256":sha(flag.read_bytes())}
    for shape,pivot in (("army",(0,0,0)),("squad",(.95,0,0))):
        groups=[f"{shape}_{name}" for name in ("pole","cloth","hangers")]
        target=output/f"{shape}.glb"
        module.isolate_prop(flag,target,groups,pivot)
        material["flags"][shape]={"groups":groups,"removed_display_pivot":pivot,
                                   "sha256":sha(target.read_bytes())}
    (output/"INPUTS.json").write_text(json.dumps(material,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")


if __name__=="__main__":
    main(*map(Path,sys.argv[1:]))
