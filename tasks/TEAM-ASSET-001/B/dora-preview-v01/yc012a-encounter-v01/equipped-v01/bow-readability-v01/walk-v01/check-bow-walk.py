"""Replay the exact v04 walking meshes against the existing three archer places."""
import argparse
from collections import Counter
import hashlib
from itertools import combinations, product
import json
from pathlib import Path
import runpy

import numpy as np

ROOT=Path("asset_records/models/3D-VMD-008_v01/runtime-attachment-v01")
TASK=Path("tasks/TEAM-ASSET-001/B/dora-preview-v01")
GEAR=TASK/"yc012a-encounter-v01/equipped-v01"
WALK=TASK/"walk-contact-v01/forward-travel-v04/candidates/3D-SOL-001/moving-contact.glb"
POSES={"in_step": (0,0,0), "staggered": (0,1/3,2/3)}


class Trial:
    def __init__(self,repo,fixture):
        fit=runpy.run_path(str(repo/"asset_records/models/3D-ENM-004_v01/appearance-v14-review/fit-coat-motion.py"))
        check=runpy.run_path(str(repo/ROOT/"equipped-walk-v04/check-equipped-crossings.py"))
        check["positive_control"]()
        gear=runpy.run_path(str(repo/ROOT/"equipment-follow/build-equipment-follow.py"))
        model=fit["Model"](repo/WALK)
        walk=model.curves("Walk")
        skin=check["skinned_triangles"](model)
        prop, groups=check["prop_geometry"](gear["fixture"],fit["accessor"],fixture/"models/bow.glb")
        current=json.loads((repo/GEAR/"GEAR.json").read_bytes())["bow"]
        assert hashlib.sha256((fixture/"models/bow.glb").read_bytes()).hexdigest()==current["isolated_sha256"]
        default=check["pose_triangles"](skin,model.world({},0))
        flat=default.reshape(-1,3)
        self.scale=.7/np.ptp(flat[:,1])
        assert abs(self.scale-current["scale_07H"])<1e-6
        self.offsets=np.asarray([[(i-2)*.33,-flat[:,1].min()*self.scale,(i%2)*.18] for i in range(1,4)])
        self.in_game_axes=np.array([-1,1,-1])*self.scale
        self.check=check
        self.model=model
        self.walk=walk
        self.skin=skin
        self.prop=prop
        self.groups=groups
        self.offset=np.asarray(current["offset"])
        self.prop_size=current["scale"]
        self.rotation_yxz=gear["rotation_yxz"]
        self.quaternion_matrix=fit["quaternion_matrix"]
        self.wrist=model.ids["HandL"]
        self.prop_points=current["check_points"]
        self.cached={}

    def pose(self,phase):
        k=round(phase%1,12)
        if k not in self.cached:
            world=self.model.world(self.walk,k)
            body=self.check["pose_triangles"](self.skin,world)
            self.cached[k]=(world[self.wrist],body)
        return self.cached[k]

    def placement(self,phase,rotation,offset=None):
        hand,body=self.pose(phase)
        origin=hand[:3,3]+hand[:3,:3]@(self.offset if offset is None else offset)
        prop=rotation@self.prop.transpose(0,2,1)
        placed=np.swapaxes(hand[:3,:3]@prop,1,2)+origin
        return body,placed

    def status(self,phases,rotation,offset=None,include_body=False):
        bodies,parts=zip(*(self.placement(t,rotation,offset) for t in phases))
        return self.status_counts(bodies,parts,include_body)

    def status_counts(self,bodies,parts,include_body=False):
        counts=Counter()
        details=Counter()
        def crossings(a,b):
            return self.check["overlaps"](a,b)[0]
        for i,(body,prop) in enumerate(zip(bodies,parts),1):
            pairs=crossings(body,prop)
            named=[(str(self.skin[-1][a]),str(self.groups[b])) for a,b in pairs]
            good=named.count(("HandL","bow_grip"))
            if not good:
                counts["lost_grip"]+=1
            for a,b in named:
                if (a,b)!=("HandL","bow_grip"):
                    counts["self_other"]+=1
                    details[f"{i}:{a}/{b}"]+=1
        b=[data*self.in_game_axes+o for data,o in zip(bodies,self.offsets)]
        p=[data*self.in_game_axes+o for data,o in zip(parts,self.offsets)]
        for i,j in product(range(3),repeat=2):
            if i==j: continue
            n=len(crossings(p[i],b[j]))
            if n:
                counts["neighbor"]+=n
                details[f"bow{i+1}->body{j+1}"]+=n
        for i,j in combinations(range(3),2):
            n=len(crossings(p[i],p[j]))
            if n:
                counts["bow_bow"]+=n
                details[f"bow{i+1}->bow{j+1}"]+=n
            if include_body:
                n=len(crossings(b[i],b[j]))
                if n:
                    counts["body_body"]+=n
                    details[f"body{i+1}->body{j+1}"]+=n
        return dict(counts),dict(details)

    def angle(self,yxz):
        return self.quaternion_matrix(self.rotation_yxz(*yxz))*self.prop_size

    def sweep(self,yxz,samples,modes,quick=False,offset=None):
        rot=self.angle(yxz)
        stats={}
        for mode in modes:
            frames=Counter()
            total=Counter()
            detail=Counter()
            first={}
            worst={}
            for t in np.linspace(0,1,samples,endpoint=False):
                phased=[(t+lag)%1 for lag in POSES[mode]]
                fail,touches=self.status(phased,rot,offset,include_body=not quick)
                if quick and fail:
                    return {"failed":True,"mode":mode,"phase":float(t),"why":fail}
                for k,v in fail.items():
                    frames[k]+=1
                    total[k]+=v
                    first.setdefault(k,float(t))
                    if k not in worst or v>worst[k]["pairs"]:
                        worst[k]={"phase":float(t),"pairs":v}
                detail.update(touches)
            stats[mode]={"frames":dict(frames),"totals":dict(total),"first":first,"worst":worst,"details":dict(detail)}
        return stats


def main(args):
    t=Trial(args.repo,args.fixture)
    before=json.loads((args.repo/GEAR/"bow-readability-v01/SWEEP.json").read_bytes())
    stages={}
    for name,c in before["candidates"].items():
        angle=c["angle_yxz"]
        summary=t.sweep(angle,args.samples,POSES)
        stages[name]={"angle":angle,"summary":summary}
        print(name,[(mode,data["frames"],data["worst"]) for mode,data in summary.items()],flush=True)
    quick={}
    if args.scan:
        rows=sorted((r for r in before["rows"] if r["passing"]),
                    key=lambda r:-r["min_projected_chord_opening_px"])
        for r in rows:
            key=",".join(map(str,r["angle_yxz"]))
            quick[key]=t.sweep(r["angle_yxz"],24,POSES,quick=True)
        print("Screened",len(quick),"passing",sum(not q.get("failed") for q in quick.values()),flush=True)
    result={"samples_per_mode":args.samples,"role_source":WALK.as_posix(),
            "role_sha256":hashlib.sha256((args.repo/WALK).read_bytes()).hexdigest(),
            "formation_scale":t.scale,"phase_offsets":POSES,"candidates":stages,"short_screen":quick}
    args.output.write_text(json.dumps(result,ensure_ascii=False,indent=2)+"\n",encoding="UTF-8")


if __name__=="__main__":
    p=argparse.ArgumentParser()
    p.add_argument("repo",type=Path)
    p.add_argument("fixture",type=Path)
    p.add_argument("output",type=Path)
    p.add_argument("--samples",type=int,default=121)
    p.add_argument("--scan",action="store_true")
    main(p.parse_args())
