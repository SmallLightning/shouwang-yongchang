"""Build the isolated same-anchor intact and damaged shield fixture."""
import importlib.util
import hashlib
import json
from pathlib import Path
import subprocess
import sys

HEAD = "5094230a73f653a0e32413176f2a62206837d970"
MODELS = "asset_records/models"
ROLE = "3D-SOL-003_v01/assembly/character.glb"
ORIGINAL = "3D-WPN-007_v01/3D-WPN-007_shield_DRAFT_v01.glb"
DAMAGED = "3D-ENG-006_v01/assembly/shield_damaged.glb"


def load_module(path):
    spec = importlib.util.spec_from_file_location("roles", path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def read_blob(repo, name):
    return subprocess.check_output(["git", "-C", str(repo), "cat-file", "blob",
                                    f"{HEAD}:{MODELS}/{name}"])


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def grouped_controls(glb, source, group):
    doc, binary = glb.read_glb(source)
    node = next(node for node in doc["nodes"] if node.get("name") == group)
    result = []
    for primitive in doc["meshes"][node["mesh"]]["primitives"]:
        entries = dict(primitive["attributes"], indices=primitive["indices"])
        streams = {}
        for name, index in sorted(entries.items()):
            accessor = doc["accessors"][index]
            view = doc["bufferViews"][accessor["bufferView"]]
            assert accessor.get("byteOffset", 0) == 0 and not view.get("byteStride")
            start = view.get("byteOffset", 0)
            raw = bytes(binary[start:start+view["byteLength"]])
            streams[name] = (accessor["count"], accessor["type"], accessor["componentType"],
                             hashlib.sha256(raw).hexdigest())
        result.append(streams)
    return {"translation": node.get("translation", [0, 0, 0]), "streams": result}


def main(repo, stage):
    stage.mkdir(parents=True, exist_ok=False)
    source = stage / "sources"
    role = repo / MODELS / "3D-VMD-008_v01/runtime-attachment-v01/spear-shield-follow"
    controls = load_module(role / "build-spear-shield-follow.py")
    fixture = controls.fixture
    for name in (ROLE, ORIGINAL, DAMAGED):
        output = source / name
        output.parent.mkdir(parents=True, exist_ok=True)
        original = ((repo / MODELS / name).read_bytes() if name == DAMAGED
                    else read_blob(repo, name))
        output.write_bytes(original)
    actor, shield = controls.CASES["shield"]
    assert actor == ROLE and shield["source"] == ORIGINAL
    unchanged = {}
    for node in ("rear_straps", "rear_grip"):
        intact = grouped_controls(fixture.fixture, source / ORIGINAL, node)
        damaged = grouped_controls(fixture.fixture, source / DAMAGED, node)
        assert intact == damaged, node
        unchanged[node] = intact
    fixture.ACTOR = ROLE
    fixture.PROPS = {
        "intact": shield,
        "damaged": {**shield, "source": DAMAGED,
                    "groups": [*shield["groups"], "exposed fracture wood"]},
    }
    out = stage / "run"
    fixture.main(source, out)
    (out / "actor.glb").write_bytes((source / ROLE).read_bytes())
    metadata = {
        "published_head": HEAD,
        "published_actor": {"file": ROLE, "sha256": digest(source / ROLE)},
        "published_original": {"file": ORIGINAL, "sha256": digest(source / ORIGINAL)},
        "local_damage_candidate": {"file": DAMAGED, "sha256": digest(source / DAMAGED)},
        "identical_rear_geometry_uv_and_indices": unchanged,
        "production_attachment": "TBD",
    }
    (out / "PROVENANCE.json").write_text(json.dumps(metadata, indent=2)+"\n", encoding="utf8")


if __name__ == "__main__":
    main(*map(Path, sys.argv[1:]))
