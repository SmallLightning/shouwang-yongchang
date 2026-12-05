"""Compare the original Dora candidate and its native Blockbench/R1 round trip."""
from hashlib import sha256
import io
import json
from pathlib import Path
from runpy import run_path
import sys

import numpy as np
from PIL import Image

SCALE = 16 / 33.585


def image_rgba(model):
    image, = model.doc["images"]
    view = model.doc["bufferViews"][image["bufferView"]]
    start = view.get("byteOffset", 0)
    data = model.data[start:start+view["byteLength"]]
    with Image.open(io.BytesIO(data)) as texture:
        return np.asarray(texture.convert("RGBA"))


def vertices(model, field):
    prim, = model.doc["meshes"][0]["primitives"]
    return model.acc(prim["indices"] if field == "indices" else prim["attributes"][field])


def skin_data(model):
    skin, = model.doc["skins"]
    names = [model.nodes[i]["name"] for i in skin["joints"]]
    mats = model.acc(skin["inverseBindMatrices"]).reshape(-1, 4, 4).transpose(0, 2, 1)
    return names, {n: m for n, m in zip(names, mats)}


def max_at(points, bone_ids, times, evaluator):
    best = {"difference_dora": -1.0}
    for t in times:
        evaluated = evaluator(t)
        errors = np.linalg.norm(np.einsum("vij,vj->vi", evaluated[bone_ids], points)[:, :3], axis=1)
        vertex = int(errors.argmax())
        gap = float(errors[vertex] * SCALE)
        if gap > best["difference_dora"]:
            best = {"difference_dora": gap, "time_seconds": float(t), "vertex": vertex,
                    "bone_index": int(bone_ids[vertex])}
    return best


def main(asset, folder):
    Model = run_path(str(asset/"appearance-v14-review/fit-coat-motion.py"))["Model"]
    candidate_path = asset/"step-foot-transfer-v45-review/character.glb"
    roundtrip_path = folder/"ENM004-v45-R1-repacked.glb"
    native_path = folder/"ENM004-v45-Blockbench-native.glb"
    candidate, rebuilt, native = map(Model, (candidate_path, roundtrip_path, native_path))
    bones, original_binds = skin_data(candidate)
    new_bones, new_binds = skin_data(rebuilt)
    direct_bones, _ = skin_data(native)
    assert len(bones) == len(new_bones) == 27 and set(bones) == set(new_bones)
    assert len(direct_bones) == 70 and set(bones).issubset(direct_bones)
    for field in ("POSITION", "NORMAL", "TEXCOORD_0", "WEIGHTS_0", "indices"):
        assert np.array_equal(vertices(candidate, field), vertices(rebuilt, field)), field
    bone_ids = vertices(candidate, "JOINTS_0")[:, 0].astype(int)
    group = vertices(rebuilt, "JOINTS_0")[:, 0].astype(int)
    assert [bones[i] for i in bone_ids] == [new_bones[i] for i in group]
    assert np.array_equal(image_rgba(candidate), image_rgba(rebuilt))
    assert candidate.doc["samplers"] == rebuilt.doc["samplers"]
    assert np.all(vertices(candidate, "WEIGHTS_0") == [1, 0, 0, 0])
    points = np.column_stack((vertices(candidate, "POSITION"), np.ones(len(bone_ids))))
    old_bind = np.stack([original_binds[n] for n in bones])
    new_bind = np.stack([new_binds[n] for n in bones])
    names = [c["name"] for c in candidate.doc["animations"]]
    assert names == [c["name"] for c in rebuilt.doc["animations"]] and len(names) == 30
    assert names == [c["name"] for c in native.doc["animations"]]
    for model in (candidate, rebuilt):
        assert {s.get("interpolation","LINEAR") for c in model.doc["animations"] for s in c["samplers"]} == {"LINEAR"}

    def matrices(mod, curves, bind, time):
        current = mod.world(curves, time)
        return np.stack([current[mod.ids[n]] for n in bones]) @ bind

    summary = {
        "source_sha256": sha256((asset/"step-foot-transfer-v45-review/model.bbmodel").read_bytes()).hexdigest(),
        "candidate_sha256": sha256(candidate_path.read_bytes()).hexdigest(),
        "native_direct_sha256": sha256(native_path.read_bytes()).hexdigest(),
        "r1_repacked_sha256": sha256(roundtrip_path.read_bytes()).hexdigest(),
        "core_bones": len(bones),
        "native_direct_joints": len(direct_bones),
        "native_extra_groups": sorted(set(direct_bones) - set(bones)),
        "exact_rest_vertices": len(bone_ids), "exact_triangles": len(vertices(candidate, "indices"))//3,
        "exact_rgba_texture_hw": image_rgba(candidate).shape[:2],
        "rest_inverse_bind_max_component_difference": float(np.max(np.abs(old_bind - new_bind))),
        "clips": {},
    }
    for name in names:
        a, b = candidate.curves(name), rebuilt.curves(name)
        assert {candidate.nodes[i]["name"]: set(paths) for i, paths in a.items()} == \
               {rebuilt.nodes[i]["name"]: set(paths) for i, paths in b.items()}
        ka, kb = (np.unique(np.concatenate([t for paths in curves.values() for t, _ in paths.values()]))
                  for curves in (a, b))
        assert abs(float(ka.max())-float(kb.max())) < .00001
        keys = np.union1d(ka.astype(np.float64), kb.astype(np.float64))
        midpoints = (keys[1:] + keys[:-1]) * .5

        def delta(time):
            return matrices(candidate, a, old_bind, time)-matrices(rebuilt, b, new_bind, time)

        exact = max_at(points, bone_ids, keys, delta)
        mid = max_at(points, bone_ids, midpoints, delta)
        result = {"key_count": len(keys), "midpoint_count": len(midpoints),
                  "candidate_key_count": len(ka), "repacked_key_count": len(kb),
                  "max_at_key": exact, "max_at_midpoint": mid}
        for sample in (exact, mid):
            sample["bone"] = bones[sample.pop("bone_index")]
        summary["clips"][name] = result
        print(name, len(keys), len(midpoints), exact["difference_dora"], mid["difference_dora"], flush=True)
    (folder/"ROUNDTRIP_EVIDENCE.json").write_text(json.dumps(summary, indent=2)+"\n", encoding="utf-8")


if __name__ == "__main__":
    main(*map(Path, sys.argv[1:]))
