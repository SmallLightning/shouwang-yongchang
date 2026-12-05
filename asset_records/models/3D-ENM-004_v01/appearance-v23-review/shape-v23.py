"""Reduce outward travel while entering and releasing CrossArms."""
import argparse
from copy import deepcopy
import json
from pathlib import Path

NEW={"UpperArmL":("65","0","-9"), "ForearmL":("0","0","0")}
TIME={.22,.78}


def marked(model):
    clip,=(c for c in model["animations"] if c["name"]=="CrossArms")
    for name in NEW:
        track,=(t for t in clip["animators"].values() if t["name"]==name)
        frames=[frame for frame in track["keyframes"] if frame["channel"]=="rotation" and frame["time"] in TIME]
        assert len(frames)==2
        for frame in sorted(frames,key=lambda f:f["time"]):
            yield name,frame


if __name__=="__main__":
    parser=argparse.ArgumentParser()
    parser.add_argument("source",type=Path)
    parser.add_argument("output",type=Path)
    args=parser.parse_args()
    original=json.loads(args.source.read_bytes())
    revised=deepcopy(original)
    for name,frame in marked(revised):
        frame["data_points"]=[dict(zip("xyz",NEW[name]))]
    restored=deepcopy(revised)
    for (_,new),(_,old) in zip(marked(restored),marked(original),strict=True):
        new["data_points"]=old["data_points"]
    assert restored==original
    with args.output.open("x",encoding="utf-8") as file:
        json.dump(revised,file,ensure_ascii=False,separators=(",",":"))
