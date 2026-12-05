"""Apply a measured vertical Walk correction to the lengthened lower rig."""

import argparse
import json
from pathlib import Path
import runpy


def main():
    parser = argparse.ArgumentParser()
    for name in ("source", "shape_glb", "walking_tool", "output"):
        parser.add_argument(name, type=Path)
    args = parser.parse_args()
    tools = runpy.run_path(str(args.walking_tool))
    model = json.loads(args.source.read_bytes())
    keyframes = tools["walk_hips"](model)["keyframes"]
    ground = tools["sample"](args.shape_glb, 120, 1.0)["samples"]
    assert len(keyframes) == len(ground) == 121
    corrected = []
    for keyframe, (time, left, right) in zip(keyframes, ground):
        assert abs(time - keyframe["time"]) < 1e-6
        point, = keyframe["data_points"]
        assert float(point["x"]) == float(point["z"]) == 0
        corrected.append(float(point["y"]) - 16 * min(left, right))
    assert abs(corrected[0] - corrected[-1]) < 1e-5
    corrected[-1] = corrected[0]
    for frame, offset in zip(keyframes, corrected):
        frame["data_points"][0]["y"] = repr(offset)
    with args.output.open("x", encoding="utf-8") as target:
        json.dump(model, target, ensure_ascii=False, separators=(",", ":"))
    print(f"Regrounded {len(corrected)} keys: {min(corrected):.8f} to {max(corrected):.8f} BB units")


if __name__ == "__main__":
    main()
