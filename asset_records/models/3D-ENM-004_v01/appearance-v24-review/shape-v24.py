"""Fold the sleeve crown over the shoulder with narrower, seated bevels."""
import argparse
from copy import deepcopy
import json
from math import atan2,degrees,hypot,sin,cos
from pathlib import Path
import runpy
from uuid import NAMESPACE_URL,uuid5


PALETTE={
    "shoulder crown":(107,81,74),
    "shoulder bevel":(102,76,70),
    "sleeve cloth":(105,78,72),
    "sleeve edge":(97,73,68),
}


def box(work,cube,side,p1,p2,angle,role):
    lo,hi=sorted((side*p1[0],side*p2[0]))
    assert lo<hi and p1[1]<p2[1] and p1[2]<p2[2]
    cube.update({"from":[lo,p1[1],p1[2]], "to":[hi,p2[1],p2[2]],"rotation":[0,0,side*angle],
                 "origin":[round((lo+hi)/2,6),round((p1[1]+p2[1])/2,6),round((p1[2]+p2[2])/2,6)]})
    work.paint(cube,role,0)


def rail(work,cube,side,start,end,z,depth,role):
    run=end[0]-start[0]; fall=end[1]-start[1]
    angle=atan2(fall,run)
    span=hypot(run,fall)/2
    cx=(start[0]+end[0])/2+sin(angle)*depth/2
    cy=(start[1]+end[1])/2-cos(angle)*depth/2
    box(work,cube,side,[round(cx-span,6),round(cy-depth/2,6),z[0]],
        [round(cx+span,6),round(cy+depth/2,6),z[1]],round(degrees(angle),6),role)


def add(work,parent,name):
    original=work.by_name[parent]
    new=deepcopy(original)
    new.update(name=name,uuid=str(uuid5(NAMESPACE_URL,"yongchang/enm004/v24/"+name)))
    work.model["elements"].append(new)
    work.owner[original["uuid"]]["children"].append(new["uuid"])
    return new


def replace(work):
    known=work.by_name
    box(work,known["upper shoulder drape"],1,(-1.29,22.25,-1.81),(1.29,23.92,1.79),0,"shoulder bevel")
    for side,tag,name in ((-1,"L","left"),(1,"R","right")):
        # The chest bridge remains beneath the rotating sleeve crown.
        rail(work,known["shoulder join "+name],side,(.98,24.17),(3.45,22.94),
             (-1.709,1.722),1.64,"shoulder crown")
        box(work,known[f"upper short sleeve {tag}"],side,(3.047,18.29,-1.815),
            (5.642,22.12,1.727),-3.2,"sleeve cloth")
        rail(work,known[f"bridging shoulder cloth {tag}"],side,(2.73,23.51),(5.374,21.905),
             (-1.618,1.641),1.705,"shoulder crown")
        rail(work,known[f"sloped ochre top {tag}"],side,(3.038,23.275),(5.319,21.835),
             (-1.857,-1.159),1.582,"shoulder bevel")
        rear=add(work,f"bridging shoulder cloth {tag}",f"rear sleeve crown bevel {tag}")
        rail(work,rear,side,(2.994,23.231),(5.267,21.798),(1.137,1.842),1.553,"shoulder bevel")
        box(work,known[f"sleeve side fold {tag}"],side,(3.465,19.348,-1.831),
            (5.651,20.807,1.697),-2.25,"sleeve edge")


if __name__=="__main__":
    cli=argparse.ArgumentParser()
    for key in ("source","builder","output"):
        cli.add_argument(key,type=Path)
    a=cli.parse_args()
    original=json.loads(a.source.read_bytes())
    toolkit=runpy.run_path(str(a.builder))
    maker=toolkit["LowerLeg"](deepcopy(original))
    maker.paint.__globals__["BASE"].update(PALETTE)
    replace(maker)
    assert original["animations"]==maker.model["animations"] and original["groups"]==maker.model["groups"]
    with a.output.open("xb") as out:
        out.write(maker.finish())
