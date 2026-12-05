"""Lift the left skirt slightly around the two shin-clearance approaches."""

import argparse
import json
from math import cos, pi, sin
from pathlib import Path
from uuid import NAMESPACE_URL, uuid5


def apply(source, destination):
    model=json.loads(source.read_bytes())
    clip,=(a for a in model["animations"] if a["name"]=="DeepBend")
    skirt,=(a for a in clip["animators"].values() if a["name"]=="SkirtL")
    for key in skirt["keyframes"]:
        if key["channel"]!="position":
            continue
        turn=min(key["time"],1-key["time"])
        distance=abs(turn-.22)
        if distance>=.067:
            continue
        height=.34*(1+cos(pi*distance/.067))/2
        point,=key["data_points"]
        point["y"]=str(round(float(point["y"])+height,8))
    for joint,side in (("UpperArmL",-1),("UpperArmR",1)):
        arm,=(track for track in clip["animators"].values() if track["name"]==joint)
        assert not arm.get("keyframes")
        arm["keyframes"]=[
            {"channel":"rotation","time":round(index/30,9),"interpolation":"linear",
             "uuid":str(uuid5(NAMESPACE_URL,f"yongchang/enm004/v27/deepbend/{joint}/rotation/{index}")),
             "data_points":[{"x":"0","y":"0","z":str(round(side*1.6*sin(pi*index/30)**2,8))}]}
            for index in range(31)
        ]
    with destination.open("x",encoding="utf-8") as file:
        json.dump(model,file,ensure_ascii=False,separators=(",",":"))


if __name__=="__main__":
    p=argparse.ArgumentParser()
    p.add_argument("source",type=Path)
    p.add_argument("destination",type=Path)
    args=p.parse_args()
    apply(args.source,args.destination)
