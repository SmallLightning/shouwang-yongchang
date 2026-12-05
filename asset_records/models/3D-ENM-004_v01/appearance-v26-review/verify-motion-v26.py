"""Verify the cloth revision against the frozen v25 skeleton and exported actions."""

import argparse
from hashlib import sha256
import json
from pathlib import Path
import runpy

import numpy as np


def verify(previous, current, source, asset, output):
    helpers = asset / "appearance-v14-review"
    z = runpy.run_path(str(helpers / "ground-walk.py"))
    h = runpy.run_path(str(helpers / "fit-coat-motion.py"))
    c = runpy.run_path(str(asset / "appearance-v18-review/verify-continuous-clearance.py"))
    baseline, baseline_data = z["glb"](previous)
    model, model_data = z["glb"](current)
    assert baseline["skins"][0]["joints"] == model["skins"][0]["joints"]
    assert baseline["nodes"][:-1] == model["nodes"][:-1]
    before, after = z["exported_curves"](baseline, baseline_data), z["exported_curves"](model, model_data)
    assert before.keys() == after.keys()
    for key, (mode, timestamps, values) in after.items():
        other_mode, other_timestamps, other_values = before[key]
        assert mode == other_mode and np.array_equal(timestamps, other_timestamps)
        assert np.array_equal(values, other_values), key
    old_bind = baseline["skins"][0]["inverseBindMatrices"]
    new_bind = model["skins"][0]["inverseBindMatrices"]
    assert np.array_equal(z["accessor"](baseline,baseline_data,old_bind),z["accessor"](model,model_data,new_bind))
    walk = [z["sample"](file, 479, 16 / 33.585) for file in (previous, current)]
    assert walk[0]["samples"] == walk[1]["samples"]
    assert model["images"][0].get("bufferView") is not None
    m = h["Model"](current)
    m.boxes = c["enclose_exported_cubes"](m)
    raw = m.curves
    upper = {}
    for clip in m.doc["animations"]:
        name = clip["name"]
        original = raw(name)
        duration = max(float(t[-1]) for group in original.values() for t, _ in group.values())
        normalized = {
            j: {f: (ts / duration, value) for f, (ts, value) in fields.items()}
            for j, fields in original.items()
        }
        m.curves = lambda _: normalized
        groups = [("sleeves_head", ("UpperArmL", "UpperArmR"), ("Head", "HairRoot"))]
        if name == "CrossArms":
            groups += [
                ("arms_body", ("ForearmL","HandL","ForearmR","HandR"), ("Chest","Spine","Hips","Neck","Head","HairRoot")),
                ("left_right", ("ForearmL","HandL"), ("ForearmR","HandR")),
                ("left_opposite_upper", ("ForearmL","HandL"), ("UpperArmR",)),
                ("right_opposite_upper", ("ForearmR","HandR"), ("UpperArmL",)),
            ]
        upper[name] = {}
        for labels, left, right in groups:
            h["SKIRTS"], h["LEGS"] = left, right
            proof = c["analyze"](m,h,name,.1/16)
            upper[name][labels] = proof["certified_projection_gap_lower_bound_blockbench_units"]
            assert upper[name][labels] is not None, (name, labels)
    report = {
        "candidate_sha256":sha256(current.read_bytes()).hexdigest(),
        "source_sha256":sha256(source.read_bytes()).hexdigest(),
        "joint_count":len(model["skins"][0]["joints"]),
        "identical_exported_channels":len(after),
        "identical_walk_samples":len(walk[1]["samples"]),
        "walk_limits":z["metrics"](walk[1]),
        "rigid_geometry_clearance_bb":upper,
    }
    output.write_text(json.dumps(report,indent=2)+"\n",encoding="utf-8")
    print(report)


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    for name in ("previous","current","source","asset","output"):
        parser.add_argument(name,type=Path)
    args = parser.parse_args()
    verify(args.previous,args.current,args.source,args.asset,args.output)
