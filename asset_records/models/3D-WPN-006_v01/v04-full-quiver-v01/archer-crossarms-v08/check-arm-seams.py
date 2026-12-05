"""Quantify retained sleeve-to-arm seam contacts separately from external clearance."""
from collections import Counter
import json
from pathlib import Path
import runpy
import sys
import numpy as np

repo, before, after, result=map(Path,sys.argv[1:])
engine=runpy.run_path(str(Path(__file__).with_name("pose-clearance.py")))

def measure(glb):
    scene=engine["Scene"](repo,glb)
    pairs=[(f"folded linen hem {s}",f"{part} {s}")
           for s in "LR" for part in ("bare forearm","olive sleeve")]
    counts=Counter()
    at_half={}
    phase_count=961
    for phase,t in enumerate(np.linspace(0,1,phase_count)):
        triangles,_,_=scene.placed(scene.original,t)
        for a,b in pairs:
            proper,_=scene.hit(triangles[a],triangles[b])
            k=a+"|"+b
            counts[k]+=bool(len(proper))
            if phase==480:
                at_half[k]=int(len(proper))
    return {"samples":phase_count,"phase_counts":dict(counts),"half_pose_triangle_pairs":at_half}

computed={"v07":measure(before),"v08":measure(after)}
result.write_text(json.dumps(computed,indent=2)+"\n",encoding="utf-8")
print(computed)
