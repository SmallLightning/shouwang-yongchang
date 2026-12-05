"""Align the crossover direction and lead the outer coat into the waist sash."""
import argparse
from copy import deepcopy
import json
from math import atan2, degrees
from pathlib import Path
import runpy
from uuid import NAMESPACE_URL, uuid5

import numpy as np


def reflect(part):
    x1,x2=part["from"][0],part["to"][0]
    part["from"][0],part["to"][0]=-x2,-x1
    part["origin"][0]=-part["origin"][0]
    x,y,z=part.get("rotation",[0,0,0])
    part["rotation"]=[x,-y,-z]
    faces=part["faces"]
    faces["east"],faces["west"]=faces["west"],faces["east"]
    for side in ("north","south","up","down"):
        uv=faces[side]["uv"]
        uv[0],uv[2]=uv[2],uv[0]


def strip(work, template, group, name, start, end, width, depth, role):
    # Start and end are on the visible surface; the remainder sits behind it.
    a,b=np.asarray(start,dtype=float),np.asarray(end,dtype=float)
    axis_y=(a-b)/np.linalg.norm(a-b)
    axis_x=np.array([axis_y[1],-axis_y[0],0])
    axis_x/=np.linalg.norm(axis_x)
    normal=np.cross(axis_x,axis_y)
    center=(a+b)/2+normal*depth/2
    half=np.array([width,np.linalg.norm(a-b),depth])*0.5
    shape=deepcopy(template)
    shape.update({
        "name":name,"uuid":str(uuid5(NAMESPACE_URL,"yongchang/enm004/v21/"+name)),
        "origin":np.round(center,6).tolist(),
        "from":np.round(center-half,6).tolist(),
        "to":np.round(center+half,6).tolist(),
        "rotation":[round(degrees(atan2(axis_y[2],normal[2])),6),0,round(degrees(atan2(axis_x[1],axis_x[0])),6)],
    })
    work.paint(shape,role,0)
    work.model["elements"].append(shape)
    group["children"].append(shape["uuid"])


def main():
    parser=argparse.ArgumentParser()
    for name in ("baseline","shape_helper","output"):
        parser.add_argument(name,type=Path)
    args=parser.parse_args()
    baseline=json.loads(args.baseline.read_bytes())
    helpers=runpy.run_path(str(args.shape_helper))
    model=helpers["LowerLeg"](deepcopy(baseline))
    model.paint.__globals__["BASE"].update({
        "placket":(92,68,62), "waist placket":(91,67,61),
    })
    existing=model.by_name
    for part in (
        "underlap gray at neck","underlap gray across chest",
        "overlap gray at neck","overlap gray across chest",
        "outer left stitched fold","outer right upper stitched fold",
    ):
        reflect(existing[part])
    existing["outer left stitched fold"]["name"]="right upper underfold"
    existing["outer right upper stitched fold"]["name"]="left leading upper fold"
    for name in ("long inner overlap","outer right wrap to chest"):
        old=existing[name]
        model.owner[old["uuid"]]["children"].remove(old["uuid"])
        model.model["elements"].remove(old)
    template=existing["outer right wrap to chest"]
    chest_group=model.owner[template["uuid"]]
    spine_group=model.owner[existing["waist coat base"]["uuid"]]
    strip(model,template,chest_group,"leading chest placket",(-1.04,22.81,-2.163),
          (.63,18.18,-2.199),.965,.425,"placket")
    strip(model,template,spine_group,"placket returned into waist sash",(.19,19.46,-2.094),
          (1.44,15.65,-2.055),.918,.528,"waist placket")
    assert all(model.model[k]==baseline[k] for k in ("groups","animations"))
    with args.output.open("xb") as file:
        file.write(model.finish())


if __name__=="__main__":
    main()
