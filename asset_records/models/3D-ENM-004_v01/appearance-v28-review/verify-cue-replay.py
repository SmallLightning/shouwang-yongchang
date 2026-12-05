"""Check touched sleeve clearances on the actual final GLB."""

import argparse
from hashlib import sha256
import json
from pathlib import Path
import runpy


def inspect(args):
    h=runpy.run_path(str(args.asset/"appearance-v14-review/fit-coat-motion.py"))
    c=runpy.run_path(str(args.asset/"appearance-v18-review/verify-continuous-clearance.py"))
    m=h["Model"](args.candidate)
    m.boxes=c["enclose_exported_cubes"](m)
    base=m.curves
    output={}
    for name,scopes in {
        "Command_Cue_DRAFT":{
            "upper_sleeves_head":(("UpperArmL","UpperArmR"),("Head","HairRoot")),
            "hand_forearm_upper_body":(("ForearmL","ForearmR","HandL","HandR"),("Chest","Spine","Neck","Head","HairRoot")),
        },
        "DeepBend":{
            "hands_forearms_legs":(("ForearmL","ForearmR","HandL","HandR"),("ThighL","ThighR","ShinL","ShinR","FootL","FootR")),
        },
    }.items():
        track=base(name)
        duration=max(float(t[-1]) for branches in track.values() for t,_ in branches.values())
        normalized={i:{f:(t/duration,v) for f,(t,v) in branches.items()} for i,branches in track.items()}
        m.curves=lambda _:normalized
        output[name]={}
        for scope,(left,right) in scopes.items():
            h["SKIRTS"],h["LEGS"]=left,right
            result=c["analyze"](m,h,name,.10/16)
            output[name][scope]={
                "min_certified_gap_bound_bb":result["certified_projection_gap_lower_bound_blockbench_units"],
                "min_evaluated_gap_bb":result["smallest_evaluated_projection_gap_blockbench_units"],
                "unproved":result["target_gap_unproven_intervals"],
                "intersecting":result["intersecting_midpoint_intervals"],
                "unresolved":result["unresolved_intervals"],
            }
    packet={"sha256":sha256(args.candidate.read_bytes()).hexdigest(),"results":output}
    args.output.write_text(json.dumps(packet,indent=2)+"\n",encoding="utf-8")
    print(json.dumps(packet))


if __name__=="__main__":
    parser=argparse.ArgumentParser()
    for argument in ("asset","candidate","output"):
        parser.add_argument(argument,type=Path)
    inspect(parser.parse_args())
