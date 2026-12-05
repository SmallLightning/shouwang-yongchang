"""Clear the sash against the inner cuff and right-hand cue approach."""

import argparse
from pathlib import Path
import json


CUT=3.50
THRESHOLDS={"wide folded front":3.62,"outer cuff cloth return":3.70}
CUE_DELTAS={"UpperArmR":10,"UpperArmL":-6}


def cuff_clearance(model):
    elements={e["uuid"]:e for e in model["elements"]}
    groups={g["uuid"]:g for g in model["groups"]}
    changes=[]
    removed=set()

    def fit(nodes):
        for node in nodes:
            if isinstance(node,str):
                continue
            name=groups[node["uuid"]]["name"]
            joint=name.rsplit("~",1)[-1]
            if joint in ("ForearmL","ForearmR"):
                sign=1 if joint.endswith("R") else -1
                for child in tuple(node["children"]):
                    if not isinstance(child,str):
                        continue
                    part=elements[child]
                    inner,outer=("from","to") if sign>0 else ("to","from")
                    role=part["name"].rsplit(" ",1)[0]
                    cut=THRESHOLDS.get(role,CUT)
                    if sign*part[outer][0]<=cut+.08:
                        node["children"].remove(child)
                        removed.add(child)
                    elif sign*part[inner][0]<cut:
                        part[inner][0]=sign*cut
                        changes.append(part["name"])
            fit(node["children"])
    fit(model["outliner"])
    model["elements"]=[e for e in model["elements"] if e["uuid"] not in removed]
    return changes,[elements[i]["name"] for i in sorted(removed)]


def correct_cue(model):
    clip,=(a for a in model["animations"] if a["name"]=="Command_Cue_DRAFT")
    for name,delta in CUE_DELTAS.items():
        animator,=(p for p in clip["animators"].values() if p["name"]==name)
        found=[]
        for key in animator["keyframes"]:
            if key["time"] not in (.35,.65) or key["channel"]!="rotation":
                continue
            point,=key["data_points"]
            point["z"]=str(float(point["z"])+delta)
            found.append(key["time"])
        assert found==[.35,.65]


def main():
    cli=argparse.ArgumentParser()
    for name in ("input","output","audit"):
        cli.add_argument(name,type=Path)
    args=cli.parse_args()
    model=json.loads(args.input.read_bytes())
    shaped,removed=cuff_clearance(model)
    correct_cue(model)
    with args.output.open("x",encoding="utf-8") as out:
        json.dump(model,out,ensure_ascii=False,separators=(",",":"))
    report={"cuff_inner_limit_abs_x_bb":CUT,"per_panel_limit_abs_x_bb":THRESHOLDS,"trimmed_cuff_surfaces":shaped,"removed_inner_slivers":removed,
            "cue_local_z_degree_delta":CUE_DELTAS,"cue_modified_times_seconds":[.35,.65]}
    args.audit.write_text(json.dumps(report,indent=2)+"\n",encoding="utf-8")
    print(report)


if __name__=="__main__":
    main()
