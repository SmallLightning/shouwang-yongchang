"""Bake two hinge corrections into editable Blockbench ZYX rotation and position keys."""
import json,hashlib,math,runpy,sys
from pathlib import Path
from uuid import UUID,uuid5

import numpy as np

repo,runtime,neutral,peak,out_neutral,out_peak,report,*fit_files=map(Path,sys.argv[1:])
r=repo/"asset_records/models/3D-VMD-008_v01/runtime-attachment-v01"
pack=runpy.run_path(str(r/"equipment-follow/build-equipment-follow.py"))["fixture"]
h=runpy.run_path(str(repo/"asset_records/models/3D-ENM-004_v01/appearance-v14-review/fit-coat-motion.py"))
m=object.__new__(h["Model"])
m.doc,m.data=pack.read_glb(runtime)
m.nodes=m.doc["nodes"]
m.ids={n["name"]:i for i,n in enumerate(m.nodes)}
m.parents={j:i for i,n in enumerate(m.nodes) for j in n.get("children",[])}
name="short sash follow"
i=m.ids[name]
owner=m.parents[i]
rest=np.array(m.nodes[i]["translation"])

def rot(r):
    x,y,z=np.deg2rad(r)
    sx,cx,sy,cy,sz,cz=np.sin(x),np.cos(x),np.sin(y),np.cos(y),np.sin(z),np.cos(z)
    return np.array([[cz*cy,cz*sy*sx-sz*cx,cz*sy*cx+sz*sx],
                     [sz*cy,sz*sy*sx+cz*cx,sz*sy*cx-cz*sx],[-sy,cy*sx,cy*cx]])

def zyx(R):
    y=np.clip(-R[2,0],-1,1)
    assert abs(y)<.9999999
    return np.rad2deg([math.atan2(R[2,1],R[2,2]),math.asin(y),math.atan2(R[1,0],R[0,0])])
source_sha=hashlib.sha256(runtime.read_bytes()).hexdigest()
trajectories={}
settings={}
margin=None
ordered=sorted(fit_files,key=lambda p:"TRANSITION" not in p.name)
for config in ordered:
    fit=json.loads(config.read_bytes())
    if "fore_aft_peak_BB" in fit:
        margin=fit
        continue
    assert fit["baseline_sha256"]==source_sha
    motion=fit["clip"]
    peak_profile=np.asarray(fit["control_peak"])
    pivot=np.array(fit["hinge_local_BB"])
    sampler=m.curves(motion)
    times=sorted(set(np.linspace(0,1,121).tolist()+[1/480,479/480]))
    snapshots=[]
    for t in times:
        pose=m.world(sampler,t)
        local=np.linalg.solve(pose[owner],pose[i])
        weight=(.5+.5*np.cos(t*np.pi*2)) if motion=="Walk" else max(0.,np.sin(t*np.pi))**.46
        delta=rot(peak_profile[:3]*weight)
        new_R=local[:3,:3]@delta
        new_T=local[:3,3]+local[:3,:3]@(pivot-delta@pivot+peak_profile[3:]*weight)/16
        if margin is not None and motion==margin["clip"]:
            phase=min(t,1-t)
            limit=margin["phase_support_seconds"]
            smooth=np.sin(np.pi*phase/limit)**2 if phase<limit else 0.
            new_T=new_T+np.array([0.,0.,margin["fore_aft_peak_BB"]*smooth/16])
        snapshots.append((t,zyx(new_R),(new_T-rest)*16))
    trajectories[motion]=snapshots
    settings[motion]={"keys_per_track":len(snapshots),"peak_angles_and_offset":fit["control_peak"],"hinge_local_BB":pivot.tolist()}

out={}
for start,dst in ((neutral,out_neutral),(peak,out_peak)):
    source=json.loads(start.read_bytes())
    uid=next(g["uuid"] for g in source["groups"] if g["name"]==name)
    for anim in source["animations"]:
        motion=anim["name"]
        if motion not in trajectories: continue
        keys=[]
        for t,r,p in trajectories[motion]:
            for kind,row in (("rotation",r),("position",p)):
                keys.append({"channel":kind,"time":float(t),"interpolation":"linear",
                     "uuid":str(uuid5(UUID(uid),f"v23 {motion} {kind} {t:.12f}")),
                     "data_points":[{k:format(v,".12g") for k,v in zip("xyz",row,strict=True)}]})
        anim["animators"][uid]={"name":name,"type":"bone","keyframes":keys}
    dst.write_text(json.dumps(source,ensure_ascii=False,separators=(",",":"))+"\n",encoding="utf-8")
    out[dst.name]=hashlib.sha256(dst.read_bytes()).hexdigest()
report.write_text(json.dumps({"baseline_runtime_sha256":source_sha,"group":name,"native_euler_order":"ZYX",
    "actions":settings,"transition_margin":margin,"endpoint_source_sha256":out},indent=2)+"\n",encoding="utf-8")

