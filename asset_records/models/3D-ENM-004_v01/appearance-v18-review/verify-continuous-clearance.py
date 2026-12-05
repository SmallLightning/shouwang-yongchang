"""Conservatively certify continuous separation in the common Hips frame."""

import argparse
from hashlib import sha256
from itertools import product
import json
from pathlib import Path
import runpy

import numpy as np


CLIPS = ("Walk", "DeepBend", "BendKnee")
BLOCKBENCH_UNITS = 16.0
# Distances within the solver are in GLB units. Leave a guard for floating-point rounding.
EPSILON = 2e-7
PARALLEL_AXIS = 1e-7
MIN_INTERVAL = 1e-6
SIGNS = np.asarray(list(product((-1, 1), repeat=3)), dtype=float)


def enclose_exported_cubes(model):
    """Build orthonormal boxes containing all 24 vertices of each rigid cube."""
    primitive, = model.doc["meshes"][0]["primitives"]
    attrs = primitive["attributes"]
    pos = model.acc(attrs["POSITION"])
    joints = model.acc(attrs["JOINTS_0"]).astype(int)
    weights = model.acc(attrs["WEIGHTS_0"])
    assert np.array_equal(weights, np.broadcast_to([1,0,0,0],weights.shape))
    skin, = model.doc["skins"]
    bind = model.acc(skin["inverseBindMatrices"]).reshape(-1,4,4).transpose(0,2,1)
    assert skin["joints"] == list(range(len(bind))) and len(pos) % 24 == 0
    mesh, = (node for node in model.nodes if "mesh" in node)
    assert {"matrix","translation","rotation","scale"}.isdisjoint(mesh)
    parent_counts = dict.fromkeys(model.boxes,0)
    result = {key: [] for key in model.boxes}
    for first in range(0,len(pos),24):
        end = first+24
        j = joints[first,0]
        assert np.all(joints[first:end,0] == j)
        local = pos[first:end] @ bind[j,:3,:3].T + bind[j,:3,3]
        _, raw_axes, _ = model.boxes[j]
        axis_guess = raw_axes[parent_counts[j]]
        parent_counts[j] += 1
        left, _, right = np.linalg.svd(axis_guess)
        axes = left @ right
        axes_projection = local @ axes
        lo, hi = axes_projection.min(axis=0), axes_projection.max(axis=0)
        center = axes @ ((hi+lo)/2)
        half = (hi-lo)/2 + EPSILON/4
        assert np.all(abs((local-center) @ axes) <= half)
        result[j].append((center, axes, half))
    assert all(parent_counts[k] == len(model.boxes[k][0]) for k in parent_counts)
    return {j: tuple(np.stack(field) for field in zip(*rows)) for j,rows in result.items()}


def ancestors(model, node, stop):
    path = []
    while node != stop:
        path.append(node)
        node = model.parents[node]
    return path


def maximum_radii(boxes):
    centers, axes, half = boxes
    points = centers[:, None, :] + np.einsum(
        "mij,mpj->mpi", axes, SIGNS[None, :, :] * half[:, None, :]
    )
    return np.linalg.norm(points, axis=2).max(axis=1)


def at_keys(values, times, midpoint):
    index = np.searchsorted(times, midpoint, side="right")
    if index == 0 or index == len(times):
        endpoint = 0 if index == 0 else -1
        return values[endpoint], values[endpoint], None
    a, b = index - 1, index
    return values[a], values[b], times[b] - times[a]


def shortest_arc(a, b):
    a, b = a/np.linalg.norm(a), b/np.linalg.norm(b)
    cosine = float(np.clip(a @ b,-1,1))
    if cosine < 0:
        b, cosine = -b, -cosine
    tangent = b - cosine*a
    sine = np.linalg.norm(tangent)
    if sine == 0:
        return a, tangent, 0.0
    return a, tangent/sine, float(np.arctan2(sine,cosine))


def rotation_speed(curve, midpoint):
    if curve is None:
        return 0.0
    times, values = curve
    a,b,duration = at_keys(values,times,midpoint)
    return 0.0 if duration is None else 2*shortest_arc(a,b)[2]/duration


def sample_curve(track, time, rotational=False):
    times, values = track
    a,b,duration = at_keys(values,times,time)
    if duration is None:
        return a
    bracket = np.searchsorted(times,time,side="right") - 1
    ratio = (time-times[bracket])/duration
    if not rotational:
        return a + (b-a)*ratio
    start,tangent,theta = shortest_arc(a,b)
    return start*np.cos(ratio*theta) + tangent*np.sin(ratio*theta)


def hip_space_poses(model, helpers, curves, time, hips, bones):
    world = {hips:np.eye(4)}
    rotation_matrix = helpers["quaternion_matrix"]

    def pose(node):
        if node in world:
            return world[node]
        track = curves.get(node,{})
        rest = model.nodes[node]
        translation = (sample_curve(track["translation"],time)
                       if "translation" in track else rest.get("translation",(0,0,0)))
        rotation = (sample_curve(track["rotation"],time,rotational=True)
                    if "rotation" in track else rest.get("rotation",(0,0,0,1)))
        local = np.eye(4)
        local[:3,:3] = rotation_matrix(np.asarray(rotation))
        local[:3,3] = translation
        world[node] = pose(model.parents[node]) @ local
        return world[node]

    return {bone:pose(bone) for bone in bones}


def translation_bounds(node, curve, midpoint):
    if curve is None:
        return 0.0, np.linalg.norm(node.get("translation", (0,0,0)))
    times, values = curve
    a, b, duration = at_keys(values, times, midpoint)
    speed = 0.0 if duration is None else np.linalg.norm(b-a) / duration
    return speed, max(np.linalg.norm(a), np.linalg.norm(b))


def point_speed_bounds(model, bone, paths, radii, curves, midpoint):
    radius = radii[bone].copy()
    very_small_rounding_guard = 1.0000001
    speed = np.zeros_like(radius)
    for joint in paths[bone]:
        track = curves.get(joint, {})
        velocity, translation = translation_bounds(model.nodes[joint], track.get("translation"), midpoint)
        speed += velocity + rotation_speed(track.get("rotation"), midpoint) * radius
        radius += translation
    return speed * very_small_rounding_guard


def signed_sat(a, b):
    """Largest signed gap across the 15 normalized SAT projections."""
    ac, aa, ah = a
    bc, ba, bh = b
    aa, ba = aa[:, None, :, :], ba[None, :, :, :]
    ac, bc = ac[:, None, :], bc[None, :, :]
    ah, bh = ah[:, None, :], bh[None, :, :]
    raw = np.swapaxes(aa, -1, -2) @ ba
    absolute = abs(raw)
    delta = (np.swapaxes(aa, -1, -2) @ (bc-ac)[..., None])[..., 0]
    gap = np.maximum(
        (abs(delta) - ah - (absolute @ bh[..., None])[..., 0]).max(axis=-1),
        (abs((np.swapaxes(raw,-1,-2) @ delta[...,None])[...,0]) - bh
          - (np.swapaxes(absolute,-1,-2) @ ah[...,None])[...,0]).max(axis=-1),
    )
    for i, j in product(range(3), repeat=2):
        u, v = (i+1)%3, (i+2)%3
        m, n = (j+1)%3, (j+2)%3
        cross_i, cross_j = raw[..., u, j], raw[..., v, j]
        projection = abs(delta[..., v]*cross_i - delta[..., u]*cross_j)
        radii = (ah[...,u]*abs(cross_j) + ah[...,v]*abs(cross_i)
                 + bh[...,m]*absolute[...,i,n] + bh[...,n]*absolute[...,i,m])
        axis_norm = np.hypot(cross_i, cross_j)
        gap = np.maximum(gap, np.where(
            axis_norm > PARALLEL_AXIS,
            (projection-radii) / np.maximum(axis_norm, PARALLEL_AXIS), -np.inf,
        ))
    return gap


def bone_sources(model, helpers):
    skirt = [model.ids[name] for name in helpers["SKIRTS"]]
    legs = [model.ids[name] for name in helpers["LEGS"]]
    return skirt, legs


def analyze(model, helpers, clip, target):
    skirt, legs = bone_sources(model, helpers)
    bone_ids = skirt + legs
    hips = model.ids["Hips"]
    transforms = helpers["transform"]
    merge = helpers["concatenated"]
    paths = {bone: ancestors(model, bone, hips) for bone in bone_ids}
    radii = {bone: maximum_radii(model.boxes[bone]) for bone in bone_ids}
    leg_indices = [(model.nodes[bone]["name"], box)
                   for bone in legs for box in range(len(model.boxes[bone][0]))]
    curves = model.curves(clip)

    for node in model.nodes:
        assert "matrix" not in node and np.array_equal(node.get("scale", [1,1,1]), [1,1,1])
    assert all(mode in ("translation","rotation") for track in curves.values() for mode in track)
    animation, = (a for a in model.doc["animations"] if a["name"] == clip)
    assert all(s.get("interpolation","LINEAR") == "LINEAR" for s in animation["samplers"])
    for track in curves.values():
        for field, (times, values) in track.items():
            assert np.all(np.diff(times) > 0)
            if field == "rotation":
                assert np.max(abs(np.linalg.norm(values, axis=1)-1)) < 2e-6

    active_joints = {joint for path in paths.values() for joint in path}
    knots = sorted({0.0, 1.0} | {float(t)
                   for joint in active_joints for times, _ in curves.get(joint, {}).values() for t in times})
    assert knots[0] == 0 and knots[-1] == 1
    least_sample = None
    certified = []
    ambiguous = []
    intersections = []
    target_unproven = []
    evaluations = 0
    largest_split_depth = 0
    for start, end in zip(knots, knots[1:]):
        midpoint = (start+end)/2
        speed = {bone: point_speed_bounds(model,bone,paths,radii,curves,midpoint) for bone in bone_ids}
        leg_speed = np.concatenate([speed[bone] for bone in legs])
        total_velocity = {bone: speed[bone][:, None] + leg_speed[None, :] for bone in skirt}
        pending = [(start,end,0)]
        while pending:
            lo, hi, depth = pending.pop()
            largest_split_depth = max(largest_split_depth, depth)
            time = (lo+hi)/2
            world = hip_space_poses(model,helpers,curves,time,hips,bone_ids)
            pose = {bone: transforms(model.boxes[bone],world[bone]) for bone in bone_ids}
            limbs = merge(pose[bone] for bone in legs)
            evaluations += 1
            best_lower = np.inf
            worst_pair = None
            for bone in skirt:
                signed = signed_sat(pose[bone],limbs)
                row, column = np.unravel_index(np.argmin(signed), signed.shape)
                space = float(signed[row,column])
                pair = [model.nodes[bone]["name"], int(row), *leg_indices[column]]
                if least_sample is None or space < least_sample[0]:
                    least_sample = (space, time, pair)
                if worst_pair is None or space < worst_pair[0]:
                    worst_pair = (space, time, pair)
                best_lower = min(best_lower, float(np.min(signed-total_velocity[bone]*(hi-lo)/2-EPSILON)))

            if best_lower > target:
                certified.append([lo,hi,best_lower])
            elif worst_pair[0] < -EPSILON:
                intersections.append([lo,hi,*worst_pair])
            elif worst_pair[0] < target:
                target_unproven.append([lo,hi,*worst_pair])
            elif hi-lo <= MIN_INTERVAL:
                ambiguous.append([lo,hi,*worst_pair])
            else:
                pending.extend([(time,hi,depth+1),(lo,time,depth+1)])

    all_intervals = sorted([tuple(r[:2]) for r in certified+ambiguous+intersections+target_unproven])
    assert all_intervals[0][0] == 0 and all_intervals[-1][1] == 1
    assert all(a[1] == b[0] for a,b in zip(all_intervals,all_intervals[1:]))
    result = {
        "key_intervals": len(knots)-1,
        "pair_count": sum(len(model.boxes[i][0]) for i in skirt)*len(leg_indices),
        "pose_evaluations": evaluations,
        "maximum_bisection_depth": largest_split_depth,
        "certified_intervals": len(certified),
        "intersecting_midpoint_intervals": len(intersections),
        "unresolved_intervals": len(ambiguous),
        "target_gap_unproven_intervals": len(target_unproven),
        "certified_projection_gap_lower_bound_blockbench_units": (
            min(r[2] for r in certified) * BLOCKBENCH_UNITS if not (ambiguous or intersections or target_unproven) else None
        ),
        "smallest_evaluated_projection_gap_blockbench_units": least_sample[0] * BLOCKBENCH_UNITS,
        "smallest_evaluated_gap_time": least_sample[1],
        "smallest_evaluated_gap_pair": least_sample[2],
        "certified_intervals_glb_units": sorted(certified),
        "intersecting_midpoint_intervals_glb_units": sorted(intersections),
        "unresolved_intervals_glb_units": sorted(ambiguous),
        "target_gap_unproven_intervals_glb_units": sorted(target_unproven),
    }
    return result


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("model",type=Path)
    parser.add_argument("helpers",type=Path)
    parser.add_argument("output",type=Path)
    parser.add_argument("--margin-bb",type=float,default=0.0)
    parser.add_argument("--clip",choices=CLIPS,action="append")
    args = parser.parse_args()
    helpers = runpy.run_path(str(args.helpers))
    model = helpers["Model"](args.model)
    model.boxes = enclose_exported_cubes(model)
    if args.margin_bb < 0:
        parser.error("Margin must be nonnegative.")
    results = {
        "threshold_blockbench_units": args.margin_bb,
        "input_sha256": sha256(args.model.read_bytes()).hexdigest(),
        "axis_frame": "Hips",
        "interpolation": "linear translations and shortest-arc spherical linear interpolation of normalized quaternions",
        "arithmetic_guard_glb_units": EPSILON,
        "minimum_resolution_seconds": MIN_INTERVAL,
        "results": {},
    }
    for clip in (args.clip or CLIPS):
        result = analyze(model,helpers,clip,args.margin_bb/BLOCKBENCH_UNITS)
        results["results"][clip] = result
        print(clip, {key:value for key,value in result.items() if not key.endswith("_glb_units")}, flush=True)
    with args.output.open("x",encoding="utf-8") as output:
        json.dump(results,output,separators=(",",":"))
        output.write("\n")


if __name__ == "__main__":
    main()
