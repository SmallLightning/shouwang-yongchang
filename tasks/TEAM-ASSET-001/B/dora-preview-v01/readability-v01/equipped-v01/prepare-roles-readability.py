"""Materialize exact PR role and equipment sources and the previously tested preview mounts."""
import hashlib
import importlib.util
import json
from pathlib import Path
import subprocess
import sys

HEAD = "5094230a73f653a0e32413176f2a62206837d970"
MODELS = "asset_records/models"
OLD = "tasks/TEAM-ASSET-001/B/dora-preview-v01/readability-v01"
ROLES = ("3D-SOL-001", "3D-SOL-002", "3D-SOL-003", "3D-ENM-001")


def git_blob(repo, path):
    return subprocess.check_output(["git","-C",str(repo),"cat-file","blob",f"{HEAD}:{path}"])


def digest(data):
    return hashlib.sha256(data).hexdigest()


def load_mounts(repo):
    directory=repo/MODELS/"3D-VMD-008_v01/runtime-attachment-v01/spear-shield-follow"
    spec=importlib.util.spec_from_file_location("existing_mounts",directory/"build-spear-shield-follow.py")
    module=importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module.fixture, (("bow",module.fixture.PROPS["bow"]),
                            ("spear",module.CASES["spear"][1]),
                            ("shield",module.CASES["shield"][1]))


def main(repo, ground, output):
    output.mkdir(parents=True,exist_ok=False)
    old=json.loads(git_blob(repo,OLD+"/READABILITY.json"))
    raw=ground.read_bytes()
    assert digest(raw)==old["ground_sha256"]
    (output/"ground.glb").write_bytes(raw)
    fixture, mounts=load_mounts(repo)
    sources=output/"sources"
    inputs={}
    for i,role in enumerate(ROLES):
        folder=output/role
        folder.mkdir()
        actor=f"{role}_v01/assembly/character.glb"
        data=git_blob(repo,f"{MODELS}/{actor}")
        assert digest(data)==old["inputs"][role]["sha256"]
        (folder/"actor.glb").write_bytes(data)
        profile={"actor_repo_path":f"{MODELS}/{actor}","actor_sha256":digest(data)}
        if i<len(mounts):
            prop,cfg=mounts[i]
            source=sources/cfg["source"]
            source.parent.mkdir(parents=True,exist_ok=True)
            source.write_bytes(git_blob(repo,f"{MODELS}/{cfg['source']}"))
            source_actor=sources/actor
            source_actor.parent.mkdir(parents=True,exist_ok=True)
            source_actor.write_bytes(data)
            fixture.ACTOR=actor
            fixture.PROPS={prop:cfg}
            fixture.isolate_prop(source,folder/"held.glb",cfg["groups"],cfg["asset_pivot"])
            channels=fixture.write_track(source_actor,folder/"equipment_track.lua")
            profile.update(gear=prop,geometry_from_repo=f"{MODELS}/{cfg['source']}",
                           gear_sha256=digest(source.read_bytes()),
                           isolated_sha256=digest((folder/"held.glb").read_bytes()),
                           track_sha256=digest((folder/"equipment_track.lua").read_bytes()),
                           mount=cfg,channels=channels)
        inputs[role]=profile
    data={"published_head":HEAD,"ground_sha256":old["ground_sha256"],"roles":inputs,
          "preview_mounts_only":True}
    (output/"INPUTS.json").write_text(json.dumps(data,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")


if __name__=="__main__":
    main(*map(Path,sys.argv[1:]))
