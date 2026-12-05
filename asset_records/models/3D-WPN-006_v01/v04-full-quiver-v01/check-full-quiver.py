"""Check the fully assembled seven-piece quiver with the v04 archer."""
from collections import Counter
from itertools import combinations, product
import argparse
import hashlib
import json
from pathlib import Path
import runpy
import subprocess

import numpy as np

TASK=Path("tasks/TEAM-ASSET-001/B/dora-preview-v01")
WALK=TASK/"walk-contact-v01/forward-travel-v04/candidates/3D-SOL-001/moving-contact.glb"
BOW=TASK/"yc012a-encounter-v01/equipped-v01/bow-readability-v01/SWEEP.json"
WEAR=Path("asset_records/models/3D-WPN-006_v01/quiver-wear-motion-v01")
ATTACH=Path("asset_records/models/3D-VMD-008_v01/runtime-attachment-v01")
ART="5094230a73f653a0e32413176f2a62206837d970"
CLIPS=("Idle","Walk","RaiseHand","CrossArms","TurnHead")


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


class Trial:
    def __init__(self,repo,fixture):
        self.info=json.loads((repo/WEAR/"INPUTS.json").read_bytes())
        self.rig=runpy.run_path(str(repo/ATTACH/"equipment-follow/build-equipment-follow.py"))
        self.fit=runpy.run_path(str(repo/"asset_records/models/3D-ENM-004_v01/appearance-v14-review/fit-coat-motion.py"))
        self.c=runpy.run_path(str(repo/ATTACH/"equipped-walk-v04/check-equipped-crossings.py"))
        self.c["positive_control"]()
        base=(repo/WEAR/"wear-quiver.glb")
        assert sha(base)==self.info["outputs"]["wear-quiver.glb"]
        self.actor=self.fit["Model"](repo/WALK)
        self.skin=self.c["skinned_triangles"](self.actor)
        spec=dict(self.rig["PROPS"]["bow"])
        self.shaft_key=spec
        source=fixture/"bow-source.glb"
        prepared=fixture/"bow.glb"
        if not prepared.exists():
            source.write_bytes(subprocess.check_output(["git","-C",str(repo),"cat-file","blob",
                ART+":asset_records/models/"+spec["source"]]))
            self.rig["isolate_prop"](source,prepared,spec["groups"],spec["asset_pivot"])
        upstream=json.loads((repo/BOW.parent.parent/"GEAR.json").read_bytes())["bow"]
        assert sha(prepared)==upstream["isolated_sha256"]
        self.quiver,self.groups=self.c["prop_geometry"](self.rig["fixture"],self.fit["accessor"],base)
        self.bow,self.bow_groups=self.c["prop_geometry"](self.rig["fixture"],self.fit["accessor"],prepared)
        assert set(map(str,self.groups))==set(self.info["props"])
        c4=json.loads((repo/BOW).read_bytes())["candidates"]["C4"]["angle_yxz"]
        self.prop_angle=c4
        self.bow_rot=self.fit["quaternion_matrix"](self.rig["rotation_yxz"](*c4))
        self.q_rot=self.fit["quaternion_matrix"](self.rig["rotation_yxz"](*self.info["setup"]["angle"]))
        self.local_bow=self.bow@self.bow_rot.T*spec["scale"]+np.array(spec["offset"])
        self.q_fixed=self.quiver@self.q_rot.T*self.info["setup"]["scale"]
        self.clip={clip:self.actor.curves(clip) for clip in CLIPS}
        self.cached={}
        self.qslot=self.actor.ids["Chest"]
        self.bslot=self.actor.ids[spec["bone"]]
        body=self.c["pose_triangles"](self.skin,self.actor.world({},0)).reshape(-1,3)
        self.scale=.7/np.ptp(body[:,1])
        self.formation=np.asarray([[(i-2)*.33,-body[:,1].min()*self.scale,(i%2)*.18] for i in range(1,4)])
        self.axes=np.array([-1,1,-1])*self.scale

    def get(self,act,t):
        key=(act,round(t,12))
        if key not in self.cached:
            world=self.actor.world(self.clip[act],t)
            skeleton=self.c["pose_triangles"](self.skin,world)
            q=world[self.qslot]
            b=world[self.bslot]
            self.cached[key]=skeleton,q,self.local_bow@b[:3,:3].T+b[:3,3]
        return self.cached[key]

    def quiver_setup(self,offset):
        return self.q_fixed+np.asarray(offset)

    def mapped(self,act,phase,local):
        body,q,bow=self.get(act,phase)
        quiver=local@q[:3,:3].T+q[:3,3]
        return body,quiver,bow

    def cross(self,a,b):
        return self.c["overlaps"](a,b)[0]

    def solo(self,act,phase,local,carry):
        body,quiver,bow=self.mapped(act,phase,local)
        hit=Counter()
        for i,j in self.cross(body,quiver):
            hit[f"wear/{self.skin[-1][i]}/{self.groups[j]}"]+=1
        if carry:
            own=self.cross(body,bow)
            pairs=[(self.skin[-1][i],self.bow_groups[j]) for i,j in own]
            if ("HandL","bow_grip") not in pairs:
                hit["bow/lost_grip"]+=1
            for bone,group in pairs:
                if (bone,group)!=("HandL","bow_grip"):
                    hit[f"bow/{bone}/{group}"]+=1
            for i,j in self.cross(bow,quiver):
                hit[f"bow_vs_quiver/{self.bow_groups[i]}/{self.groups[j]}"]+=1
        return hit

    def squad(self,phase,local,offsets):
        relative=[self.mapped("Walk",(phase+p)%1,local) for p in offsets]
        posed=[dict(zip(("body","quiver","bow"),(mesh*self.axes+base for mesh in arr)))
               for arr,base in zip(relative,self.formation)]
        hits=Counter()
        keys=("body","quiver","bow")
        for i,j in combinations(range(3),2):
            for p,q in product(keys,repeat=2):
                pairs=self.cross(posed[i][p],posed[j][q])
                if len(pairs):
                    hits[f"{i+1}:{p}/{j+1}:{q}"]+=len(pairs)
        return hits


def summarize(phases,evaluate):
    failures=[]
    counts=Counter()
    peaks={}
    for phase in phases:
        result=evaluate(float(phase))
        if result:
            failures.append(round(float(phase),9))
        for tag,n in result.items():
            counts[tag]+=1
            current=peaks.get(tag,{"pairs":0})
            if n>current["pairs"]:
                peaks[tag]={"phase":float(phase),"pairs":n}
    return {"problem_samples":len(failures),"phases":failures,"samples_by_pair":dict(counts),"peaks":peaks}


def main(args):
    t=Trial(args.repo,args.fixture)
    phases=np.linspace(0,1,args.samples,endpoint=False)
    tests={}
    for z in args.offsets:
        offset=(.065,-.035,z)
        local=t.quiver_setup(offset)
        one={act:summarize(phases,lambda s:t.solo(act,s,local,act in ("Idle","Walk"))) for act in CLIPS}
        many={name:summarize(phases,lambda s:t.squad(s,local,gaps))
              for name,gaps in (("same",(0,0,0)),("staggered",(0,1/3,2/3)))}
        tests[str(z)]={"offset":offset,"solo":one,"squad":many}
        print("Z",z,[(k,v["problem_samples"],v["samples_by_pair"]) for k,v in {**one,**many}.items()],flush=True)
    payload={"samples_per_clip_or_spacing":args.samples,"full_wear_sha256":sha(args.repo/WEAR/"wear-quiver.glb"),
            "actor_sha256":sha(args.repo/WALK),"bow_sha256":sha(args.fixture/"bow.glb"),
            "bow_C4_yxz":t.prop_angle,"quiver_yxz":t.info["setup"]["angle"],"tested":tests}
    args.output.write_text(json.dumps(payload,indent=2)+"\n",encoding="UTF-8")


if __name__=="__main__":
    p=argparse.ArgumentParser()
    p.add_argument("repo",type=Path)
    p.add_argument("fixture",type=Path)
    p.add_argument("output",type=Path)
    p.add_argument("--samples",type=int,default=121)
    p.add_argument("--offsets",type=float,nargs="+",default=[.25])
    main(p.parse_args())
