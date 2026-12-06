"""Append cart grip clips to a copy of the field farmer without changing its mesh."""
import argparse
import json
from pathlib import Path

from bake_worksite_grips import clip, MODES, GAME, PROJECT, GLB


def build(output):
    paths=dict(line.split(",",1) for line in (GAME/"APackActors.csv").read_text(encoding="utf-8").splitlines())
    glb=GLB(PROJECT/paths["farmer"])
    names={node["name"]:i for i,node in enumerate(glb.d["nodes"])}
    animations={a["name"]:a for a in glb.d["animations"]}
    target=output/"candidate-assets/motion/worksite/farmer.glb"
    target.parent.mkdir(parents=True,exist_ok=True)
    profile=MODES["front"]
    result={}
    for new,original,reverse in zip(profile["clips"],("Walk","Walk","Idle"),(False,True,False)):
        err,duration,_=clip(glb,names,animations[original],profile,new,reverse)
        result[new]={"max_wrist_error_H":err,"seconds":duration}
    glb.save(target)
    (output/"carter-grip.json").write_text(json.dumps(result,indent=2)+"\n",encoding="utf-8")


if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("output",type=Path)
    build(parser.parse_args().output)
