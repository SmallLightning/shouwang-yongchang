"""Adjust the two existing midpoint position keys of DeepBend."""

import argparse
from copy import deepcopy
import json
from pathlib import Path


KEYS = {
    "SkirtL": ({"x":"0","y":"0","z":"0.48"}, {"x":"-0.32","y":"0","z":"0.37"}),
    "SkirtR": ({"x":"0.192","y":"0","z":"0"}, {"x":"0.192","y":"0","z":"0.045"}),
}


def keys(model):
    clip, = (clip for clip in model["animations"] if clip["name"] == "DeepBend")
    for branch in KEYS:
        animator, = (value for value in clip["animators"].values() if value["name"] == branch)
        anchors = [frame for frame in animator["keyframes"] if frame["channel"] == "position"]
        assert [frame["time"] for frame in anchors] == [0,.5,1]
        assert all(frame["interpolation"] == "linear" for frame in anchors)
        yield branch, anchors[1]


def main():
    p = argparse.ArgumentParser()
    p.add_argument("baseline",type=Path)
    p.add_argument("output",type=Path)
    args = p.parse_args()
    original = json.loads(args.baseline.read_bytes())
    result = deepcopy(original)
    for branch, frame in keys(result):
        expected, replacement = KEYS[branch]
        assert frame["data_points"] == [expected], branch
        frame["data_points"] = [replacement]
    check = deepcopy(result)
    for branch, frame in keys(check):
        frame["data_points"] = [KEYS[branch][0]]
    assert check == original
    with args.output.open("x",encoding="utf-8") as destination:
        json.dump(result,destination,ensure_ascii=False,separators=(",",":"))


if __name__ == "__main__":
    main()
