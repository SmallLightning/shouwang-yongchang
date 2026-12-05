"""Refine the right skirt briefly around the first toe-off."""
import json
from math import cos,pi
from pathlib import Path
import sys

source,target=map(Path,sys.argv[1:])
project=json.loads(source.read_bytes())
start,=(clip for clip in project["animations"] if clip["name"]=="Walk_Start_DRAFT")
skirt,=(animator for animator in start["animators"].values() if animator["name"]=="SkirtR")
for key in skirt["keyframes"]:
    local = (float(key["time"]) - .17) / .0125
    if key["channel"] == "rotation" and abs(local) < 1:
        value = key["data_points"][0]
        value["x"] = str(round(float(value["x"]) - .92 * (.5 + .5*cos(pi*local)),10))
with target.open("x",encoding="utf-8") as out:
    json.dump(project,out,ensure_ascii=False,separators=(",",":"))