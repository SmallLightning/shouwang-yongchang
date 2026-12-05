"""Refit the sleeve to open toward its cuff while retaining a continuous crown."""

import argparse
from hashlib import sha256
import json
from math import cos,radians,sin
from pathlib import Path
import runpy

CLOTH={"sleeve broad cloth":(105,79,73),"sleeve turned cloth":(104,78,72),
       "sleeve fold hem":(104,78,72),"crown soften":(106,80,74)}

def pospart(work,side):
    d=work.by_name
    origin=d[f"upper short sleeve {side}"]["origin"]
    # Set the new fall around a point near the upper seam and convert the
    # translation back to the original pivot so all old cross-section walls coincide.
    s=1 if side=="R" else -1
    anchor=(s*4.42,25.84,origin[2])
    old=radians(-3.2*s)
    new=radians(4.0*s)
    dx,dy=anchor[0]-origin[0],anchor[1]-origin[1]
    old_x,old_y=cos(old)*dx-sin(old)*dy,sin(old)*dx+cos(old)*dy
    new_x,new_y=cos(new)*dx-sin(new)*dy,sin(new)*dx+cos(new)*dy
    shift=[old_x-new_x,old_y-new_y,0]
    names=[f"upper short sleeve {side}"]+[f"upper short sleeve {side} rounded section {i}" for i in (1,2,4,5)]
    for index,name in enumerate(names):
        box=d[name]
        for field in ("origin","from","to"):
            box[field]=[round(v+q,7) for v,q in zip(box[field],shift)]
        box["rotation"]=[0,0,4*s]
        outer_index=4 if s>0 else 1
        near_outer=3 if s>0 else 2
        if index==outer_index:
            box["to"][1]-=.15
        elif index==near_outer:
            box["to"][1]-=.055
        work.paint(box,"sleeve broad cloth" if index==0 else "sleeve turned cloth",0)

    bridge=d[f"bridging shoulder cloth {side}"]
    for field,amount in (("from",.034),("to",-.034)):
        bridge[field][2]+=amount
    work.paint(bridge,"crown soften",0)
    for label,field in (("sloped ochre top","from"),("rear sleeve crown bevel","to")):
        box=d[f"{label} {side}"]
        box[field][2]+= .055 if field=="from" else -.055
        work.paint(box,"sleeve turned cloth",0)
    ring=d[f"sleeve folded edge {side}"]
    ring["from"][2]+=.21
    ring["to"][2]-=.07
    ring["to"][1]-=.20
    work.paint(ring,"sleeve fold hem",0)


def main():
    cli=argparse.ArgumentParser()
    for item in ("baseline","builder","target","audit"):
        cli.add_argument(item,type=Path)
    a=cli.parse_args()
    raw=a.baseline.read_bytes()
    before=json.loads(raw)
    model=json.loads(raw)
    w=runpy.run_path(str(a.builder))["LowerLeg"](model)
    w.paint.__globals__["BASE"].update(CLOTH)
    for side in ("L","R"):
        pospart(w,side)
    assert before["groups"]==model["groups"] and before["animations"]==model["animations"]
    result=w.finish()
    with a.target.open("xb") as f:
        f.write(result)
    packet={"baseline_sha256":sha256(raw).hexdigest(),"source_sha256":sha256(result).hexdigest(),
            "sleeve_rest_taper_deg_before_after":[-3.2,4.0],"arm_volume_modeling_changed":True,
            "sleeve_outer_upper_lip_trim_bb":.15,"animation_and_bind_groups_unchanged":True}
    a.audit.write_text(json.dumps(packet,indent=2)+"\n",encoding="utf-8")


if __name__=="__main__":
    main()
