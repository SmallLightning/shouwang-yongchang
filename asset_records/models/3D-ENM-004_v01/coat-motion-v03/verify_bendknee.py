
import hashlib
import json
from pathlib import Path
import sys

import numpy as np

HERE = Path(__file__).resolve().parent
BASE = HERE.parent / "coat-motion-v02"
sys.path.insert(0, str(BASE))
import verify_clearance as shared

CHANGES = {("BendKnee", "SkirtR", "rotation")}

def evaluate(path):
    model = shared.Model(path)
    curve = model.curves("BendKnee")
    rows = []
    for t in np.linspace(0, 1, 121):
        pose = model.world(curve, t)
        legs = shared.concatenated(
            shared.transform(model.boxes[model.ids[bone]], pose[model.ids[bone]])
            for bone in shared.LEGS
        )
        counts = []
        for bone in shared.SKIRTS:
            joint = model.ids[bone]
            skirt = shared.transform(model.boxes[joint], pose[joint])
            counts.append(int(np.count_nonzero(shared.overlaps(skirt, legs))))
        rows.append((round(float(t), 6), *counts))

    return model, {
        "sha256": hashlib.sha256(path.read_bytes()).hexdigest(),
        "total_pairs_left_right": [sum(row[i] for row in rows) for i in (1, 2)],
        "peak_pairs_left_right": [max(row[i] for row in rows) for i in (1, 2)],
        "contact_samples_left_right": [sum(row[i] > 0 for row in rows) for i in (1, 2)],
        "pairs_by_time": rows,
    }

def main(output):
    shared.check_source(BASE / "model.bbmodel", HERE / "model.bbmodel", changes=CHANGES)
    old, baseline = evaluate(BASE / "character.glb")
    new, revision = evaluate(HERE / "character.glb")
    shared.check_glb(old, new, changes=CHANGES)
    assert baseline["total_pairs_left_right"] == [121, 1783]
    assert revision["total_pairs_left_right"] == [121, 11]
    source = json.loads((HERE / "model.bbmodel").read_bytes())
    bend, = (clip for clip in source["animations"] if clip["name"] == "BendKnee")
    assert bend["length"] == 1 and bend["loop"] == "loop"
    skirt, = (track for track in bend["animators"].values() if track.get("name") == "SkirtR")
    rotation = [key for key in skirt["keyframes"] if key["channel"] == "rotation"]
    assert len(rotation) == 25 and rotation[0]["time"] == 0 and rotation[-1]["time"] == 1
    assert rotation[0]["data_points"] == rotation[-1]["data_points"] == [dict.fromkeys("xyz", "0.0")]
    data = {"clip": "BendKnee", "sample_rate_per_second": 120,
            "unit": "overlapping rigid cube pairs", "baseline_v02": baseline, "revision_v03": revision}
    output.write_text(json.dumps(data, indent=2) + "\n", encoding="utf-8", newline="\n")
    print("BendKnee skirt / leg overlaps:", baseline["total_pairs_left_right"],
          "->", revision["total_pairs_left_right"])

if __name__ == "__main__":
    assert len(sys.argv) <= 2, "usage: python verify_bendknee.py [output.json]"
    main(Path(sys.argv[1]) if len(sys.argv) == 2 else HERE / "CLEARANCE.json")
