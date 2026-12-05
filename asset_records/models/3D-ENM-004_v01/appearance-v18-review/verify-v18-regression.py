import json
from pathlib import Path
import runpy
import sys

import numpy as np


def main():
    baseline, candidate, helper = map(Path,sys.argv[1:])
    verify = runpy.run_path(str(helper))
    glb, curves, accessor = (verify[k] for k in ("glb","exported_curves","accessor"))
    a, raw_a = glb(baseline)
    b, raw_b = glb(candidate)
    assert [
        {k:v for k,v in node.items() if k != "name" or "mesh" not in node}
        for node in a["nodes"]
    ] == [
        {k:v for k,v in node.items() if k != "name" or "mesh" not in node}
        for node in b["nodes"]
    ]
    left, right = curves(a,raw_a), curves(b,raw_b)
    assert left.keys() == right.keys()
    changes=[]
    for key,(mode,times,coords) in left.items():
        new_mode,new_times,new_coords=right[key]
        assert mode==new_mode and np.array_equal(times,new_times)
        if not np.array_equal(coords,new_coords):
            name,node,channel=key
            name_of_bone=b["nodes"][node]["name"]
            assert name=="DeepBend" and channel=="translation" and name_of_bone in ("SkirtL","SkirtR")
            altered=np.flatnonzero(np.any(coords!=new_coords,axis=1))
            assert altered.tolist()==[1] and times[1,0]==.5
            expected={"SkirtL":(-.32,0,-.11),"SkirtR":(0,0,.045)}[name_of_bone]
            delta=(new_coords[1]-coords[1])*16
            assert np.allclose(delta,expected,rtol=0,atol=5e-7)
            changes.append({"clip":name,"bone":name_of_bone,"time_seconds":.5,"export_delta_bb":delta.tolist()})
    assert len(changes)==2
    keys_a,keys_b=(verify["mesh_channels"](v) for v in (a,b))
    assert keys_a.keys()==keys_b.keys()
    for key in keys_a:
        assert np.array_equal(accessor(a,raw_a,keys_a[key]),accessor(b,raw_b,keys_b[key]))
    assert a["materials"]==b["materials"] and a["textures"]==b["textures"]
    assert list(verify["image_blobs"](a,raw_a))==list(verify["image_blobs"](b,raw_b))
    first, second=(verify["sample"](p,479,16/34.65) for p in (baseline,candidate))
    assert first["samples"]==second["samples"]
    print(json.dumps({
        "candidate_sha256":second["input_sha256"],
        "identical_structure":"geometry, normals, UVs, indices, skins, inverse binds, atlas and materials",
        "identical_animation_channels":len(left)-2,
        "identical_walk_sole_samples":len(second["samples"]),
        "changes":changes,
    },indent=2))


if __name__ == "__main__":
    main()
