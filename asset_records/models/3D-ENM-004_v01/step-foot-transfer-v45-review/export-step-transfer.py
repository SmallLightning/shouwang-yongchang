"""Export the verified sampled step motion and prepare paired whole-shoe ray inputs."""
from copy import deepcopy
from hashlib import sha256
import json
from pathlib import Path
import runpy
import sys

import numpy as np

asset,output=map(Path,sys.argv[1:])
core=runpy.run_path(str(output/"author-step-transfer.py"))
drape=runpy.run_path(str(output/"fit-step-drape.py"))
fit, pack, src, kept, times, base, poses, roots, geom, shoes=core["build"](asset,output)
poses,deltas,fit_gaps=drape["drape"](asset,fit,src,base,poses)
arms=runpy.run_path(str(output/"guard-step-arm.py"))["guard"](asset,fit,src,base,poses)
doc,binary=deepcopy(kept.doc),bytearray(kept.data)
name=core["CLIP"]
animation={"name":name,"channels":[],"samplers":[]}
time_code=pack["append_accessor"](doc,binary,times[:,None])
for node in kept.doc["skins"][0]["joints"]:
    parent=kept.parents.get(node)
    local=np.asarray([np.linalg.inv(p[parent])@p[node] if parent is not None else p[node] for p in poses])
    bind=kept.nodes[node]
    for path,values,default in (("translation",local[:,:3,3],[0,0,0]),
                                ("rotation",np.asarray([pack["quaternion"](a) for a in local[:,:3,:3]]),[0,0,0,1])):
        if np.max(abs(values-bind.get(path,default)))<1.e-8:
            continue
        animation["channels"].append({"sampler":len(animation["samplers"]),"target":{"node":node,"path":path}})
        animation["samplers"].append({"input":time_code,"output":pack["append_accessor"](doc,binary,values),"interpolation":"LINEAR"})
doc["animations"].append(animation)
glb=output/"character.glb"
glb.write_bytes(pack["glb_bytes"](doc,binary))
candidate=fit["Model"](glb)
assert candidate.doc["animations"][:-1]==kept.doc["animations"] and candidate.data[:len(kept.data)]==kept.data
tracks=candidate.curves(name)
for t,p in zip(times,poses):
    q=candidate.world(tracks,float(t))
    assert max(abs(q[n]-v).max() for n,v in p.items())<2.e-6
source=src.curves("Walk")
t=times.astype(float)
sub=np.r_[np.concatenate([np.linspace(a,b,4,endpoint=False) for a,b in zip(t,t[1:])]),t[-1]]
positions=np.asarray(roots)
phases=np.asarray([g["source_phase"] for g in geom])
lifts=np.asarray([base[i][kept.ids["Hips"]][1,3]-src.world(source,phase%1.)[src.ids["Hips"]][1,3]
                  for i,phase in enumerate(phases)])
ray_total=0
with (output/"SUPPORT_POINTS.csv").open("w",encoding="ascii",newline="\n") as stream:
    for n,p in enumerate(sub,1):
        phase=float(np.interp(p,t,phases))%1.
        root=np.asarray([np.interp(p,t,values) for values in positions.T])
        old=core["add_external_lift"](src,src.world(source,phase),float(np.interp(p,t,lifts))*core["SCALE"])
        new=candidate.world(tracks,p)
        for f,points in shoes.items():
            for label,pose in (("Old"+f,old),(f,new)):
                xyz=core["world_points"](points,pose[candidate.ids[f]],root)
                for j,(x,y,z) in enumerate(xyz):
                    ray_total+=1
                    stream.write(f"{ray_total},LOW_STEP,{n},{label},{j},{x:.9f},{y:.9f},{z:.9f}\n")
spec={"clip":name,"duration":float(t[-1]),"first_frame":core["START"],"last_frame":core["END"],
      "frame_count":len(t),"substeps":len(sub),"hip_world_y_by_frame":[r["pelvis_height_dora"] for r in geom],
      "drape_offsets_degrees":deltas,"sampled_skirt_clearance_bb":fit_gaps,"arm_tracks":arms}
out={"asset_sha256":sha256(glb.read_bytes()).hexdigest(),"rays":ray_total,"cases":{"LOW_STEP":spec}}
(output/"SUPPORT_PROFILE.json").write_text(json.dumps(out,indent=2)+"\n",encoding="utf-8")
(output/"STEP_TRANSFER_GEOMETRY.json").write_text(json.dumps(geom,indent=2)+"\n",encoding="utf-8")
print("shot",ray_total, "sha",out["asset_sha256"], "margin", {k:min(v) for k,v in fit_gaps.items()})


