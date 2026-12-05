"""Replay the measured ramp stop/restart using a sagittal two-bone foot correction."""
from hashlib import sha256
from itertools import islice
import json
from math import acos, atan2, cos, pi, sin, sqrt, tan
from pathlib import Path
import runpy
import sys

import numpy as np

SCALE = 16 / 33.585
PITCH = pi * 14 / 180
SLOPE = tan(PITCH)
CASES = {"RAMP": (129, "ramp"), "RAMP_RESTART": (101, "longRamp")}
BODY = ("SkirtL", "SkirtR", "HandL", "HandR", "ForearmL", "ForearmR")
LEGS = tuple(part + side for side in "LR" for part in ("Thigh", "Shin", "Foot"))


def rot(angle):
    c, s = cos(angle), sin(angle)
    return np.array(((1., 0., 0.), (0., c, -s), (0., s, c)))


def matrix(angle, translation):
    result = np.eye(4)
    result[:3, :3] = rot(angle)
    result[:3, 3] = translation
    return result


def smoothstep(weight):
    w = np.clip(weight, 0, 1)
    return float(w*w*(3-2*w))


def floor_minimum(points, pose, root, intercept):
    world = (points @ pose.T)[:, :3] * SCALE * [-1, 1, -1] + root
    distance = world[:, 1] - (intercept + SLOPE * world[:, 2])
    return float(distance.min())


def correct(model, before, shoes, root, plane, controls, amount=1.):
    if amount == 0:
        return before
    hip = model.ids["Hips"]
    hip_before = before[hip][:3, 3]
    assert np.array_equal(before[hip][:3, :3], np.eye(3))
    local_by_joint = {}
    ankle_targets = {}
    longest = []
    for side in "LR":
        thigh, shin, foot = (model.ids[name + side] for name in ("Thigh", "Shin", "Foot"))
        upper = -model.nodes[shin]["translation"][1]
        lower = -model.nodes[foot]["translation"][1]
        thigh_offset = before[thigh][:3, 3] - hip_before
        ankle = before[foot][:3, 3].copy()
        old_gap = floor_minimum(shoes["Foot" + side], before[foot], root, plane)
        old_angle = atan2(before[foot][2, 1], before[foot][1, 1])
        assert np.allclose(before[foot][:3, :3], rot(old_angle), atol=1.e-7)
        weight = smoothstep((controls["falloff"] - old_gap) / controls["falloff"])
        angle = old_angle + (PITCH - old_angle) * weight * controls["tilt"] * amount
        now = floor_minimum(shoes["Foot" + side], matrix(angle, ankle), root, plane)
        target = old_gap + max(0., -old_gap) * amount
        ankle[1] += (target - now) / SCALE
        z = ankle[2] - (hip_before[2] + thigh_offset[2])
        longest.append(ankle[1] - thigh_offset[1] + sqrt((upper + lower)**2 - z*z))
        ankle_targets[side] = (thigh, shin, foot, upper, lower, thigh_offset, ankle, angle)
    hip_goal = hip_before.copy()
    hip_goal[1] = min(hip_goal[1], min(longest))
    for side, (thigh, shin, foot, upper, lower, offset, ankle, pitch) in ankle_targets.items():
        dy, dz = (ankle - hip_goal - offset)[1:]
        cosine = float(np.clip((dy*dy + dz*dz - upper*upper - lower*lower) / (2*upper*lower), -1, 1))
        knee = -acos(cosine)
        thigh_angle = atan2(-dz, -dy) - atan2(lower*sin(knee), upper + lower*cos(knee))
        local_by_joint[thigh] = matrix(thigh_angle, model.nodes[thigh]["translation"])
        local_by_joint[shin] = matrix(knee, model.nodes[shin]["translation"])
        local_by_joint[foot] = matrix(pitch - thigh_angle - knee, model.nodes[foot]["translation"])
    poses = {}
    for node in before:
        parent = model.parents.get(node)
        if parent is None:
            poses[node] = before[node]
            continue
        if node not in local_by_joint:
            local_by_joint[node] = np.linalg.inv(before[parent]) @ before[node]
        if node == hip:
            assert np.allclose(before[parent], np.eye(4), atol=1e-7)
            local_by_joint[node][:3, 3] = hip_goal
        poses[node] = poses[parent] @ local_by_joint[node]
    for _, (_, _, foot, _, _, _, ankle, pitch) in ankle_targets.items():
        assert np.max(abs(poses[foot] - matrix(pitch, ankle))) < 1.e-7
    return poses


def filter_amounts(sample_caps, max_delta=0.12):
    """Apply the nearest rate-limited upper bound without moving beyond a frame's cap."""
    weights = list(sample_caps)
    for i in range(1, len(weights)):
        weights[i] = min(weights[i], weights[i - 1] + max_delta)
    for i in range(len(weights)-2, -1, -1):
        weights[i] = min(weights[i], weights[i + 1] + max_delta)
    return weights


def guarded_solution(model, old, shoes, root, plane, controls, gap):
    limit = 0.13
    reference = [floor_minimum(points, old[model.ids[f]], root, plane) for f, points in shoes.items()]
    cap = 1.
    for v in np.linspace(.10, 1., 10):
        candidate = correct(model, old, shoes, root, plane, controls, v)
        candidate_gap = [floor_minimum(points, candidate[model.ids[f]], root, plane) for f, points in shoes.items()]
        if min(gap(candidate)) < limit or any(a < b - 1e-4 for a, b in zip(candidate_gap, reference)):
            cap = float(v - .10)
            break
    return max(0., cap)



def solve(asset, target, falloff, tilt, write_rays=True):
    source = asset / "foot-surface-v37-review"
    baseline = asset / "locomotion-v34-review/character.glb"
    fit = runpy.run_path(str(asset / "appearance-v14-review/fit-coat-motion.py"))
    proof = runpy.run_path(str(asset / "appearance-v18-review/verify-continuous-clearance.py"))
    signed = runpy.run_path(str(asset / "appearance-v27-review/probe-drape.py"))["signed_gaps"]
    review = runpy.run_path(str(source / "review-foot-replay.py"))
    rig = fit["Model"](baseline)
    boxes = proof["enclose_exported_cubes"](rig)
    load = runpy.run_path(str(asset / "locomotion-v32-review/build-profile.py"))
    shoes = {k: np.unique(np.round(v, 9), axis=0) for k, v in load["shoe_vertices"](rig).items()}
    motion = json.loads((source / "CONTACT_INPUTS.json").read_bytes())["samples_by_foot"]
    baseline_rays = review["SOLE"].findall((source / "DORA_SHOE_R2.txt").read_text(encoding="utf-8"))
    controls = {"falloff": falloff, "tilt": tilt}
    curves = {}
    result = {"case_controls": controls, "cases": {},
              "baseline_sha256": sha256(baseline.read_bytes()).hexdigest()}
    clip_samples = {}
    counter = 0
    raw_points = target / "RAY_POINTS.csv"
    with raw_points.open("w", encoding="ascii", newline="\n") as out:
        for case, (first, terrain) in CASES.items():
            on_slope = [r for r in baseline_rays if r[0] == case and int(r[1]) >= first]
            assert len(on_slope) >= 100 and all(r[6] == terrain for r in on_slope)
            estimated = np.array([float(r[11]) - SLOPE * float(r[10]) for r in on_slope])
            plane = float(np.median(estimated))
            assert max(abs(estimated - plane)) < 2.e-6
            rows = result["cases"][case] = []
            clip_samples[case] = []
            for frame in sorted({int(r[1]) for r in on_slope}):
                row = motion[f"{case}:{frame}:FootR"]
                name, phase, root = row["clip"], row["phase"], row["carrier"]
                assert row["grounded"] and not row["yaw"]
                if name not in curves:
                    tracks = rig.curves(name)
                    duration = max(float(t[-1]) for a in tracks.values() for t, values in a.values())
                    curves[name] = tracks, duration
                tracks, duration = curves[name]
                phase = phase % duration if row["state"] in ("Idle", "Walk") else min(phase, duration)
                old = rig.world(tracks, phase)
                new = correct(rig, old, shoes, root, plane, controls)
                def gap(poses):
                    def group(names):
                        return fit["concatenated"](fit["transform"](boxes[rig.ids[n]], poses[rig.ids[n]]) for n in names)
                    legs = group(LEGS)
                    return [float(signed(group(names), legs).min()*16) for names in (BODY[:2], BODY[2:])]
                def angles(poses):
                    values = []
                    for n in LEGS:
                        i = rig.ids[n]
                        relative = poses[rig.parents[i]][:3, :3].T @ poses[i][:3, :3]
                        values.append(atan2(relative[2, 1], relative[1, 1])*180/pi)
                    return values
                cap = guarded_solution(rig, old, shoes, root, plane, controls, gap)
                clip_samples[case].append((frame, row, old, new, cap, phase))
            weights = filter_amounts([r[4] for r in clip_samples[case]])
            guarded_frames = []
            for (frame, row, old, full, cap, phase), weight in zip(clip_samples[case], weights):
                root = row["carrier"]
                new = correct(rig, old, shoes, root, plane, controls, weight)
                lower = float((new[rig.ids["Hips"]][1, 3] - old[rig.ids["Hips"]][1, 3]) * 16)
                rows.append({"frame": frame, "t": row["t"], "clip": row["clip"], "source_phase": phase,
                             "skirt_arms_gaps_bb_old": gap(old), "skirt_arms_gaps_bb_full": gap(full),
                             "skirt_arms_gaps_bb_new": gap(new), "hip_shift_bb": lower,
                             "leg_angles_deg_new": angles(new), "leg_angles_deg_old": angles(old),
                             "correction_weight": weight, "raw_clearance_cap": cap, "carrier": root})
                guarded_frames.append((frame, row, old, new))
                if write_rays:
                    for f, points in shoes.items():
                        planted = (points @ new[rig.ids[f]].T)[:, :3] * SCALE * [-1, 1, -1] + root
                        for j, (x,y,z) in enumerate(planted):
                            counter += 1
                            out.write(f"{counter},{case},{frame},{f},{j},{x:.9f},{y:.9f},{z:.9f}\n")
            clip_samples[case] = guarded_frames
    result["rays"] = counter
    (target / "CONTACT_GEOMETRY.json").write_text(json.dumps(result, indent=2)+"\n", encoding="utf-8")
    for case, rows in result["cases"].items():
        print(case, "frames", len(rows), "gaps", [min(r["skirt_arms_gaps_bb_new"][i] for r in rows) for i in (0, 1)],
              "baseline", [min(r["skirt_arms_gaps_bb_old"][i] for r in rows) for i in (0, 1)],
              "largest hip down BB", min(r["hip_shift_bb"] for r in rows))
    return result, rig, clip_samples


if __name__ == "__main__":
    asset, target = map(Path, sys.argv[1:3])
    solve(asset, target, float(sys.argv[3]), float(sys.argv[4]), "--no-rays" not in sys.argv)



