"""Align near-ground shoes to the measured slope before recomputing the support height."""
from copy import deepcopy
from hashlib import sha256
import json
from math import atan2, cos, pi, sin, tan
from pathlib import Path
import runpy
import sys

import numpy as np

SCALE = 16 / 33.585
PITCH = pi * 14 / 180
UPHILL = tan(PITCH)
CLIPS = {"RAMP": "Ramp_Stop_Sole_DRAFT", "RAMP_RESTART": "Ramp_Restart_Sole_DRAFT"}
SIDES = ("L", "R")


def smoothstep(val):
    x = np.clip(val, 0, 1)
    return x*x*(3-2*x)


def limit_pitch_rate(desired, original):
    """Project to a per-frame pitch-rate envelope while holding both clip endpoints."""
    limit = float(max(abs(np.diff(original))))
    frames = np.arange(len(original))
    reach = limit * abs(frames[:,None] - frames[None,:])
    above = np.max(desired[None,:] - reach, axis=1)
    below = np.min(desired[None,:] + reach, axis=1)
    start_reach, end_reach = reach[:,0], reach[:,-1]
    floor = np.maximum(original[0]-start_reach, original[-1]-end_reach)
    roof = np.minimum(original[0]+start_reach, original[-1]+end_reach)
    fitted = np.clip((above+below)*.5,floor,roof)
    assert max(abs(np.diff(fitted))) <= limit+1.e-10
    return fitted



def rotate_pitch(p):
    c, s = cos(p), sin(p)
    return np.asarray(((1.,0.,0.),(0.,c,-s),(0.,s,c)))


def angle(matrix):
    value = atan2(matrix[2, 1], matrix[1, 1])
    assert np.max(abs(rotate_pitch(value)-matrix)) < 2e-6
    return value


def coords(points, pose, root):
    return (points @ pose.T)[:, :3] * SCALE * [-1,1,-1] + root


def gaps(points, pose, root, intercept):
    world = coords(points, pose, root)
    return world[:,1] - (intercept + UPHILL*world[:,2])


def append_channel(model, doc, binary, append_accessor, clip, joint, field, values):
    target = {"node": model.ids[joint], "path": field}
    channel, = (c for c in clip["channels"] if c["target"] == target)
    sample = clip["samplers"][channel["sampler"]]
    sample["output"] = append_accessor(doc, binary, values)


def main(asset, output, strength):
    older = asset / "ramp-contact-v39-review"
    base = asset / "support-transfer-v40-review"
    fit = runpy.run_path(str(asset / "appearance-v14-review/fit-coat-motion.py"))
    pack = runpy.run_path(str(asset / "stance-transition-v38-review/author-stance.py"))
    solver = runpy.run_path(str(base / "author-support-height.py"))["bounded_smoothing"]
    parse = runpy.run_path(str(asset / "foot-surface-v37-review/review-foot-replay.py"))
    load = runpy.run_path(str(asset / "locomotion-v32-review/build-profile.py"))
    model = fit["Model"](base / "character.glb")
    doc, binary = deepcopy(model.doc), bytearray(model.data)
    shoes = {k: np.unique(np.round(v, 9), axis=0) for k, v in load["shoe_vertices"](model).items()}
    outsole = {f: v[np.isclose(v[:,1],v[:,1].min(),atol=1.e-8)] for f,v in shoes.items()}
    assert all(len(v)==8 for v in outsole.values())
    trace = json.loads((older / "CONTACT_GEOMETRY.json").read_bytes())["cases"]
    prior = json.loads((base / "NATIVE_SUPPORT_METRICS.json").read_bytes())
    old = json.loads((base / "SUPPORT_PROFILE.json").read_bytes())["cases"]
    native = parse["SOLE"].findall((older / "DORA_RAMP_CONTACT.txt").read_text(encoding="utf-8"))
    result = {"base_sha256": sha256((base/"character.glb").read_bytes()).hexdigest(), "strength":strength,"cases":{}}
    for case, new_name in CLIPS.items():
        base_name = old[case]["clip"]
        base_tracks = model.curves(base_name)
        rows = trace[case]
        timestamps, original_hips = base_tracks[model.ids["Hips"]]["translation"]
        timestamps = timestamps.astype(float)
        terrain = [float(s[11]) - UPHILL*float(s[10]) for s in native if s[0]==case]
        intercept = float(np.median(terrain))
        assert max(abs(k-intercept) for k in terrain) < 2e-6
        fixes = {}
        support = np.asarray([[r["v40_gaps"]["Foot"+side] for side in SIDES]
                              for r in prior[case]["sample_rows"]])
        ramp_in = smoothstep(timestamps/.14)
        for i, side in enumerate(SIDES):
            foot = "Foot"+side
            old_angles = np.asarray([angle(model.world(base_tracks, t)[model.ids[foot]][:3,:3]) for t in timestamps])
            # Keep airborne shoes on their existing swing arc; overlap downward transfer weights continuously.
            influence = (1-smoothstep((support[:,i]-.012)/.048))*ramp_in*strength
            desired = (PITCH-old_angles)*influence
            rim = 3
            weights = np.asarray([1, 3, 6, 7, 6, 3, 1], dtype=float)
            weights /= weights.sum()
            smoothed = np.convolve(np.pad(desired,(rim,rim),mode="edge"),weights,mode="valid")
            smoothed[0] = 0.
            fixes[foot] = limit_pitch_rate(old_angles + smoothed, old_angles)
        minima=[]
        rotations={foot:[] for foot in shoes}
        for i, (t, row) in enumerate(zip(timestamps, rows)):
            state = model.world(base_tracks, t)
            minimum=[]
            for f, points in shoes.items():
                index = model.ids[f]
                a = state[index].copy()
                a[:3,:3] = rotate_pitch(fixes[f][i])
                parent = state[model.parents[index]][:3,:3]
                q = pack["quaternion"](parent.T @ a[:3,:3])
                rotations[f].append(q)
                minimum.append(float(gaps(points, a, row["carrier"], intercept).min()))
            minima.append(min(minimum))
        minima=np.asarray(minima)
        floor=-minima
        roof=.006-minima
        # Start with the exact existing silhouette; the incoming v40 pose has both shoes in range.
        assert -.001 <= minima[0] <= .01
        floor[0]=roof[0]=0.
        offset=solver(floor, roof, 192.)
        new_hips=original_hips.copy()
        new_hips[:,1] += offset/SCALE
        original_animation, = (c for c in model.doc["animations"] if c["name"]==base_name)
        animation=deepcopy(original_animation)
        animation["name"]=new_name
        append=pack["append_accessor"]
        append_channel(model,doc,binary,append,animation,"Hips","translation",new_hips)
        for f, values in rotations.items():
            append_channel(model,doc,binary,append,animation,f,"rotation",values)
        doc["animations"].append(animation)
        dh=np.diff(offset)/np.diff(timestamps)
        result["cases"][case]={"clip":new_name,"original_clip":base_name,"duration":float(timestamps[-1]),
                               "frame_count":len(timestamps),"native_plane_intercept":intercept,
                               "extra_hip_height_min_max_dora":[float(offset.min()),float(offset.max())],
                               "extra_hip_peak_speed_dora_per_second":float(abs(dh).max()),
                               "hip_offsets_dora":offset.tolist()}
    path=output/"character.glb"
    path.write_bytes(pack["glb_bytes"](doc,binary))
    final=fit["Model"](path)
    assert final.doc["animations"][:-2]==model.doc["animations"]
    assert final.data[:len(model.data)]==model.data
    counter=0
    with (output/"SUPPORT_POINTS.csv").open("w",encoding="ascii",newline="\n") as csv:
        for case, spec in result["cases"].items():
            tracks=final.curves(spec["clip"])
            prev=model.curves(spec["original_clip"])
            times=tracks[model.ids["Hips"]]["translation"][0].astype(float)
            nodes=final.ids
            centers=np.asarray([row["carrier"] for row in trace[case]])
            samples=np.r_[np.concatenate([np.linspace(a,b,4,endpoint=False) for a,b in zip(times,times[1:])]),times[-1]]
            for i,t in enumerate(samples,1):
                root=np.asarray([np.interp(t,times,axis) for axis in centers.T])
                now, before=final.world(tracks,t),model.world(prev,t)
                for side in SIDES:
                    foot="Foot"+side
                    probes=((foot,shoes[foot],now),("Sole"+side,outsole[foot],now),("OldSole"+side,outsole[foot],before))
                    for phase,points,pose in probes:
                        for j,(x,y,z) in enumerate(coords(points, pose[nodes[foot]],root)):
                            counter+=1
                            csv.write(f"{counter},{case},{i},{phase},{j},{x:.9f},{y:.9f},{z:.9f}\n")
            spec["substeps"]=len(samples)
    result["rays"]=counter
    result["asset_sha256"]=sha256(path.read_bytes()).hexdigest()
    (output/"SUPPORT_PROFILE.json").write_text(json.dumps(result,indent=2)+"\n",encoding="utf-8")
    for case,spec in result["cases"].items():
        print(case,{k:v for k,v in spec.items() if k!="hip_offsets_dora"})
    print("rays",counter,"sha256",result["asset_sha256"])


if __name__=="__main__":
    main(Path(sys.argv[1]),Path(sys.argv[2]),float(sys.argv[3]))


