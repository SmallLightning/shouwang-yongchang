"""Inspect pose candidates using the actual v07 native meshes and R1 pivots."""
import argparse
from collections import Counter
import json
from pathlib import Path
import runpy
import numpy as np

HELPERS=Path("asset_records/models/3D-VMD-008_v01/runtime-attachment-v01")
FIT=Path("asset_records/models/3D-ENM-004_v01/appearance-v14-review/fit-coat-motion.py")
sides=("L","R")
joints=tuple(f"{bone}{s}" for s in sides for bone in ("UpperArm","Forearm"))
cuffs={s:f"folded linen hem {s}" for s in sides}
wrists={s:f"dark wrist guard {s}" for s in sides}
cloth=("chest jacket","waist jacket","upper shoulder drape","front waist fold","back waist rise",
       "linen waist wrap","waist wrap upper edge","short linen collar","cross linen collar",
       "v05 continuous crossbody hemp","quiver_body","linen_harness","front fabric knot","tall sash tab",
       "short sash tab","front sash pocket facing","rear sash pocket facing","neck")
cloth+=tuple(f"arrow_slot_{i}" for i in range(1,6))

def quat(angles):
    sx,sy,sz=np.sin(np.radians(angles)/2)
    cx,cy,cz=np.cos(np.radians(angles)/2)
    return np.array((sx*cy*cz-cx*sy*sz,cx*sy*cz+sx*cy*sz,cx*cy*sz-sx*sy*cz,
                     cx*cy*cz+sx*sy*sz))

def transform(points,matrix):
    return points@matrix[:3,:3].T+matrix[:3,3]

class Scene:
    def __init__(self,repo,glb):
        helpers=repo/HELPERS
        fit=runpy.run_path(str(repo/FIT))
        pack=runpy.run_path(str(helpers/"equipment-follow/build-equipment-follow.py"))["fixture"]
        checks=runpy.run_path(str(helpers/"equipped-walk-v04/check-equipped-crossings.py"))
        checks["positive_control"]()
        self.hit=checks["overlaps"]
        self.matrix=fit["quaternion_matrix"]
        self.lerp=fit["interpolate"]
        model=object.__new__(fit["Model"])
        model.doc,model.data=pack.read_glb(glb)
        model.nodes=model.doc["nodes"]
        model.ids={n["name"]:i for i,n in enumerate(model.nodes)}
        model.parents={j:i for i,n in enumerate(model.nodes) for j in n.get("children",[])}
        self.model=model
        self.rest=model.world({},0)
        self.origin={joint:self.rest[model.ids[joint]][:3,3] for joint in joints}
        self.anchor={s:self.rest[model.ids["Hand"+s]][:3,3] for s in sides}
        self.bases={}
        self.basecounts={}
        self.fore={}
        self.arms={}
        body=[]
        for i,n in enumerate(model.nodes):
            if "mesh" not in n:
                continue
            label=n["name"]
            ancestor=i
            arm=None
            while ancestor in model.parents:
                node=model.nodes[ancestor]["name"]
                if node in joints:
                    arm=node
                    break
                ancestor=model.parents[ancestor]
            if label.startswith("bow_") or arm is None and label not in cloth:
                continue
            tri=[]
            for p in model.doc["meshes"][n["mesh"]]["primitives"]:
                pos=model.acc(p["attributes"]["POSITION"])
                indices=model.acc(p["indices"]).astype(int).reshape(-1,3)
                tri.append(transform(pos[indices],self.rest[i]))
            tri=np.concatenate(tri)
            if arm is None:
                body.append((label,tri))
            else:
                if label in ("palm","thumb"):
                    label=f"{label} {arm[-1]}"
                points=tri-self.origin[arm]
                self.bases[label]=(arm,points)
                self.basecounts[label]=len(points)
                if arm.startswith("Forearm"):
                    self.fore.setdefault(arm[-1],[]).append(label)
                else:
                    self.arms.setdefault(arm[-1],[]).append(label)
        self.body=dict(body)
        self.body_lo={k:v.min(axis=(0,1)) for k,v in self.body.items()}
        self.body_hi={k:v.max(axis=(0,1)) for k,v in self.body.items()}
        clip=model.curves("CrossArms")
        self.original={name:clip[model.ids[name]]["rotation"] for name in joints}
        def flatten(components):
            keys=[]
            for piece in components:
                keys.extend(range(piece.shape[0]))
            return np.asarray(keys)
        self.group_body=np.concatenate(list(self.body.values()))
        self.group_body_labels=np.concatenate([np.repeat(name,len(v)) for name,v in self.body.items()])

    def parameters(self, rows):
        times=np.array([r[0] for r in rows])
        curves={n:(times,np.array([quat(row[i+1]) for row in rows]))
                for i,n in enumerate(joints)}
        return curves

    def placed(self,curves,t):
        rotation={n:self.matrix(self.lerp(*curves[n],t,True)) for n in joints}
        pos={}
        parts={}
        hands={}
        elbows={}
        for side in sides:
            upper,fore="UpperArm"+side,"Forearm"+side
            m=rotation[upper]
            elbow=self.origin[upper]+m@(self.origin[fore]-self.origin[upper])
            f=m@rotation[fore]
            pos[upper]=(m,self.origin[upper])
            pos[fore]=(f,elbow)
            hands[side]=elbow+f@(self.anchor[side]-self.origin[fore])
            elbows[side]=elbow
        for label,(joint,points) in self.bases.items():
            m, origin=pos[joint]
            parts[label]=points@m.T+origin
        return parts,hands,elbows

    def crossings(self,curves,t):
        arms,hands,elbows=self.placed(curves,t)
        stats=Counter()
        # All arm meshes against torso and gear. Cross-arm mesh pairs are also exhaustive.
        for label,a in arms.items():
            hit,_=self.hit(a,self.group_body)
            if len(hit):
                for other,count in Counter(self.group_body_labels[hit[:,1]]).items():
                    stats[(label,other)]+=count
        for left in self.arms["L"]+self.fore["L"]:
            for right in self.arms["R"]+self.fore["R"]:
                hit,_=self.hit(arms[left],arms[right])
                if len(hit):
                    stats[(left,right)]+=len(hit)
        for side in sides:
            for wrist in self.fore[side]:
                if wrist.startswith(("dark wrist","guard upper","guard lower","palm","thumb")):
                    hit,_=self.hit(arms[cuffs[side]],arms[wrist])
                    if len(hit):
                        stats[(cuffs[side],wrist)]+=len(hit)
        return stats,hands,elbows

    def sweep(self,curves,count):
        phases=np.linspace(0,1,count)
        counts=Counter()
        severity=Counter()
        collision_times={}
        for i,t in enumerate(phases):
            stat,_,_=self.crossings(curves,float(t))
            counts.update(stat.keys())
            severity.update(stat)
            for key in stat:
                collision_times.setdefault(key,[]).append(i)
        return counts,severity,collision_times

def inspect(repo,glb):
    scene=Scene(repo,glb)
    old=scene.original
    def summarize(curve):
        counts,sev,_=scene.sweep(curve,61)
        print("hit counts",counts,flush=True)
        for t in (0,.167,.25,.4,.5):
            p,h,e=scene.crossings(curve,t)
            print(t,"hands",[np.round(v*16,2).tolist() for v in h.values()],
                  "elbows",[np.round(v*16,2).tolist() for v in e.values()],"hit",p,flush=True)
    print("v07");summarize(old)
    options=[
        ("splayed early",[(0,[0,0,0],[0,0,0],[0,0,0],[0,0,0]),
           (.24,[31,0,-8],[35,-8,0],[31,0,8],[35,8,0]),
           (.5,[55,0,14],[58,-44,38],[55,0,-14],[64,45,-38])]),
        ("more outward peak",[(0,[0,0,0],[0,0,0],[0,0,0],[0,0,0]),
           (.23,[34,0,-10],[33,-8,0],[34,0,10],[33,8,0]),
           (.5,[63,0,-2],[45,-45,56],[57,0,0],[57,45,-56])]),
        ("separated",[(0,[0,0,0],[0,0,0],[0,0,0],[0,0,0]),
           (.23,[42,0,-10],[35,-12,9],[39,0,10],[33,12,-9]),
           (.5,[58,0,0],[61,-52,51],[48,0,2],[38,38,-61])]),
    ]
    for name,rows in options:
        print(name,flush=True);summarize(scene.parameters(rows+[(1-t,*keys) for t,*keys in reversed(rows[:-1])]))

if __name__=="__main__":
    parser=argparse.ArgumentParser()
    parser.add_argument("repo",type=Path)
    parser.add_argument("glb",type=Path)
    args=parser.parse_args()
    inspect(args.repo,args.glb)
