import argparse
import copy
import json
import runpy
from pathlib import Path
from uuid import NAMESPACE_URL, uuid5

import numpy as np


AUTHOR_RATE = 120
VERIFY_RATE = 479
DORA_SCALE = 16 / 34.65
probe = runpy.run_path(str(Path(__file__).with_name("probe-foot-contact.py")))
glb, accessor, audit = (probe[name] for name in ("glb", "accessor", "audit"))


def sample(path, rate, scale):
    audit.__globals__.update(RATE=rate, SCALE=scale)
    return audit(path)


def walk_hips(model):
    walk, = (a for a in model["animations"] if a["name"] == "Walk")
    assert walk["length"] == 1 and walk["loop"] == "loop"
    hips, = (a for a in walk["animators"].values() if a["name"] == "Hips")
    return hips


def write_json(output, result, **kwargs):
    with output.open("x", encoding="utf-8") as file:
        json.dump(result, file, **kwargs)


def generate(source, baseline_glb, output):
    original = json.loads(source.read_text(encoding="utf-8"))
    model = copy.deepcopy(original)
    hips = walk_hips(model)
    assert "keyframes" not in hips
    doc, data = glb(baseline_glb)
    nodes = doc["nodes"]
    parents = {child: i for i, node in enumerate(nodes) for child in node.get("children", [])}
    hip, = (i for i, node in enumerate(nodes) if node.get("name") == "Hips")
    root = parents[hip]
    assert nodes[root]["name"] == "Root" and root not in parents
    assert {"matrix", "rotation", "scale"}.isdisjoint(nodes[root])
    assert {root, hip}.isdisjoint(probe["walk_track"](doc, data))
    for joint in doc["skins"][0]["joints"]:
        if joint == root:
            continue
        while joint != hip and joint in parents:
            joint = parents[joint]
        assert joint == hip, "Joint lies outside the corrected Hips branch"

    samples = sample(baseline_glb, AUTHOR_RATE, 1.0)["samples"]
    offsets = [-16 * min(left, right) for _, left, right in samples]
    assert abs(offsets[-1] - offsets[0]) < 1e-6
    offsets[-1] = offsets[0]
    keyframes = [
        {
            "channel": "position",
            "time": time,
            "interpolation": "linear",
            "uuid": str(uuid5(NAMESPACE_URL, f"yongchang/3D-ENM-004/v14/Walk/Hips/{i}")),
            "data_points": [{"x": "0", "y": repr(offset), "z": "0"}],
        }
        for i, ((time, _, _), offset) in enumerate(zip(samples, offsets))
    ]
    hips["keyframes"] = keyframes
    reverted = copy.deepcopy(model)
    del walk_hips(reverted)["keyframes"]
    assert reverted == original
    write_json(output, model, ensure_ascii=False, separators=(",", ":"))
    print(f"{len(samples)} keys, vertical offsets {min(offsets):.6f} to {max(offsets):.6f} Blockbench units")


def exported_curves(doc, data):
    curves = {}
    for clip in doc["animations"]:
        for channel in clip["channels"]:
            target = channel["target"]
            key = clip["name"], target["node"], target["path"]
            assert key not in curves
            sampler = clip["samplers"][channel["sampler"]]
            curves[key] = (
                sampler.get("interpolation", "LINEAR"),
                accessor(doc, data, sampler["input"]),
                accessor(doc, data, sampler["output"]),
            )
    return curves


def mesh_channels(doc):
    primitive, = doc["meshes"][0]["primitives"]
    return {"indices": primitive["indices"], "bind": doc["skins"][0]["inverseBindMatrices"],
            **primitive["attributes"]}


def image_blobs(doc, blob):
    for image in doc["images"]:
        view = doc["bufferViews"][image["bufferView"]]
        start = view.get("byteOffset", 0)
        yield blob[start:start + view["byteLength"]]


def metrics(record):
    return {
        "deepest_supported_sole": min(record["deepest_sample"][1:]),
        "highest_lower_sole": min(record["max_of_lower_sole_sample"][1:]),
    }


def verify(baseline_glb, candidate_glb, output):
    old, old_data = glb(baseline_glb)
    new, new_data = glb(candidate_glb)
    def normalized_nodes(doc):
        return [
            {key: value for key, value in node.items() if not (key == "name" and "mesh" in node)}
            for node in doc["nodes"]
        ]

    assert normalized_nodes(old) == normalized_nodes(new)
    hip, = (i for i, node in enumerate(new["nodes"]) if node.get("name") == "Hips")
    added = ("Walk", hip, "translation")
    before, after = exported_curves(old, old_data), exported_curves(new, new_data)
    assert after.keys() - before.keys() == {added} and before.keys() <= after.keys()
    for key, (mode, time, values) in before.items():
        new_mode, new_time, new_values = after[key]
        assert new_mode == mode and np.array_equal(new_time, time) and np.array_equal(new_values, values), key
    mode, time, values = after[added]
    offsets = values - new["nodes"][hip]["translation"]
    assert mode == "LINEAR" and np.all(offsets[:, (0, 2)] == 0)
    assert time[0, 0] == 0 and time[-1, 0] == 1 and np.array_equal(offsets[0], offsets[-1])
    old_mesh, new_mesh = mesh_channels(old), mesh_channels(new)
    assert old_mesh.keys() == new_mesh.keys()
    for name in old_mesh:
        assert np.array_equal(accessor(old, old_data, old_mesh[name]), accessor(new, new_data, new_mesh[name])), name
    assert old["materials"] == new["materials"] and old["textures"] == new["textures"]
    assert list(image_blobs(old, old_data)) == list(image_blobs(new, new_data))

    baseline = sample(baseline_glb, VERIFY_RATE, DORA_SCALE)
    candidate = sample(candidate_glb, VERIFY_RATE, DORA_SCALE)
    reading = {"baseline": metrics(baseline), "candidate": metrics(candidate)}
    result = {
        "units": "Dora trial world units",
        "scale": DORA_SCALE,
        "author_rate_hz": AUTHOR_RATE,
        "verification_rate_hz": VERIFY_RATE,
        "unchanged_exported_animation_channels": len(before),
        "exported_contact_keys": len(time),
        "added_exported_channel": ["Walk", "Hips", "translation"],
        "exported_offset_range_blockbench_units": [float(offsets[:, 1].min()*16), float(offsets[:, 1].max()*16)],
        "metrics": reading,
        "baseline": baseline,
        "candidate": candidate,
    }
    write_json(output, result, indent=2)
    print(json.dumps({key: value for key, value in result.items() if key not in ("baseline", "candidate")}))
    assert max(map(abs, reading["candidate"].values())) < 0.1 * max(map(abs, reading["baseline"].values()))


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    commands = parser.add_subparsers(dest="command", required=True)
    for command, paths in [
        ("generate", ("source", "baseline_glb", "output")),
        ("verify", ("baseline_glb", "candidate_glb", "output")),
    ]:
        sub = commands.add_parser(command)
        for path in paths:
            sub.add_argument(path, type=Path)
    args = parser.parse_args()
    if args.command == "generate":
        generate(args.source, args.baseline_glb, args.output)
    else:
        verify(args.baseline_glb, args.candidate_glb, args.output)
