"""Capture a denser set of all pair phase combinations for the near-camera mount."""
from itertools import combinations
import json
from pathlib import Path
import runpy
import sys

import numpy as np


def overlap(trial,first,second):
    a,b=first.reshape(-1,3),second.reshape(-1,3)
    if np.any(a.max(axis=0)<b.min(axis=0)-1e-7) or np.any(b.max(axis=0)<a.min(axis=0)-1e-7):
        return 0
    return len(trial.check["overlaps"](first,second)[0])


def main(repo,fixture,work,out):
    methods=runpy.run_path(str(work/"check-bow-walk.py"))
    t=methods["Trial"](repo,fixture)
    poses_path=repo/methods["GEAR"]/"bow-readability-v01/SWEEP.json"
    candidates=json.loads(poses_path.read_bytes())["candidates"]
    phases=np.arange(31)/31
    rows={}
    for name in ("C0","C4"):
        makes=[t.placement(p,t.angle(candidates[name]["angle_yxz"])) for p in phases]
        data=[[(body*t.in_game_axes+o,bow*t.in_game_axes+o) for body,bow in makes] for o in t.offsets]
        summary={}
        for i,j in combinations(range(3),2):
            counts={x:0 for x in ("body/body","bow/body","body/bow","bow/bow")}
            peak=dict(counts)
            for a,x in enumerate(data[i]):
                for b,y in enumerate(data[j]):
                    for key,first,second in (("body/body",x[0],y[0]),("bow/body",x[1],y[0]),
                                             ("body/bow",x[0],y[1]),("bow/bow",x[1],y[1])):
                        n=overlap(t,first,second)
                        if n:
                            counts[key]+=1
                            peak[key]=max(peak[key],n)
            summary[f"{i+1}-{j+1}"]={"phase_pairs_with_crossings":counts,"max_triangle_pairs":peak}
        rows[name]=summary
        print(name,summary,flush=True)
    out.write_text(json.dumps({"phase_count_each_archer":len(phases),"pair_cases":len(phases)**2,"pairs":rows},indent=2)+"\n",
                   encoding="utf-8")


if __name__=="__main__":
    main(*map(Path,sys.argv[1:]))
