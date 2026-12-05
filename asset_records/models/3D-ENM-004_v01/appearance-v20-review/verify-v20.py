from hashlib import sha256
import json
from pathlib import Path
import runpy
import sys

import numpy as np


COLLAR_TARGETS = ("Head","HairRoot","UpperArmL","UpperArmR","ForearmL","ForearmR","HandL","HandR")


def main():
    baseline,source,candidate,helpers = map(Path,sys.argv[1:])
    proof=runpy.run_path(str(baseline/"verify-continuous-clearance.py"))
    rig=runpy.run_path(str(helpers/"fit-coat-motion.py"))
    probe=runpy.run_path(str(helpers/"ground-walk.py"))
    doc0,data0=probe["glb"](baseline/"character.glb")
    doc1,data1=probe["glb"](candidate)
    a,b=(probe["exported_curves"](doc,data) for doc,data in ((doc0,data0),(doc1,data1)))
    assert a.keys()==b.keys()
    assert all(x[0]==b[k][0] and np.array_equal(x[1],b[k][1]) and np.array_equal(x[2],b[k][2]) for k,x in a.items())
    foot_a,foot_b=(probe["sample"](file,479,16/34.65) for file in (baseline/"character.glb",candidate))
    assert foot_a["samples"]==foot_b["samples"]

    orig=json.loads((baseline/"model.bbmodel").read_bytes())
    previous={p["uuid"] for p in orig["elements"]}
    changed=json.loads(source.read_bytes())
    assert orig["animations"]==changed["animations"] and orig["groups"]==changed["groups"]
    collar=[part for part in changed["elements"] if part["uuid"] not in previous]
    assert len(collar)==12
    model=rig["Model"](candidate)
    model.boxes=proof["enclose_exported_cubes"](model)
    chest=model.ids["Chest"]
    rest=model.world({},0.0)[chest]
    centers=rig["transform"](model.boxes[chest],rest)[0]*16
    selected=[]
    for part in collar:
        # Each new strip was authored about its own geometric center.
        point=np.array(part["origin"])
        near=np.linalg.norm(centers-point,axis=1)
        k=int(near.argmin())
        assert near[k]<2e-5 and k not in selected, (part["name"],float(near[k]))
        selected.append(k)
    model.boxes[chest]=tuple(field[selected] for field in model.boxes[chest])
    rig["SKIRTS"]=("Chest",)
    rig["LEGS"]=COLLAR_TARGETS
    channels=model.curves
    result={}
    for clip in model.doc["animations"]:
        name=clip["name"]
        track=channels(name)
        duration=max(float(times[-1]) for actions in track.values() for times,_ in actions.values())
        normalized={node:{field:(times/duration,v) for field,(times,v) in actions.items()} for node,actions in track.items()}
        model.curves=lambda _:normalized
        interval=proof["analyze"](model,rig,name,.1/16)
        assert not (interval["target_gap_unproven_intervals"] or interval["unresolved_intervals"]
                    or interval["intersecting_midpoint_intervals"]), name
        result[name]={"duration_seconds":duration,**interval}
    print(json.dumps({
        "glb_sha256":sha256(candidate.read_bytes()).hexdigest(),
        "identical_animation_channels":len(a),
        "identical_walk_sole_samples":len(foot_a["samples"]),
        "collar_parts":[p["name"] for p in collar],
        "compared_against_bones":COLLAR_TARGETS,
        "time_unit_in_certificates":"normalized clip fraction",
        "minimum_requested_gap_bb":.10,
        "clips":result,
    },indent=2))


if __name__=="__main__":
    main()
