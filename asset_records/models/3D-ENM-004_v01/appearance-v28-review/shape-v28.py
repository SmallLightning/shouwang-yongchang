"""Fit the slanted sash and a pair of unequal ends of the same folded strip."""

import argparse
from hashlib import sha256
import json
from pathlib import Path
import runpy


SASH=(145,126,106)
UNDER=(148,127,107)
SHORT=(183,162,143)
LONG=(168,148,130)
PALETTE={"v28 sash":SASH,"v28 tucked fold":UNDER,"v28 inner cloth":SHORT,"v28 outer cloth":LONG}


def change(c, bounds, pivot, rot=None):
    c["from"],c["to"]=[list(p) for p in bounds]
    c["origin"]=list(pivot)
    if rot is None:
        c.pop("rotation",None)
    else:
        c["rotation"]=list(rot)
    assert all(a<b for a,b in zip(*bounds))


def paint(work,cube,role,face_pattern):
    start=len(work.rects)
    work.paint(cube,role,0)
    env=work.paint.__globals__
    band_center=PALETTE[role]
    for i,face in enumerate(env["FACES"]):
        if face in ("up","down"):
            continue
        light=env["LIGHT"][face]
        x,y,_,_=work.rects[start+i]
        for row in range(8):
            for col in range(8):
                shade=face_pattern(row,col,face)
                color=tuple(round(c*light)+shade for c in band_center)
                work.atlas.putpixel((x+col,y+row),(*color,255))


def overlap_weave(row,col,face):
    # Paint the overlap line into the surface. There is no coincident raised strip.
    return (3,4,1,-10,1,3,2,-3)[row]+(2 if col in (2,3) else 0)


def folded_cloth(row,col,face):
    # Stable broad value regions and a small dark selvage at the outer texel.
    return (-7,-4,0,3,3,1,-2,-5)[col] - (4 if row == 7 else 0)


def place(work):
    c=work.by_name
    for face,front,back in (("front",-2.28,-1.90),("rear",1.90,2.28)):
        rail=c[f"slanted {face} sash"]
        change(rail,((-2.80,19.165,front),(2.80,20.415,back)),(0,19.79,(front+back)/2),(0,0,-14.5))
        paint(work,rail,"v28 sash",overlap_weave)
        ridge=c[f"overlap line {face}"]
        work.owner[ridge["uuid"]]["children"].remove(ridge["uuid"])
        work.model["elements"].remove(ridge)
    for side,sign,y in (("L",-1,20.49),("R",1,19.09)):
        x0,x1=sorted((sign*2.55,sign*2.95))
        side_piece=c[f"sash side return {side}"]
        change(side_piece,((x0,y-.625,-2.07),(x1,y+.625,2.11)),((x0+x1)/2,y,.02))
        paint(work,side_piece,"v28 sash",overlap_weave)
    knot=c["flat left front knot"]
    change(knot,((-2.50,19.70,-2.52),(-1.85,20.38,-2.15)),(-2.175,20.04,-2.335))
    paint(work,knot,"v28 tucked fold",folded_cloth)
    upper=c["fold tucked under left front sash"]
    change(upper,((-2.60,18.57,-2.74),(-1.49,20.50,-2.19)),(-2.045,19.535,-2.465))
    paint(work,upper,"v28 tucked fold",folded_cloth)
    inner=c["liner tucked into sash"]
    change(inner,((-2.74,18.37,-2.94),(-1.53,19.82,-2.42)),(-2.135,19.095,-2.68))
    paint(work,inner,"v28 tucked fold",folded_cloth)
    short=c["inner long plain hanging strip"]
    short["name"]="inner short folded cloth end"
    change(short,((-2.30,10.84,-2.88),(-1.47,19.45,-2.62)),(-1.895,18.79,-2.70),(3.45,0,-1.5))
    for field in ("from","to","origin"):
        short[field][2]=round(short[field][2]+.14,6)
    paint(work,short,"v28 inner cloth",folded_cloth)
    long=c["outer short overlapping strip"]
    long["name"]="outer long folded cloth end"
    change(long,((-2.89,8.80,-2.98),(-2.16,19.53,-2.72)),(-2.525,18.79,-2.81),(3.45,0,-2.0))
    for field in ("from","to","origin"):
        long[field][2]=round(long[field][2]+.17,6)
    paint(work,long,"v28 outer cloth",folded_cloth)


def build(args):
    raw=args.source.read_bytes()
    data=json.loads(raw)
    source=json.loads(raw)
    work=runpy.run_path(str(args.tool))["LowerLeg"](data)
    work.paint.__globals__["BASE"].update(PALETTE)
    place(work)
    assert source["groups"]==data["groups"] and source["animations"]==data["animations"]
    result=work.finish()
    with args.target.open("xb") as f:
        f.write(result)
    audit={
        "input_sha256":sha256(raw).hexdigest(),"candidate_source_sha256":sha256(result).hexdigest(),
        "sash_rotation_z_deg":-14.5,"sash_local_height_bb":1.25,
        "cloth_short_long_bb":[8.61,10.73],"cloth_short_long_raw_width_bb":[.83,.73],
        "ends_on_skirt_left":True,"root_fold_on_hips":True,
        "cloth_ends_seated_toward_panel_bb":[.14,.17],
        "replaced_raised_overlap_edges_with_texture":2,
        "animation_and_bone_groups_unchanged":True,
    }
    args.audit.write_text(json.dumps(audit,indent=2)+"\n",encoding="utf-8")
    print(audit)


if __name__=="__main__":
    cli=argparse.ArgumentParser()
    for name in ("source","tool","target","audit"):
        cli.add_argument(name,type=Path)
    build(cli.parse_args())
