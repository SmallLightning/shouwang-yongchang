"""Stage pinned YC-012A sources and the three published B-role GLBs."""
import hashlib
import json
from pathlib import Path
import subprocess
import sys

GAME = "941f7d2aff16e2e1220f3275f335c1162150edbf"
ART = "5094230a73f653a0e32413176f2a62206837d970"
SCENE = ("land", "river", "bank", "streets", "main_bridge", "second_bridge",
         "yard-drill-square", "yard-sparse")
MODULES = ("camera", "march", "battle", "encounter_view")
OLD = ("pei", "merchant", "scout", "de", "marker")
ROLES = ("3D-SOL-001", "3D-SOL-002", "3D-SOL-003")
SOURCE_PATHS = '{"models/pei.glb","models/merchant.glb","models/scout.glb","models/de.glb"}'
TRIAL_PATHS = '{"models/3D-SOL-001.glb","models/3D-SOL-002.glb","models/3D-SOL-003.glb","models/de.glb"}'
HOOK = 'n.scale=V(.7,.7,.7)'
CONTROL = 'n.scale=V(.7,.7,.7); PROBE_MODEL(n,i,j)'
TRIAL = 'n.scale=V(.7,.7,.7); if i<=3 then n.angleY=180 end; PROBE_MODEL(n,i,j)'
MATCHED = ('n.scale=V(.7,.7,.7); if i<=3 then local lo,hi=n:getLocalBoundsMin(),n:getLocalBoundsMax(); '
           'local f=.7/(hi.y-lo.y); n.position=V(n.position.x,n.position.y-lo.y*f,n.position.z); '
           'n.scale=V(f,f,f); n.angleY=180 end; PROBE_MODEL(n,i,j)')


def sha(data):
    return hashlib.sha256(data).hexdigest()


def stage(repo, output):
    output.mkdir(parents=True, exist_ok=False)
    inputs = {}

    def read(ref, path):
        return subprocess.check_output(["git", "-C", str(repo), "cat-file", "blob", f"{ref}:{path}"])

    def dump(rel, data):
        path = output / rel
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(data)

    def file(ref, path, rel):
        data = read(ref, path)
        dump(rel, data)
        inputs[rel] = {"commit": ref, "source": path, "sha256": sha(data)}
        return data

    contract = json.loads(file(GAME, "tasks/YC-012A/ASSET_CONTRACT.json", "ASSET_CONTRACT.json"))
    spec = {x["id"]: x for x in contract["instances"]}
    for name in SCENE:
        slot = spec[name]
        assert slot["position"] == [0, 0, 0] and slot["yaw"] == 0
        path = f"models/{name}.glb"
        assert contract["variants"][slot["variant"]]["gray"] == path
        file(GAME, "tasks/YC-012A/" + path, path)
    for name in OLD:
        path = f"models/{name}.glb"
        file(GAME, "tasks/YC-012A/" + path, path)
    for name in MODULES:
        path = f"{name}.lua"
        file(GAME, "tasks/YC-012A/" + path, path)
    for role in ROLES:
        path = f"asset_records/models/{role}_v01/assembly/character.glb"
        file(ART, path, f"models/{role}.glb")
    source = (output/"encounter_view.lua").read_bytes().decode("utf-8")
    assert source.count(SOURCE_PATHS) == 1 and source.count(HOOK) == 1
    variants = {"baseline_view.lua": source.replace(HOOK, CONTROL),
                "raw_view.lua": source.replace(SOURCE_PATHS, TRIAL_PATHS).replace(HOOK, TRIAL),
                "matched_view.lua": source.replace(SOURCE_PATHS, TRIAL_PATHS).replace(HOOK, MATCHED)}
    for path, lua in variants.items():
        dump(path, lua.encode("utf-8"))
    payload = {"sources": inputs, "derived_lua": {p:sha(v.encode("utf-8")) for p,v in variants.items()},
               "scene_layers": SCENE, "trial_yaw_degrees": 180, "scale": .7, "matched_height": .7,
               "roles_by_current_squad_index": dict(enumerate(ROLES, 1))}
    dump("INPUTS.json", (json.dumps(payload, ensure_ascii=False, indent=2)+"\n").encode("utf-8"))


if __name__ == "__main__":
    stage(Path(sys.argv[1]), Path(sys.argv[2]))
