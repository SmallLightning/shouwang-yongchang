"""Verify the actual collar and shoulder GLBs against native Dora and the v04 motion data."""
from collections import Counter
from itertools import combinations
import json
from pathlib import Path
import runpy
import sys

import numpy as np
from PIL import Image

PARENT=Path("asset_records/models/3D-WPN-006_v01/v04-full-quiver-v01")

def verify(repo,fixture,out):
    h=runpy.run_path(str(repo/PARENT/"check-full-quiver.py"))
    rig=h["Trial"](repo,fixture)
    pack=rig.rig["fixture"]
    native=json.loads((out/"INPUTS.json").read_bytes())
    for name,expected in native.items():
        assert h["sha"](fixture/name)==expected,name
    first=rig.actor
    tone=rig.fit["Model"](fixture/"actor-tone.glb")
    lapel=rig.fit["Model"](fixture/"actor-lapel.glb")
    variant={"stock":first,"tone":tone,"lapel":lapel}
    data={}
    base_attributes=first.doc["meshes"][0]["primitives"][0]["attributes"]
    for style,model in variant.items():
        attributes=model.doc["meshes"][0]["primitives"][0]["attributes"]
        assert model.doc["animations"]==first.doc["animations"] and model.doc["skins"]==first.doc["skins"]
        for attr in ("NORMAL","JOINTS_0","WEIGHTS_0"):
            assert np.array_equal(first.acc(base_attributes[attr]),model.acc(attributes[attr]))
        d=np.linalg.norm(model.acc(attributes["POSITION"])-first.acc(base_attributes["POSITION"]),axis=1)
        change=int(np.count_nonzero(d>1e-6))
        assert change=={"stock":0,"tone":0,"lapel":12}[style]
        data[style]={"model":model,"skin":rig.c["skinned_triangles"](model),
                     "motion":{a:model.curves(a) for a in h["CLIPS"]}}
    all_shapes={}
    changed={}
    baseline=None
    for tag in ("refined-harness","shoulder-fit"):
        tri,names=rig.c["prop_geometry"](pack,rig.fit["accessor"],fixture/(tag+".glb"))
        if baseline is None:
            baseline=tri
        else:
            for name in np.unique(names):
                delta=np.linalg.norm(tri[names==name]-baseline[names==name],axis=-1)
                changed[str(name)]=float(np.max(delta))
                assert (float(np.max(delta))>1e-6)==name.startswith("hemp shoulder bridge")
        c=first.world({},0)[rig.qslot]
        inv=np.linalg.inv(c)
        all_shapes[tag]=(tri@inv[:3,:3].T+inv[:3,3],names)
    pose_chosen=json.loads((out/"SHOULDER.json").read_bytes())
    q=rig.quiver_setup(pose_chosen["quiver_offset"])
    def parts(a,t,style,strap,carry):
        m=data[style]
        w=m["model"].world(m["motion"][a],float(t))
        c=w[rig.qslot]
        g={"body":rig.c["pose_triangles"](m["skin"],w),
           "quiver":q@c[:3,:3].T+c[:3,3],
           "strap":all_shapes[strap][0]@c[:3,:3].T+c[:3,3]}
        if carry:
            b=w[rig.bslot]
            g["bow"]=rig.local_bow@b[:3,:3].T+b[:3,3]
        return g

    def evaluate(a,t,style,strap,carry):
        posed=parts(a,t,style,strap,carry)
        labels={"body":data[style]["skin"][-1],"quiver":rig.groups,
                "strap":all_shapes[strap][1],"bow":rig.bow_groups}
        hits=Counter()
        held=False
        for x,y in combinations(posed,2):
            for i,j in rig.cross(posed[x],posed[y]):
                if (x,y,labels[x][i],labels[y][j])==("body","bow","HandL","bow_grip"):
                    held=True
                else:
                    hits[f"{x}:{labels[x][i]}/{y}:{labels[y][j]}"]+=1
        if carry and not held:
            hits["bow/grip_lost"]+=1
        return hits

    poses={}
    styles={}
    captures={}
    points={}
    engine=None
    for line in (out/"DORA_LAYERS.txt").read_text(encoding="utf-8-sig").splitlines():
        if "[QHARNESS] " not in line:
            continue
        event,*args=line.split("[QHARNESS] ",1)[1].split()
        if event=="VERSION":
            engine=args[0]
        elif event=="POSE":
            key,act,t,yaw=args
            poses[key]=(act,float(t),int(yaw))
        elif event=="POINT":
            key,item,num,error=args
            points.setdefault(key,{})[f"{item}.{num}"]=float(error)
        elif event=="STYLE":
            key,style=args
            styles[key]=style
        elif event=="FRAME":
            key,clock,size=args
            p=out/"frames"/(key+".png")
            with Image.open(p) as image:
                assert image.size==(1280,720) and size=="1280x720"
            captures[key]={"sha256":h["sha"](p),"capture_time":float(clock)}
    assert engine and len(poses)==14 and tuple(poses)==tuple(styles)==tuple(captures)==tuple(points)
    assert poses["FRONT_STOCK"]==poses["FRONT_TONE"]==poses["FRONT_LAPEL"]==poses["FRONT_FIT"]
    peak=max(e for r in points.values() for e in r.values())
    assert peak<.0004
    visual={}
    for name,a,b in (("color","FRONT_STOCK","FRONT_TONE"),("trim","FRONT_TONE","FRONT_LAPEL"),
                     ("shoulder","FRONT_LAPEL","FRONT_FIT"),("side","SIDE_STOCK","SIDE_FIT"),
                     ("cross","CROSS_STOCK","CROSS_FIT")):
        assert poses[a]==poses[b]
        with Image.open(out/"frames"/(a+".png")) as x, Image.open(out/"frames"/(b+".png")) as y:
            diff=np.any(np.asarray(x.convert("RGB"))!=np.asarray(y.convert("RGB")),axis=-1)
        dy,dx=np.where(diff)
        assert len(dx)>0
        visual[name]={"pixels":len(dx),"bounds_xyxy":[int(dx.min()),int(dy.min()),int(dx.max()),int(dy.max())]}
    observed={}
    for key,(a,t,_) in poses.items():
        strap="shoulder-fit" if "shoulder-fit.1" in points[key] else "refined-harness"
        carry="bow.1" in points[key]
        observed[key]=evaluate(a,t,styles[key],strap,carry)
    print("Dora",engine,"points",sum(map(len,points.values())),"peak",peak,visual,flush=True)
    print("Actual pose crossings",{k:v for k,v in observed.items() if v},flush=True)
    native_results={"engine":engine,"poses":poses,"styles":styles,"captures":captures,
                    "control_points":sum(map(len,points.values())),"peak_error":peak,"pixel_changes":visual,
                    "actual_phase_intersections":observed}
    (out/"DORA_RESULTS.json").write_text(json.dumps(native_results,indent=2)+"\n",encoding="UTF-8")

    phases=np.arange(481)/481
    solo={}
    for a in h["CLIPS"]:
        solo[a]=h["summarize"](phases,lambda t:evaluate(a,t,"lapel","shoulder-fit",a in ("Idle","Walk")))
        print("Solo",a,solo[a]["problem_samples"],flush=True)
    elbow=np.concatenate((np.linspace(.182,.210,81),np.linspace(.790,.818,81)))
    extra=h["summarize"](elbow,lambda t:evaluate("CrossArms",t,"lapel","shoulder-fit",False))
    print("Cross windows",len(elbow),extra["problem_samples"],flush=True)
    def squad(phase,offsets):
        s=[{key:v*rig.axes+b for key,v in parts("Walk",(phase+dt)%1,"lapel","shoulder-fit",True).items()}
           for b,dt in zip(rig.formation,offsets)]
        c=Counter()
        for i,j in combinations(range(len(s)),2):
            for x,v in s[i].items():
                for y,g in s[j].items():
                    n=len(rig.cross(v,g))
                    if n:
                        c[f"{i+1}:{x}/{j+1}:{y}"]+=n
        return c
    formations={name:h["summarize"](phases,lambda t:squad(t,s))
                for name,s in (("same",(0,0,0)),("staggered",(0,1/3,2/3)))}
    print("Squads",[(n,v["problem_samples"]) for n,v in formations.items()],flush=True)
    motion={"phases":len(phases),"solo":solo,"squad":formations,"elbow_window_scan":extra,
            "elbow_window_phases":len(elbow),"strap_vertex_displacement_by_piece":changed}
    (out/"MOTION_SCAN.json").write_text(json.dumps(motion,indent=2)+"\n",encoding="UTF-8")

if __name__=="__main__":
    verify(*map(Path,sys.argv[1:]))
