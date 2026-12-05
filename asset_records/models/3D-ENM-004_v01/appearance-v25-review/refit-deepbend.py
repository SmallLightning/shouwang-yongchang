"""Give the refitted left skirt enough space during DeepBend."""

import argparse
import json
from pathlib import Path

PEAK_UP_BB = 0.10


def adjust(source, target):
    model = json.loads(source.read_bytes())
    clip, = (clip for clip in model["animations"] if clip["name"] == "DeepBend")
    skirt, = (bone for bone in clip["animators"].values() if bone["name"] == "SkirtL")
    apex, = (key for key in skirt["keyframes"] if key["channel"] == "position" and key["time"] == 0.5)
    point, = apex["data_points"]
    assert float(point["y"]) == 0
    point["y"] = str(round(float(point["y"]) + PEAK_UP_BB, 4))
    with target.open("x", encoding="utf-8") as output:
        json.dump(model, output, ensure_ascii=False, separators=(",", ":"))


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("source", type=Path)
    parser.add_argument("target", type=Path)
    args = parser.parse_args()
    adjust(args.source, args.target)
