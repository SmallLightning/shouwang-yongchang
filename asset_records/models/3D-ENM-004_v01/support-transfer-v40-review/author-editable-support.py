"""Create a replay source for the four terrain preview clips on top of v38 BBMODEL."""
from copy import deepcopy
from hashlib import sha256
import json
from pathlib import Path
import runpy
import sys
from uuid import NAMESPACE_URL, uuid5

import numpy as np

asset, output = map(Path, sys.argv[1:])
parent = asset / "stance-transition-v38-review/model.bbmodel"
source = json.loads(parent.read_bytes())
template, = [animation for animation in source["animations"] if animation["name"] == "Walk"]
old_count = len(source["animations"])
fit = runpy.run_path(str(asset / "appearance-v14-review/fit-coat-motion.py"))
helpers = runpy.run_path(str(asset / "appearance-v30-review/author-stops.py"))
model = fit["Model"](output / "character.glb")
profile = json.loads((output / "SUPPORT_PROFILE.json").read_bytes())
clips = [v[k] for k in ("original_clip", "clip") for v in profile["cases"].values()]
nodes = {value["name"]: uuid for uuid, value in template["animators"].items()}
metadata = {}
for name in clips:
    native = model.curves(name)
    time_errors, matrix_errors, translation_errors = [], [], []
    clip = deepcopy(template)
    duration = max(float(t[-1]) for track in native.values() for t, _ in track.values())
    clip.update(name=name, length=duration, loop="hold", selected=False,
                uuid=str(uuid5(NAMESPACE_URL, "yongchang/enm004/v40/clip/"+name)))
    clip["anim_time_update"], clip["blend_weight"] = "", ""
    for row in clip["animators"].values():
        row["keyframes"] = []
    for node, tracks in native.items():
        joint = model.nodes[node]["name"]
        animator = clip["animators"][nodes[joint]]
        assert set(tracks) <= {"translation", "rotation"}
        for field, (times, values) in tracks.items():
            channel = "rotation" if field == "rotation" else "position"
            for index, (t, value) in enumerate(zip(times, values)):
                if channel == "rotation":
                    matrix = fit["quaternion_matrix"](value)
                    vector = helpers["euler"](matrix)
                else:
                    bind = np.asarray(model.nodes[node].get("translation", [0, 0, 0]), dtype=float)
                    vector = (value - bind) * 16
                key = helpers["key"](name, joint, channel, index, float(t), vector)
                key["uuid"] = str(uuid5(NAMESPACE_URL, f"yongchang/enm004/v40/{name}/{joint}/{channel}/{index}"))
                key["data_points"] = [{axis: f"{v:.10f}" for axis, v in zip("xyz", vector)}]
                animator["keyframes"].append(key)
                reread = np.array([float(key["data_points"][0][axis]) for axis in "xyz"])
                time_errors.append(abs(key["time"]-float(t)))
                if channel == "rotation":
                    reconstructed = fit["rotations"](reread, "ZYX", (1, 1, 1))
                    matrix_errors.append(float(abs(reconstructed-matrix).max()))
                else:
                    translation_errors.append(float(abs(reread/16+bind-value).max()))
    metadata[name] = {"duration": duration, "new_keyframes": len(time_errors),
                      "max_timestamp_delta_seconds": max(time_errors),
                      "max_local_rotation_matrix_delta": max(matrix_errors),
                      "max_local_translation_delta_glb": max(translation_errors)}
    assert max(matrix_errors) < 1.e-6 and max(translation_errors) < 1.e-8
    source["animations"].append(clip)

uids = [key["uuid"] for clip in source["animations"] for animator in clip["animators"].values()
        for key in animator.get("keyframes", [])]
assert len(uids) == len(set(uids))
bb = output / "model.bbmodel"
bb.write_text(json.dumps(source, ensure_ascii=False, separators=(",", ":")), encoding="utf-8")
original = json.loads(parent.read_bytes())
assert all(original[k] == source[k] for k in original if k != "animations")
assert original["animations"] == source["animations"][:old_count]
result = {"existing_clips_preserved": old_count, "unique_keyframes": len(uids), "new_clips": metadata,
          "source_sha256": sha256(bb.read_bytes()).hexdigest()}
(output / "EDITABLE_SOURCE_CHECK.json").write_text(json.dumps(result, indent=2)+"\n", encoding="utf-8")
print(json.dumps(result, indent=2))

