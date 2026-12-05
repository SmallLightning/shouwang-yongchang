"""Replay exact cuff/forearm surface tests at a denser cadence after native export."""
from pathlib import Path
from collections import Counter
import json
import runpy
import sys
import numpy as np

repo, before, after, scene_path, output = map(Path,sys.argv[1:])
engine=runpy.run_path(str(scene_path))
samples=961
data={}
for label,path in (("v09",before),("v10",after)):
    fit=engine["Scene"](repo,path)
    m=fit.model
    result={}
    for side in "LR":
        fore,cuff=(m.ids[f"{n} {side}"] for n in ("bare forearm","folded linen hem"))
        def triangles(index):
            node=m.nodes[index]
            tri=[]
            for p in m.doc["meshes"][node["mesh"]]["primitives"]:
                v=m.acc(p["attributes"]["POSITION"])
                x=m.acc(p["indices"]).astype(int).reshape(-1,3)
                tri.append(v[x])
            return np.concatenate(tri)
        skin,cloth=(triangles(index) for index in (fore,cuff))
        memo={}
        for clip in m.doc["animations"]:
            name=clip["name"]
            curves=m.curves(name)
            timeline=Counter()
            lower,upper=1e10,-1e10
            for t in np.linspace(0,1,samples):
                w=m.world(curves,float(t))
                f,c=(w[i] for i in (fore,cuff))
                t1=(f[:3,3]-c[:3,3])@c[:3,:3]
                rot=f[:3,:3].T@c[:3,:3]
                key=(np.round(t1,11).tobytes(),np.round(rot,11).tobytes())
                if key not in memo:
                    local=skin@rot+t1
                    cross,touch=fit.hit(local,cloth)
                    memo[key]=(len(cross),len(touch),float(local[:,:,1].min()),float(cloth[:,:,1].min()))
                crossing,touch,skin_y,cloth_y=memo[key]
                timeline["strict_crossing_samples"]+=crossing>0
                timeline["nontransverse_triangle_candidates_samples"]+=touch>0
                lower=min(lower,skin_y-cloth_y)
                upper=max(upper,skin_y-cloth_y)
            result[f"{name}_{side}"]={"samples":samples,**timeline,"skin_min_y_below_cuff_min_y_BB":[lower*16,upper*16]}
    data[label]=result
output.write_text(json.dumps(data,indent=2)+"\n",encoding="utf-8")
print({v:{k:sum(x[k] for x in b.values()) for k in ("strict_crossing_samples","nontransverse_triangle_candidates_samples")} for v,b in data.items()},flush=True)
