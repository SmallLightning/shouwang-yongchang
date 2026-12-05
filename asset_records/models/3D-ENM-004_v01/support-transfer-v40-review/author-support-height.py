"""Fit a bounded, smooth translation to the measured support gap along two slope clips."""
from copy import deepcopy
from hashlib import sha256
import json
from pathlib import Path
import runpy
import sys

import numpy as np

SCALE = 16 / 33.585
CASES = {
    "RAMP": ("Ramp_Stop_Trace_DRAFT", "Ramp_Stop_Support_DRAFT"),
    "RAMP_RESTART": ("Ramp_Restart_Trace_DRAFT", "Ramp_Restart_Support_DRAFT"),
}
CHECK_BAND = 0.01
TARGET_FLOAT_LIMIT = 0.008
SUBSTEPS = 4


def bounded_smoothing(floor, roof, weight):
    """Minimize lift error and squared second/third differences within contact bounds."""
    n = len(floor)
    identity = np.eye(n)
    second = np.diff(identity, n=2, axis=0)
    third = np.diff(identity, n=3, axis=0)
    cost = identity + weight * (second.T @ second + third.T @ third)
    rho = max(3., 2*np.sqrt(weight))
    inverse = np.linalg.inv(cost + rho * identity)
    feasible, dual = floor.copy(), np.zeros(n)
    for _ in range(10000):
        intermediate = inverse @ (floor + rho * (feasible - dual))
        bounded = np.clip(intermediate + dual, floor, roof)
        dual += intermediate - bounded
        if max(abs(intermediate - bounded)) < 5e-9 and max(abs(feasible - bounded)) < 5e-9:
            return bounded
        feasible = bounded
    raise RuntimeError("Support smoothing did not converge")


def select_profile(gap, dt):
    floor = np.maximum(0, -gap)
    roof = np.maximum(0, TARGET_FLOAT_LIMIT - gap)
    # Join the original motion at the beginning and retain the already grounded final pose.
    assert floor[0] < 1.e-6 and floor[-1] < 1.e-6
    roof[0], roof[-1] = floor[0], floor[-1]
    options = []
    for weight in (1., 4., 16., 64., 256.):
        lift = bounded_smoothing(floor, roof, weight)
        speed = np.diff(lift) / dt
        acceleration = np.diff(speed) / dt
        jerk = np.diff(acceleration) / dt
        options.append((weight, lift, float(max(abs(speed))),
                        float(max(abs(acceleration))), float(np.sqrt(np.mean(jerk * jerk)))))
    weight, lift, speed, acceleration, jerk = min(options, key=lambda entry: (entry[3], entry[4]))
    return lift, {"selected_smoothness_weight": weight, "peak_added_height_dora": float(lift.max()),
                  "peak_added_speed_dora_per_sec": speed, "peak_added_acceleration_dora_per_sec_sq": acceleration,
                  "added_jerk_rms": jerk,
                  "trials": [{"weight": w, "peak_speed": v, "peak_acceleration": a, "jerk_rms": j}
                             for w, _, v, a, j in options]}


def author(asset, output):
    previous = asset / "ramp-contact-v39-review"
    v39 = previous / "character.glb"
    fit = runpy.run_path(str(asset / "appearance-v14-review/fit-coat-motion.py"))
    pack = runpy.run_path(str(asset / "stance-transition-v38-review/author-stance.py"))
    source = fit["Model"](v39)
    hip = source.ids["Hips"]
    doc, binary = deepcopy(source.doc), bytearray(source.data)
    assert len(binary) % 4 == 0
    native = json.loads((previous / "NATIVE_CONTACT_COMPARISON.json").read_bytes())
    geometry = json.loads((previous / "CONTACT_GEOMETRY.json").read_bytes())["cases"]
    records = {}
    for case, (original, name) in CASES.items():
        actual = native[case]["sample_rows"]
        original_animation, = [c for c in source.doc["animations"] if c["name"] == original]
        animation = deepcopy(original_animation)
        animation["name"] = name
        channel, = [c for c in animation["channels"] if c["target"] == {"node": hip, "path": "translation"}]
        sample = animation["samplers"][channel["sampler"]]
        times = source.acc(sample["input"])[:, 0].astype(float)
        positions = source.acc(sample["output"]).astype(float)
        assert max(abs(times - np.array([r["t"]-actual[0]["t"] for r in actual]))) < 2e-7
        gap = np.array([min(r["new_gaps_dora"].values()) for r in actual])
        lift, stats = select_profile(gap, float(np.median(np.diff(times))))
        positions[:, 1] += lift / SCALE
        sample["output"] = pack["append_accessor"](doc, binary, positions)
        doc["animations"].append(animation)
        records[case] = dict(stats, original_clip=original, clip=name, curve=[float(v) for v in lift],
                             frame_count=len(times), duration=float(times[-1]))
    glb = output / "character.glb"
    glb.write_bytes(pack["glb_bytes"](doc, binary))
    candidate = fit["Model"](glb)
    assert candidate.data[:len(source.data)] == source.data
    assert source.doc["animations"] == candidate.doc["animations"][:-2]
    for field in ("nodes", "meshes", "skins", "textures", "materials", "images"):
        assert source.doc[field] == candidate.doc[field]
    load = runpy.run_path(str(asset / "locomotion-v32-review/build-profile.py"))
    vertices = {k: np.unique(np.round(v, 9), axis=0) for k, v in load["shoe_vertices"](candidate).items()}
    total = 0
    with (output / "SUPPORT_POINTS.csv").open("w", encoding="ascii", newline="\n") as rays:
        for case, (original, name) in CASES.items():
            changed, original_tracks = candidate.curves(name), source.curves(original)
            times = next(iter(changed.values()))["rotation"][0] if "rotation" in next(iter(changed.values())) else changed[hip]["translation"][0]
            times = times.astype(float)
            origins = np.array([row["carrier"] for row in geometry[case]])
            extended = np.r_[np.concatenate([np.linspace(t, times[i+1], SUBSTEPS, endpoint=False)
                                             for i, t in enumerate(times[:-1])]), times[-1]]
            largest_horizontal = 0.
            for frame, t in enumerate(extended, 1):
                root = np.array([np.interp(t, times, axis) for axis in origins.T])
                pose, old_pose = candidate.world(changed, t), source.world(original_tracks, t)
                for foot, points in vertices.items():
                    node = candidate.ids[foot]
                    world = (points @ pose[node].T)[:, :3] * SCALE * [-1, 1, -1] + root
                    old_world = (points @ old_pose[node].T)[:, :3] * SCALE * [-1, 1, -1] + root
                    largest_horizontal = max(largest_horizontal, float(np.max(abs(world[:, [0,2]]-old_world[:, [0,2]]))))
                    for j, (x, y, z) in enumerate(world):
                        total += 1
                        rays.write(f"{total},{case},{frame},{foot},{j},{x:.9f},{y:.9f},{z:.9f}\n")
            records[case]["substep_count"] = len(extended)
            records[case]["max_horizontal_shoe_delta_dora"] = largest_horizontal
            assert largest_horizontal < 1.e-9
    result = {"cases": records, "rays": total,
              "base_sha256": sha256(v39.read_bytes()).hexdigest(), "asset_sha256": sha256(glb.read_bytes()).hexdigest()}
    (output / "SUPPORT_PROFILE.json").write_text(json.dumps(result, indent=2)+"\n", encoding="utf-8")
    print({k:{m:v for m,v in a.items() if m!="curve"} for k,a in records.items()}, "rays", total)


if __name__ == "__main__":
    author(*map(Path, sys.argv[1:]))


