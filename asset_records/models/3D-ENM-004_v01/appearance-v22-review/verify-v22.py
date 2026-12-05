import json,runpy,sys
from hashlib import sha256
from pathlib import Path
import numpy as np


def main():
    before,after,helper,cert=map(Path,sys.argv[1:])
    n=runpy.run_path(str(helper/"ground-walk.py"))
    h=runpy.run_path(str(helper/"fit-coat-motion.py"))
    p=runpy.run_path(str(cert))
    a,ra=n["glb"](before); b,rb=n["glb"](after)
    curves0,curves1=n["exported_curves"](a,ra),n["exported_curves"](b,rb)
    assert curves0.keys()==curves1.keys()
    changed=set()
    for k,(mode,t,values) in curves0.items():
        other,newtime,new=curves1[k]
        assert mode==other
        if not(np.array_equal(t,newtime) and np.array_equal(values,new)):
            clip,node,path=k
            changed.add((clip,b["nodes"][node]["name"],path))
    expected={("CrossArms",name,"rotation") for name in ("UpperArmL","UpperArmR","ForearmL","ForearmR")}
    assert changed==expected,changed
    keys_a,keys_b=(n["mesh_channels"](v) for v in (a,b))
    assert keys_a.keys()==keys_b.keys()
    for k in keys_a:
        assert np.array_equal(n["accessor"](a,ra,keys_a[k]),n["accessor"](b,rb,keys_b[k])),k
    assert a["materials"]==b["materials"] and a["textures"]==b["textures"]
    assert list(n["image_blobs"](a,ra))==list(n["image_blobs"](b,rb))
    afoot,bfoot=(n["sample"](file,479,16/34.65) for file in (before,after))
    assert afoot["samples"]==bfoot["samples"]

    clips={
        "forearms_hands_vs_torso_neck_head":(
            ("ForearmL","HandL","ForearmR","HandR"),
            ("Chest","Spine","Hips","Neck","Head","HairRoot")),
        "forearms_hands_interarm":(("ForearmL","HandL"),("ForearmR","HandR")),
        "left_forearm_hand_vs_right_upperarm":(("ForearmL","HandL"),("UpperArmR",)),
        "right_forearm_hand_vs_left_upperarm":(("ForearmR","HandR"),("UpperArmL",)),
    }
    model=h["Model"](after)
    model.boxes=p["enclose_exported_cubes"](model)
    results={}
    for name,(first,second) in clips.items():
        h["SKIRTS"],h["LEGS"]=first,second
        result=p["analyze"](model,h,"CrossArms",.1/16)
        assert not (result["target_gap_unproven_intervals"] or result["unresolved_intervals"]
                    or result["intersecting_midpoint_intervals"]), (name,result["smallest_evaluated_gap_pair"])
        results[name]={"first":first,"second":second,**result}
    print(json.dumps({"input_sha256":sha256(after.read_bytes()).hexdigest(),
        "identical_mesh_atlas_skin":True,"changed_tracks":sorted(changed),
        "unchanged_channels":len(curves0)-len(changed),"identical_walk_samples":len(afoot["samples"]),
        "units":"Blockbench","margin":.1,"CrossArms":results},indent=2))


if __name__=="__main__":
    main()
