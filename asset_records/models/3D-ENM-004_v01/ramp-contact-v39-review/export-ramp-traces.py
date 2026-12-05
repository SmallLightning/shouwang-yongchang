"""Make full ramp trace previews from the checked sampled poses, preserving prior clips."""
from copy import deepcopy
from hashlib import sha256
import json
from pathlib import Path
import runpy
import sys

import numpy as np

asset, output = map(Path, sys.argv[1:])
source = runpy.run_path(str(output / "solve-ramp-contact.py"))
packer = runpy.run_path(str(asset / "stance-transition-v38-review/author-stance.py"))
spec = json.loads((output / "CONTACT_GEOMETRY.json").read_bytes())
chosen = spec["case_controls"]
unused, model, clips = source["solve"](asset, output, chosen["falloff"], chosen["tilt"], write_rays=False)
fit = runpy.run_path(str(asset / "appearance-v14-review/fit-coat-motion.py"))
names = {"RAMP": "Ramp_Stop_Trace_DRAFT", "RAMP_RESTART": "Ramp_Restart_Trace_DRAFT"}
asset_base = asset / "stance-transition-v38-review/character.glb"
kept = fit["Model"](asset_base)
assert model.nodes == kept.nodes
document = deepcopy(kept.doc)
binary = bytearray(kept.data)
binary.extend(b"\0" * (-len(binary) % 4))

for case, rows in clips.items():
    name = names[case]
    times = np.array([row["t"] - rows[0][1]["t"] for _, row, _, _ in rows])[:, None]
    assert np.all(np.diff(times[:,0]) > 0)
    animation = {"name": name, "channels": [], "samplers": []}
    inputs = packer["append_accessor"](document, binary, times)
    for i, node in enumerate(model.nodes):
        if i not in rows[0][3] or i not in model.doc["skins"][0]["joints"]:
            continue
        parent = model.parents.get(i)
        local = np.stack([np.linalg.inv(new[parent]) @ new[i] if parent is not None else new[i]
                          for _, _, _, new in rows])
        positions = local[:, :3, 3]
        rotations = np.asarray([packer["quaternion"](matrix) for matrix in local[:, :3, :3]])
        assert np.allclose(np.linalg.norm(rotations, axis=1), 1, atol=1e-7)
        for field, values, default in (("translation", positions, [0,0,0]),
                                       ("rotation", rotations, [0,0,0,1])):
            if np.max(abs(values - node.get(field, default))) < 1e-8:
                continue
            animation["channels"].append({"sampler": len(animation["samplers"]), "target": {"node": i, "path": field}})
            animation["samplers"].append({"input": inputs, "output": packer["append_accessor"](document, binary, values),
                                           "interpolation": "LINEAR"})
    document["animations"].append(animation)

glb = output / "character.glb"
glb.write_bytes(packer["glb_bytes"](document, binary))
candidate = fit["Model"](glb)
assert candidate.doc["animations"][:-2] == kept.doc["animations"]
assert candidate.data[:len(kept.data)] == kept.data
loader = runpy.run_path(str(asset / "locomotion-v32-review/build-profile.py"))
shoes = {k: np.unique(np.round(v, 9), axis=0) for k, v in loader["shoe_vertices"](candidate).items()}
report = {}
counter = 0
with (output / "RAY_POINTS.csv").open("w", encoding="ascii", newline="\n") as stream:
    for case, rows in clips.items():
        curve = candidate.curves(names[case])
        max_delta = 0.
        for frame, row, _, expected in rows:
            time = row["t"] - rows[0][1]["t"]
            pose = candidate.world(curve, time)
            max_delta = max(max_delta, max(float(np.max(abs(pose[i] - expected[i]))) for i in expected))
            for foot, local in shoes.items():
                points = (local @ pose[candidate.ids[foot]].T)[:, :3] * source["SCALE"] * [-1, 1, -1] + row["carrier"]
                for j, (x, y, z) in enumerate(points):
                    counter += 1
                    stream.write(f"{counter},{case},{frame},{foot},{j},{x:.9f},{y:.9f},{z:.9f}\n")
        assert max_delta < 2e-5
        report[case] = {"clip": names[case], "total_pose_samples": len(rows),
                        "duration": rows[-1][1]["t"] - rows[0][1]["t"], "max_pose_matrix_delta": max_delta}
report["rays"] = counter
report["candidate_sha256"] = sha256(glb.read_bytes()).hexdigest()
report["baseline_sha256"] = spec["baseline_sha256"]
report["preserved_asset_sha256"] = sha256(asset_base.read_bytes()).hexdigest()
spec["rays"] = counter
(output / "CONTACT_GEOMETRY.json").write_text(json.dumps(spec, indent=2) + "\n", encoding="utf-8")
(output / "EXPORTED_TRACES.json").write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
print(json.dumps(report, indent=2))


