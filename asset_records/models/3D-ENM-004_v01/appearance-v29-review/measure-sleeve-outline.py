"""Measure the sleeve's outside boundary at a few shared rest heights in the final meshes."""

import argparse
import json
from pathlib import Path
import runpy

import numpy as np

HEIGHTS_BB=(22.8,23.4,24.0,24.6,25.2)


def outline(path, suite):
    doc,buffer=suite["glb"](path)
    row=doc["meshes"][0]["primitives"][0]
    attr=row["attributes"]
    acc=suite["accessor"]
    pts=acc(doc,buffer,attr["POSITION"])*16
    js=acc(doc,buffer,attr["JOINTS_0"])[:,0]
    faces=acc(doc,buffer,row["indices"]).astype(int).reshape(-1,3)
    answer={}
    for joint,sign in (("UpperArmL",-1),("UpperArmR",1)):
        idx,=(i for i,node in enumerate(doc["nodes"]) if node["name"]==joint)
        faces_for_arm=faces[np.all(js[faces]==idx,axis=1)]
        mesh=pts[faces_for_arm]
        widths={}
        for y in HEIGHTS_BB:
            collected=[]
            for a,b in ((0,1),(1,2),(2,0)):
                lo,hi=mesh[:,a],mesh[:,b]
                dyd=hi[:,1]-lo[:,1]
                crossing=((lo[:,1]-y)*(hi[:,1]-y)<0)&(abs(dyd)>1e-12)
                points=lo[crossing]+(hi[crossing]-lo[crossing])*((y-lo[crossing,1])/dyd[crossing])[:,None]
                collected.extend((points[:,0]*sign).tolist())
            widths[str(y)] = float(max(collected)) if collected else None
        answer[joint]=widths
    return answer


def main():
    parser=argparse.ArgumentParser()
    for field in ("tool","v28","v29","output"):
        parser.add_argument(field,type=Path)
    args=parser.parse_args()
    run=runpy.run_path(str(args.tool))
    data={"units":"Blockbench units, from centerline","sampled_rest_plane_y_bb":HEIGHTS_BB,
          "v28":outline(args.v28,run),"v29":outline(args.v29,run)}
    args.output.write_text(json.dumps(data,indent=2)+"\n",encoding="utf-8")
    print(data)


if __name__=="__main__":
    main()
