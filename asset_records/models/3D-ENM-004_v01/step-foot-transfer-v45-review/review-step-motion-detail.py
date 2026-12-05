"""Measure support-foot sliding and retained arm clearance in the diagnostic GLB."""
from pathlib import Path
import json
import runpy
import sys

import numpy as np

asset, output=map(Path,sys.argv[1:])
core=runpy.run_path(str(output/"author-step-transfer.py"))
fit=runpy.run_path(str(asset/"appearance-v14-review/fit-coat-motion.py"))
read=runpy.run_path(str(asset/"locomotion-v32-review/build-profile.py"))
model=fit["Model"](output/"character.glb")
spec=json.loads((output/"SUPPORT_PROFILE.json").read_bytes())["cases"]["LOW_STEP"]
shape=json.loads((output/"STEP_TRANSFER_GEOMETRY.json").read_bytes())
orig=np.asarray([r["carrier"] for r in shape])
curves=model.curves(spec["clip"])
vertices={k:np.unique(np.round(v,9),axis=0) for k,v in read["shoe_vertices"](model).items()}
times=curves[model.ids["Hips"]]["translation"][0].astype(float)
support={}
for foot, first, last in (("FootR",67,73),("FootL",78,81)):
    a,b=first-spec["first_frame"],last-spec["first_frame"]
    t=np.r_[np.concatenate([np.linspace(s,u,4,endpoint=False) for s,u in zip(times[a:b],times[a+1:b+1])]),times[b]]
    p=vertices[foot]
    positions=[]
    outsole=np.isclose(p[:,1],p[:,1].min(),atol=1e-8)
    outsole_hits=[]
    for e in t:
        current=model.world(curves,e)[model.ids[foot]]
        root=np.array([np.interp(e,times,xyz) for xyz in orig.T])
        world=core["world_points"](p,current,root)
        sole=world[outsole]
        outsole_hits.append(int(np.count_nonzero(abs(sole[:,1]-core["ground_for"](sole[:,2]))<=.01)))
        positions.append(world[:,[0,2]])
    spread=float(np.max(np.linalg.norm(np.asarray(positions)-positions[0],axis=2)))
    support[foot]={"first_frame":first,"last_frame":last,"samples":len(t),"lowest_local_sole_vertex_count":int(outsole.sum()),
                   "min_sole_vertices_in_distance_band":min(outsole_hits),
                   "largest_horizontal_vertex_shift_dora":spread}
arms={}
for side, rows in spec["arm_tracks"].items():
    arms[side]={"target_deficit_max_bb":max(r["source_narrowest_skirt_gap_threshold_bb"]-r["skirt_gap_bb"] for r in rows),
                "skirt_gap_min_bb":min(r["skirt_gap_bb"] for r in rows),
                "leg_gap_min_bb":min(r["leg_gap_bb"] for r in rows),
                "max_rotation_offset_degrees":max(abs(x) for r in rows for x in r["rotation_offset_degrees"])}
result={"static_terrain_support":support,"sampled_arm_margins":arms}
(output/"STEP_TRANSFER_DETAIL.json").write_text(json.dumps(result,indent=2)+"\n",encoding="utf-8")
print(json.dumps(result,indent=2))


