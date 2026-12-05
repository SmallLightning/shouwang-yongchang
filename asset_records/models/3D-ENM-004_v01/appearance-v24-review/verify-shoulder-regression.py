from hashlib import sha256
import json
from pathlib import Path
import runpy,sys

import numpy as np


def analyze(model,p,h,clip,left,right):
    h["SKIRTS"],h["LEGS"]=left,right
    got=p["analyze"](model,h,clip,.1/16)
    passed=not any(got[k] for k in ("target_gap_unproven_intervals","unresolved_intervals","intersecting_midpoint_intervals"))
    return {"passed":passed,**got}


def main():
    base,candidate,source,helper,certificate=map(Path,sys.argv[1:])
    z=runpy.run_path(str(helper/"ground-walk.py"))
    h=runpy.run_path(str(helper/"fit-coat-motion.py"))
    p=runpy.run_path(str(certificate))
    docs=[z['glb'](f) for f in (base,candidate)]
    a,b=[z["exported_curves"](*doc) for doc in docs]
    assert a.keys()==b.keys()
    assert all(v[0]==b[k][0] and np.array_equal(v[1],b[k][1]) and np.array_equal(v[2],b[k][2]) for k,v in a.items())
    walk=[z["sample"](f,479,16/34.65) for f in (base,candidate)]
    assert walk[0]["samples"]==walk[1]["samples"]

    m=h["Model"](candidate);m.boxes=p["enclose_exported_cubes"](m)
    raw=m.curves
    core={}
    for key,l,r in (
        ("forearms_and_hands_vs_body",("ForearmL","HandL","ForearmR","HandR"),("Chest","Spine","Hips","Neck","Head","HairRoot")),
        ("left_vs_right_forearm_hand",("ForearmL","HandL"),("ForearmR","HandR")),
        ("left_forward_vs_right_upper",("ForearmL","HandL"),("UpperArmR",)),
        ("right_forward_vs_left_upper",("ForearmR","HandR"),("UpperArmL",)),
    ):
        core[key]=analyze(m,p,h,"CrossArms",l,r)

    # Check the rest of the actual exported rotations for sleeve/face clearance.
    shoulder={}
    for clip in m.doc['animations']:
        name=clip['name']; trail=raw(name)
        duration=max(float(t[-1]) for group in trail.values() for t,_ in group.values())
        normalized={i:{f:(t/duration,x) for f,(t,x) in group.items()} for i,group in trail.items()}
        m.curves=lambda _:normalized
        shoulder[name]=analyze(m,p,h,name,("UpperArmL","UpperArmR"),("Head","HairRoot"))
    print(json.dumps({"hash":sha256(candidate.read_bytes()).hexdigest(),"source_hash":sha256(source.read_bytes()).hexdigest(),
        "identical_animation_channels":len(a),"identical_walk_samples":len(walk[0]["samples"]),
        "crossarms":core,"upper_sleeves_vs_head":shoulder},indent=2))


if __name__=="__main__":
    main()
