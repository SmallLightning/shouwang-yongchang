"""Build slope-settle trial clips on the existing commander rig and sample the exported GLB."""
from copy import deepcopy
from hashlib import sha256
import json
from pathlib import Path
import runpy
import struct
import sys
from uuid import NAMESPACE_URL, uuid5

import numpy as np

DURATION = 0.25
STEP_COUNT = 30
UNIT_BB = 1 / 33.585
CLIPS = {"RAMP": "Stance_Ramp_DRAFT", "SIDE_IDLE": "Stance_SideSlope_DRAFT"}
THIGHS_AND_FEET = tuple(part + side for side in "LR" for part in ("Thigh", "Shin", "Foot"))


def quaternion(matrix):
    # Every changed local Euler angle is under 45 degrees.
    w = 0.5 * np.sqrt(1 + np.trace(matrix))
    return np.array([matrix[2, 1] - matrix[1, 2], matrix[0, 2] - matrix[2, 0],
                     matrix[1, 0] - matrix[0, 1], 4 * w * w]) / (4 * w)


def append_accessor(doc, binary, values):
    values = np.asarray(values, dtype="<f4")
    view = len(doc["bufferViews"])
    block = values.tobytes()
    doc["bufferViews"].append({"buffer": 0, "byteOffset": len(binary), "byteLength": len(block)})
    binary.extend(block)
    index = len(doc["accessors"])
    accessor = {"bufferView": view, "componentType": 5126, "count": len(values),
                "type": {1: "SCALAR", 3: "VEC3", 4: "VEC4"}[values.shape[1]],
                "min": values.min(axis=0).tolist(), "max": values.max(axis=0).tolist()}
    doc["accessors"].append(accessor)
    return index


def glb_bytes(doc, binary):
    doc["buffers"][0]["byteLength"] = len(binary)
    encoded = json.dumps(doc, ensure_ascii=False, separators=(",", ":")).encode("utf-8")
    encoded += b" " * (-len(encoded) % 4)
    return (struct.pack("<4sII", b"glTF", 2, 28 + len(encoded) + len(binary))
            + struct.pack("<I4s", len(encoded), b"JSON") + encoded
            + struct.pack("<I4s", len(binary), b"BIN\0") + binary)


def author(asset, output):
    fit = runpy.run_path(str(asset / "appearance-v14-review/fit-coat-motion.py"))
    stops = runpy.run_path(str(asset / "appearance-v30-review/author-stops.py"))
    base = asset / "locomotion-v34-review"
    model = fit["Model"](base / "character.glb")
    bbmodel = json.loads((base / "model.bbmodel").read_bytes())
    cases = json.loads((asset / "foot-surface-v37-review/STANCE_TRIAL.json").read_bytes())["cases"]
    idle = model.curves("Idle")
    ready = model.world(idle, 0)
    idle_template, = (clip for clip in bbmodel["animations"] if clip["name"] == "Idle")
    document = deepcopy(model.doc)
    binary = bytearray(model.data)
    binary.extend(b"\0" * (-len(binary) % 4))
    timings = np.linspace(0, DURATION, STEP_COUNT + 1)
    fraction = timings[:, None] / DURATION
    fraction = fraction * fraction * (3 - 2 * fraction)
    time_access = append_accessor(document, binary, timings[:, None])
    for case_name, name in CLIPS.items():
        settings = cases[case_name]
        source_clip = deepcopy(idle_template)
        source_clip.update(name=name, length=DURATION, loop="hold",
                           uuid=str(uuid5(NAMESPACE_URL, "yongchang/enm004/v38/" + name)))
        source_clip["anim_time_update"] = ""
        source_clip["blend_weight"] = ""
        native = {"name": name, "channels": [], "samplers": []}
        changed = {}
        hips = model.ids["Hips"]
        start_hips = stops["local_matrix"](model, ready, "Hips")[:3, 3]
        target_shift = np.array([0, settings["hip_shift_bb_y"] / 16, 0])
        positions = start_hips + fraction * target_shift
        changed[(hips, "translation")] = (positions, (positions - model.nodes[hips]["translation"]) * 16)
        for joint in THIGHS_AND_FEET:
            start = stops["euler"](stops["local_matrix"](model, ready, joint)[:3, :3])
            end = np.array(settings["rotations_local_degrees"][joint])
            angles = start + (end - start) * fraction
            rotations = fit["rotations"](angles, "ZYX", (1, 1, 1))
            changed[(model.ids[joint], "rotation")] = (np.asarray([quaternion(r) for r in rotations]), angles)
        for animator in source_clip["animators"].values():
            keys = animator.get("keyframes", [])
            animator["keyframes"] = [key for key in keys if key["time"] == 0]
            for key in animator["keyframes"]:
                key["uuid"] = str(uuid5(NAMESPACE_URL, f"yongchang/enm004/v38/{name}/idle/{key['uuid']}"))
        for node in set(idle) | {node for node, _ in changed}:
            for field in sorted(set(idle.get(node, {})) | {kind for i, kind in changed if i == node}):
                joint_name = model.nodes[node]["name"]
                if (node, field) in changed:
                    rows, edits = changed[node, field]
                    channel = "position" if field == "translation" else field
                    animator, = (a for a in source_clip["animators"].values() if a["name"] == joint_name)
                    keys = [key for key in animator["keyframes"] if key["channel"] != channel]
                    for i, (t, values) in enumerate(zip(timings, edits)):
                        key = stops["key"](name, joint_name, channel, i, t, values)
                        key["data_points"] = [{axis: f"{value:.10f}" for axis, value in zip("xyz", values)}]
                        keys.append(key)
                    animator["keyframes"] = keys
                else:
                    times, values = idle[node][field]
                    value = fit["interpolate"](times, values, 0, field == "rotation")
                    rows = np.repeat(np.asarray(value)[None, :], len(timings), axis=0)
                index = len(native["samplers"])
                native["channels"].append({"sampler": index, "target": {"node": node, "path": field}})
                native["samplers"].append({"input": time_access, "output": append_accessor(document, binary, rows),
                                           "interpolation": "LINEAR"})
        bbmodel["animations"].append(source_clip)
        document["animations"].append(native)
    (output / "model.bbmodel").write_text(json.dumps(bbmodel, ensure_ascii=False, separators=(",", ":")), encoding="utf-8")
    glb_path = output / "character.glb"
    glb_path.write_bytes(glb_bytes(document, binary))
    return fit, model, fit["Model"](glb_path), cases


def inspect(asset, output, fit, old, model, cases):
    check = runpy.run_path(str(asset / "appearance-v18-review/verify-continuous-clearance.py"))
    signed = runpy.run_path(str(asset / "appearance-v27-review/probe-drape.py"))["signed_gaps"]
    load = runpy.run_path(str(asset / "locomotion-v32-review/build-profile.py"))
    shoes = {k: np.unique(np.round(v, 9), axis=0) for k, v in load["shoe_vertices"](model).items()}
    boxes = check["enclose_exported_cubes"](model)
    baseline = old.world(old.curves("Idle"), 0)
    result = {}
    assert old.doc["animations"] == model.doc["animations"][:-2]
    for field in ("nodes", "meshes", "skins", "textures", "materials", "images"):
        assert old.doc[field] == model.doc[field]
    assert old.data == model.data[:len(old.data)]
    with (output / "stance-points-001.csv").open("w", encoding="ascii", newline="\n") as out:
        ray = 0
        for case, clip in CLIPS.items():
            curves = model.curves(clip)
            start = model.world(curves, 0)
            delta = max(float(abs(start[node] - pose).max()) for node, pose in baseline.items())
            assert delta < 1e-6, delta
            carrier = cases[case]["carrier_xyz"]
            gap = {"skirt_to_legs": [], "arms_to_legs": []}
            for i, t in enumerate(np.linspace(0, DURATION, 61)):
                pose = model.world(curves, t)
                def parts(group):
                    return fit["concatenated"](fit["transform"](boxes[model.ids[n]], pose[model.ids[n]]) for n in group)
                legs = parts(THIGHS_AND_FEET)
                for which, body in (("skirt_to_legs", fit["SKIRTS"]),
                                    ("arms_to_legs", ("HandL", "HandR", "ForearmL", "ForearmR"))):
                    gap[which].append(float(signed(parts(body), legs).min() * 16))
                for foot, points in shoes.items():
                    global_points = (points @ pose[model.ids[foot]].T)[:, :3] * 16 * UNIT_BB
                    global_points = global_points * [-1, 1, -1] + carrier
                    for j, (x, y, z) in enumerate(global_points):
                        ray += 1
                        out.write(f"{ray},{case},{i + 1},{foot},{j},{x:.9f},{y:.9f},{z:.9f}\n")
            result[case] = {"clip": clip, "samples": 61, "start_pose_max_matrix_delta": delta,
                            "min_gap_bb": {k: min(v) for k, v in gap.items()},
                            "min_gap_frame": {k: v.index(min(v)) + 1 for k, v in gap.items()},
                            "end_gap_bb": {k: v[-1] for k, v in gap.items()}}
    result["rays"] = ray
    result["baseline_glb_sha256"] = sha256((asset / "locomotion-v34-review/character.glb").read_bytes()).hexdigest()
    result["candidate_glb_sha256"] = sha256((output / "character.glb").read_bytes()).hexdigest()
    (output / "TRANSITION_GEOMETRY.json").write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    asset, output = map(Path, sys.argv[1:])
    inspect(asset, output, *author(asset, output))


