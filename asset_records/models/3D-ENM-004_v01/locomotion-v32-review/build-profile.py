"""Build Dora forward travel from the stance shoe of the authored Walk."""
import argparse
import hashlib
import json
from pathlib import Path
import runpy

import numpy as np

SCALE = 16 / 33.585
SIDES = ("FootR", "FootL")
STEPS = 240


def shoe_vertices(model):
    attrs = model.doc["meshes"][0]["primitives"][0]["attributes"]
    points = model.acc(attrs["POSITION"])
    joint = model.acc(attrs["JOINTS_0"])[:, 0]
    inverse = model.acc(model.doc["skins"][0]["inverseBindMatrices"]).reshape(-1,4,4).transpose(0,2,1)
    return {name: np.c_[points[joint==model.ids[name]], np.ones(np.count_nonzero(joint==model.ids[name]))]
                  @ inverse[model.ids[name]].T for name in SIDES}


def travel(model, shoes):
    track = model.curves("Walk")
    assert abs(max(t[-1] for group in track.values() for t, _ in group.values()) - 1) < 1e-6
    distances = [0.]
    for step in range(STEPS):
        shoe = SIDES[step // (STEPS // 2)]
        foot = model.ids[shoe]
        a, middle, b = (model.world(track, u / STEPS)[foot] for u in (step, step + .5, step + 1))
        vertex = shoes[shoe][int((shoes[shoe] @ middle.T)[:,1].argmin())]
        v = (b @ vertex - a @ vertex)[2] * SCALE
        assert v > 0, (step,v)
        distances.append(distances[-1] + float(v))
    return distances


def main(asset, build):
    origin = asset / "appearance-v31-review"
    path = origin / "character.glb"
    model = runpy.run_path(str(asset/"appearance-v14-review/fit-coat-motion.py"))["Model"](path)
    draft = json.loads((origin/"START_RECIPE_FINAL.json").read_bytes())
    digest = hashlib.sha256(path.read_bytes()).hexdigest()
    distances = travel(model, shoe_vertices(model))
    assert abs(distances[1] * STEPS - draft["end_speed_dora_per_second"]) < .01
    settings = {"glb_sha256": digest,"start_duration":draft["duration"],"start_distance":draft["root_travel_dora"],
                "start_exponent":draft["root_exponent"],"walk_samples_per_second":STEPS,
                "walk_distance_per_cycle":distances[-1],"walk_forward_table":distances,
                "walk_midpoint_contact":"right first half; left second half",
                "stop_root":"fixed at handoff in the reference controller"}
    (build/"ROOT_PROFILE.json").write_text(json.dumps(settings,indent=2)+"\n",encoding="utf-8")
    vector = ",\n    ".join(", ".join(f"{n:.10f}" for n in distances[idx:idx+8]) for idx in range(0,len(distances),8))
    config = f"""return {{
    startDuration = {draft["duration"]:.9f},
    startDistance = {draft["root_travel_dora"]:.10f},
    startExponent = {draft["root_exponent"]:.10f},
    steps = {STEPS},
    walk = {{
    {vector}
    }},
}}
"""
    (build/"root-profile.lua").write_text(config,encoding="utf-8")
    print(digest, "distance per walk cycle", distances[-1])


if __name__ == "__main__":
    cli=argparse.ArgumentParser()
    cli.add_argument("asset",type=Path)
    cli.add_argument("build",type=Path)
    a=cli.parse_args()
    main(a.asset,a.build)
