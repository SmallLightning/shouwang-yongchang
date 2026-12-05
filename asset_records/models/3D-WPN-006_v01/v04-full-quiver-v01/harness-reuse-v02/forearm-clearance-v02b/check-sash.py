"""Recheck the exact staged GLBs, sash proximity, and native capture poses."""
from collections import Counter
from itertools import combinations
import json
from pathlib import Path
import runpy
import sys

import numpy as np
from PIL import Image

PARENT=Path("asset_records/models/3D-WPN-006_v01/v04-full-quiver-v01")
WALK=Path("tasks/TEAM-ASSET-001/B/dora-preview-v01/walk-contact-v01/forward-travel-v04/candidates/3D-SOL-001")

def main(repo,fixture,out):
    h=runpy.run_path(str(repo/PARENT/"check-full-quiver.py"))
    trial=h["Trial"](repo,fixture)
    info=json.loads((out/"INPUTS.json").read_bytes())
    assembly=json.loads((out/"REFINED_FIT.json").read_bytes())
    for path,digest in info["input_sha256"].items():
        assert h["sha"](fixture/path)==digest,path
    assert h["sha"](fixture/"actor.glb")==h["sha"](repo/WALK/"moving-contact.glb")
    chest=trial.actor.world({},0)[trial.qslot]
    inverse=np.linalg.inv(chest)
    setup={v:trial.quiver_setup(info[key]) for v,key in (("baseline","old_offset"),("refined","updated_offset"))}
    meshes={}
    for version in setup:
        geom,parts=trial.c["prop_geometry"](trial.rig["fixture"],trial.fit["accessor"],fixture/(version+"-harness.glb"))
        meshes[version]=(geom@inverse[:3,:3].T+inverse[:3,3],parts)
    assert set(np.unique(meshes["refined"][1]))=={"front diagonal hemp strap 0-1",
        "back diagonal hemp strap 4-5","hemp shoulder bridge 5-6","hemp shoulder bridge 6-0"}
    assert set(map(str,trial.groups))=={"quiver_body","linen_harness",*(f"arrow_slot_{n}" for n in range(1,6))}

    def pose(act,phase,v):
        body,bone,bow=trial.get(act,phase)
        t=bone[:3,3]
        r=bone[:3,:3].T
        strap=meshes[v][0]@r+t
        return {"body":body,"quiver":setup[v]@r+t,"bow":bow,"strap":strap}

    def evaluate(act,t,v,carry):
        parts=pose(act,t,v)
        hits=trial.solo(act,t,setup[v],carry)
        for target,labels in (("body",trial.skin[-1]),("quiver",trial.groups),("bow",trial.bow_groups)):
            if target=="bow" and not carry:
                continue
            for i,j in trial.cross(parts["strap"],parts[target]):
                hits[f"strap/{meshes[v][1][i]}/{target}/{labels[j]}"]+=1
        return hits

    def squad(phase,offsets):
        s=[{name:(g*trial.axes+anchor) for name,g in pose("Walk",(phase+dt)%1,"refined").items()}
           for anchor,dt in zip(trial.formation,offsets)]
        counts=Counter()
        for a,b in combinations(range(len(s)),2):
            for p,g in s[a].items():
                for q,h in s[b].items():
                    count=len(trial.cross(g,h))
                    if count:
                        counts[f"{a+1}:{p}/{b+1}:{q}"]+=count
        return counts

    poses={}
    frames={}
    errors={}
    version=None
    for line in (out/"DORA_SASH.txt").read_text(encoding="utf-8-sig").splitlines():
        if "[QHARNESS] " not in line:
            continue
        event,*row=line.split("[QHARNESS] ",1)[1].split()
        if event=="VERSION":
            version=row[0]
        elif event=="POSE":
            shot,act,elapsed,yaw=row
            poses[shot]=(act,float(elapsed),int(yaw))
        elif event=="POINT":
            shot,item,i,error=row
            errors.setdefault(shot,{})[f"{item}.{i}"]=float(error)
        elif event=="FRAME":
            shot,clock,size=row
            path=out/"frames"/(shot+".png")
            with Image.open(path) as image:
                assert image.size==(1280,720) and size=="1280x720"
            frames[shot]={"sha256":h["sha"](path),"capture_time":float(clock)}
    assert version and len(poses)==14 and tuple(poses)==tuple(frames)==tuple(errors)
    assert all(len(t)==(6 if poses[key][0] in ("CrossArms","TurnHead","RaiseHand") else 9) for key,t in errors.items())
    peak=max(e for row in errors.values() for e in row.values())
    assert peak<.0004
    paired=("FRONT","SIDE","REAR","CROSS_A","CROSS_B")
    differences={}
    for key in paired:
        a,b=key+"_OLD",key+"_NEW"
        assert poses[a]==poses[b]
        with Image.open(out/"frames"/(a+".png")) as x,Image.open(out/"frames"/(b+".png")) as y:
            pix=np.any(np.asarray(x.convert("RGB"))!=np.asarray(y.convert("RGB")),axis=2)
        assert np.count_nonzero(pix)>0
        differences[key]=int(np.count_nonzero(pix))
    observed={}
    for shot,(act,t,yaw) in poses.items():
        selected="baseline" if shot.endswith("_OLD") else "refined"
        observed[shot]=evaluate(act,t,selected,"bow.1" in errors[shot])
    assert all(observed[s] for s in ("CROSS_A_OLD","CROSS_B_OLD")) and all(
        not observed[s] for s in observed if not s.endswith("_OLD"))
    picture={"engine":version,"shots":poses,"frames":frames,"points":sum(map(len,errors.values())),
             "peak_point_error":peak,"same_pose_changed_pixels":differences,"strict_crossings_at_native_phases":observed}
    (out/"DORA_RESULTS.json").write_text(json.dumps(picture,indent=2)+"\n",encoding="UTF-8")
    print("Native",picture["points"],peak,"old vs new",observed["CROSS_A_OLD"],observed["CROSS_B_OLD"],flush=True)

    # Work against the source waist cubes only after matching all original coordinates.
    bb=json.loads((repo/WALK/"model.bbmodel").read_bytes())
    belt=[e for e in bb["elements"] if e["name"] in ("linen waist wrap","waist wrap upper edge")]
    assert len(belt)==2 and all(not any(e.get("rotation",[0,0,0])) for e in belt)
    accessor=trial.actor.doc["meshes"][0]["primitives"][0]["attributes"]["POSITION"]
    positions=trial.actor.acc(accessor)
    ranges=[]
    for e in belt:
        a,b=np.asarray(e["from"])/16,np.asarray(e["to"])/16
        q=np.array(np.meshgrid(*zip(a,b))).T.reshape(-1,3)
        assert np.max(np.min(np.linalg.norm(q[:,None]-positions[None,:],axis=-1),axis=1))<1e-5
        ranges.append((a,b))
    world=trial.actor.world({},0)
    hip=trial.actor.ids["Hips"]
    neutral_hip=world[hip]
    vertices={}
    new_geom,names=meshes["refined"]
    for direction,name,pair in (("front","front diagonal hemp strap 0-1",assembly["front"]),
                                ("rear","back diagonal hemp strap 4-5",assembly["rear"][::-1])):
        start,stop=map(np.asarray,pair)
        unique=np.unique(new_geom[names==name].reshape(-1,3),axis=0)
        assert len(unique)==8
        closest=np.argsort(np.linalg.norm((unique+chest[:3,3])-stop,axis=1))[:4]
        vertices[direction]=unique[closest]

    def endpoint_gap(act,t):
        w=trial.actor.world(trial.clip[act],t)
        belt_space=neutral_hip@np.linalg.inv(w[hip])@w[trial.qslot]
        gaps={}
        for role,points in vertices.items():
            actual=points@belt_space[:3,:3].T+belt_space[:3,3]
            alternatives=[]
            for lo,hi in ranges:
                delta=np.maximum(0,np.maximum(lo-actual,actual-hi))
                alternatives.extend(np.linalg.norm(delta,axis=1))
            gaps[role]=float(min(alternatives))
        return gaps

    phases=np.arange(481)/481
    solo={}
    for act in h["CLIPS"]:
        solo[act]=h["summarize"](phases,lambda t:evaluate(act,t,"refined",act in ("Idle","Walk")))
        gaps=[endpoint_gap(act,float(t)) for t in phases]
        solo[act]["sash_corner_clearance"]={r:{"min":min(x[r] for x in gaps),"max":max(x[r] for x in gaps)}
                                            for r in ("front","rear")}
        print("Solo",act,solo[act]["problem_samples"],solo[act]["sash_corner_clearance"],flush=True)
    extra_phases=np.concatenate((np.linspace(.182,.210,81),np.linspace(.790,.818,81)))
    concentrated=h["summarize"](extra_phases,lambda t:evaluate("CrossArms",t,"refined",False))
    print("CrossArms extra failure-window samples",len(extra_phases),concentrated["problem_samples"],flush=True)
    formations={style:h["summarize"](phases,lambda t:squad(t,offsets)) for style,offsets in
                (("same",(0,0,0)),("staggered",(0,1/3,2/3)))}
    print("Squad",[(k,v["problem_samples"]) for k,v in formations.items()],flush=True)
    scan={"samples_per_clip_or_spacing":len(phases),"solo":solo,"formation":formations,
          "extra_crossarms_sampling":{"ranges":[[.182,.210],[.790,.818]],"per_range":81,"result":concentrated},
          "pose_hashes":info["input_sha256"],"groups":sorted(set(map(str,trial.groups))),
          "sash_corner_clearance":"Minimum of distances from four end corners to two exact transformed sash boxes. This is geometric proximity, not attachment proof."}
    (out/"MOTION_SCAN.json").write_text(json.dumps(scan,indent=2)+"\n",encoding="UTF-8")

if __name__=="__main__":
    main(*map(Path,sys.argv[1:]))
