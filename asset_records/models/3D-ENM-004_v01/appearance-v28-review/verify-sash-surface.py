"""Check the sash topology, cloth stand-off, and exported motion regression."""

import argparse
from hashlib import sha256
import json
from pathlib import Path
import runpy

import numpy as np


TAILS=("inner short folded cloth end","outer long folded cloth end")
COAT=("front L main panel","front L fold 2","front tapered robe side L",
      "front overlap underlayer L","front half continuous side flare L")


def ray_segment(x,y,shape):
    center,orient,half=shape
    anchor=np.array([x,y,0.0])
    origin=(anchor-center)@orient
    axis=orient[2]
    lo,hi=-100.0,100.0
    for value,slope,limit in zip(origin,axis,half):
        if abs(slope)<1e-10:
            if abs(value)>limit:
                return None
            continue
        intervals=sorted(((-limit-value)/slope,(limit-value)/slope))
        lo,hi=max(lo,intervals[0]),min(hi,intervals[1])
    return (lo,hi) if hi-lo>1e-7 else None


def boxes_by_source(model, tools, doc, families):
    pose=model.world({},0)
    nodes={p["uuid"]:p for p in doc["groups"]}
    elements={p["uuid"]:p for p in doc["elements"]}
    requested={n for family in families.values() for n in family}
    audit={}

    def actual(group):
        for node in group:
            if isinstance(node,str):
                continue
            name=nodes[node["uuid"]]["name"].rsplit("~",1)[-1]
            if name in families:
                joint=model.ids[name]
                t=tools["transform"](model.boxes[joint],pose[joint])
                for item in node["children"]:
                    if not isinstance(item,str):
                        continue
                    cube=elements[item]
                    label=cube["name"]
                    if label not in requested:
                        continue
                    lo,hi,pivot=(np.asarray(cube[key]) for key in ("from","to","origin"))
                    angles=np.asarray(cube.get("rotation",(0,0,0)))
                    for order in ("ZYX","XYZ"):
                        center=pivot+tools["rotations"](angles,order,np.ones(3))@((lo+hi)/2-pivot)
                        d=np.linalg.norm(t[0]*16-center,axis=1)
                        nearest=int(d.argmin())
                        if min(d)<2e-5:
                            break
                    assert min(d)<2e-5,(label,float(min(d)))
                    audit[label]=(joint,nearest,tuple(a[nearest] for a in t))
            actual(node["children"])
    actual(doc["outliner"])
    assert set(audit)==requested
    return audit


def inspect_tail(shell, body):
    center,axes,half=shell
    values=[]
    for a in np.linspace(-.76,.76,5):
        for b in np.linspace(-.83,.66,8):
            point=center+axes@([a*half[0],b*half[1],-half[2]])
            tail=ray_segment(*point[:2],shell)
            other=[segment[0] for patch in body if (segment:=ray_segment(*point[:2],patch)) is not None]
            if not other:
                continue
            assert tail is not None
            front=min(other)
            values.append({
                "shell_front_to_coat_front_bb":float(16*(front-tail[0])),
                "shell_rear_to_coat_front_bb":float(16*(front-tail[1])),
            })
    assert len(values)>=35
    return {key:[min(r[key] for r in values),max(r[key] for r in values)] for key in values[0]} | {
        "points_with_coat_underneath":len(values)
    }


def verify(args):
    a=args.asset
    z=runpy.run_path(str(a/"appearance-v14-review/ground-walk.py"))
    h=runpy.run_path(str(a/"appearance-v14-review/fit-coat-motion.py"))
    c=runpy.run_path(str(a/"appearance-v18-review/verify-continuous-clearance.py"))
    old,b0=z["glb"](args.previous)
    new,b1=z["glb"](args.current)
    n0=[node for node in old["nodes"] if "mesh" not in node]
    n1=[node for node in new["nodes"] if "mesh" not in node]
    assert n0==n1 and old["skins"][0]["joints"]==new["skins"][0]["joints"]
    bnds=[z["accessor"](d,raw,d["skins"][0]["inverseBindMatrices"]) for d,raw in ((old,b0),(new,b1))]
    assert np.array_equal(*bnds)
    o,n=[z["exported_curves"](d,raw) for d,raw in ((old,b0),(new,b1))]
    assert o.keys()==n.keys()
    revised=[]
    for key,(mode,times,values) in n.items():
        old_mode,old_times,old_values=o[key]
        assert mode==old_mode and np.array_equal(times,old_times),key
        if not np.array_equal(values,old_values):
            clip,node,field=key
            revised.append((clip,new["nodes"][node]["name"],field))
            assert np.array_equal(values[[0,-1]],old_values[[0,-1]]),key
    required = set() if args.baseline_only else {
        ("Command_Cue_DRAFT","UpperArmL","rotation"),("Command_Cue_DRAFT","UpperArmR","rotation"),
    }
    assert set(revised)==required,revised
    walk=[z["sample"](f,479,16/33.585) for f in (args.previous,args.current)]
    assert walk[0]["samples"]==walk[1]["samples"]
    doc=json.loads(args.source.read_bytes())
    tail_names = (("inner long plain hanging strip","outer short overlapping strip")
                  if args.baseline_only else TAILS)
    m=h["Model"](args.current)
    m.boxes=c["enclose_exported_cubes"](m)
    hip_parts=("slanted front sash","slanted rear sash","sash side return L","sash side return R",
               "flat left front knot","fold tucked under left front sash","liner tucked into sash")
    parts=boxes_by_source(m,h,doc,{"Hips":hip_parts,"SkirtL":(*tail_names,*COAT)})
    surface={name:inspect_tail(parts[name][2],[parts[p][2] for p in COAT]) for name in tail_names}
    m.boxes[m.ids["Hips"]]=tuple(x[[parts[n][1] for n in hip_parts]] for x in m.boxes[m.ids["Hips"]])
    m.boxes[m.ids["SkirtL"]]=tuple(x[[parts[n][1] for n in tail_names]] for x in m.boxes[m.ids["SkirtL"]])
    current=m.curves
    clearance={}
    for clip in new["animations"]:
        name=clip["name"]
        track=current(name)
        duration=max(float(t[-1]) for group in track.values() for t,_ in group.values())
        normalized={node:{field:(ts/duration,v) for field,(ts,v) in fields.items()} for node,fields in track.items()}
        m.curves=lambda _:normalized
        h["SKIRTS"],h["LEGS"]=("Hips","SkirtL"),("ForearmL","ForearmR","HandL","HandR")
        result=c["analyze"](m,h,name,.1/16)
        clearance[name]={
            "minimum_bb":result["certified_projection_gap_lower_bound_blockbench_units"],
            "worst_evaluated_bb":result["smallest_evaluated_projection_gap_blockbench_units"],
            "worst_pair":result["smallest_evaluated_gap_pair"],
            "unproved":result["target_gap_unproven_intervals"],
            "intersecting_midpoints":result["intersecting_midpoint_intervals"],
            "unresolved":result["unresolved_intervals"],
        }
    output={"glb_sha256":sha256(args.current.read_bytes()).hexdigest(),"same_exported_channels":len(n)-len(revised),"updated_exported_channels":revised,
            "same_walk_samples":len(walk[1]["samples"]),"same_joints_and_inverse_bind":True,
            "tail_and_robe_front_depth":surface,"sash_tail_vs_hands_forearms":clearance}
    args.result.write_text(json.dumps(output,indent=2)+"\n",encoding="utf-8")
    print(json.dumps(output,indent=2))


if __name__=="__main__":
    cli=argparse.ArgumentParser()
    for name in ("asset","previous","current","source","result"):
        cli.add_argument(name,type=Path)
    cli.add_argument("--baseline-only",action="store_true")
    verify(cli.parse_args())
