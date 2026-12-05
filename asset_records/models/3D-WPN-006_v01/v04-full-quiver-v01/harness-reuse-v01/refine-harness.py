"""Fit the original hemp pieces to a continuous temporary R1 harness path."""
from collections import Counter
from itertools import product
import json
from pathlib import Path
import runpy
import sys

import numpy as np

PLAN=(("front diagonal hemp strap",0,1,1,0,2,(0,0,-1)),
      ("hip connection",1,2,2,1,0,(1,0,0)),
      ("hip connection",2,3,2,1,0,(1,0,0)),
      ("hip connection",3,4,2,1,0,(1,0,0)),
      ("back diagonal hemp strap",4,5,1,0,2,(0,0,1)),
      ("hemp shoulder bridge",5,6,2,0,1,(0,1,0)),
      ("hemp shoulder bridge",6,0,2,0,1,(0,1,0)))


def main(repo,fixture,root):
    original=runpy.run_path(str(root/"fit-legacy-harness.py"))
    helper=runpy.run_path(str(repo/original["PRIOR"]/"check-full-quiver.py"))
    worn=helper["Trial"](repo,fixture)
    old=repo/original["SRC"]/"3D-SOL-001_gray_DRAFT_v01.glb"
    source=repo/original["SRC"]/"3D-SOL-001_gray_DRAFT_v01.bbmodel"
    original_model=worn.fit["Model"](old)
    ref=json.loads(source.read_bytes())
    selected=original["parts"](original_model,ref,original["BARS"])
    meta=json.loads((root/"FITTING.json").read_bytes())
    assert original["sha"](old)==meta["original_glb"] and original["sha"](source)==meta["original_bbmodel"]
    lookup={name:(p,n,u,i) for name,p,n,u,i in selected}
    elements={e["name"]:e for e in ref["elements"]}

    def make(coords):
        shapes=[]
        for name,ai,bi,long,wide,thick,face_dir in PLAN:
            a,b=np.asarray(coords[ai]),np.asarray(coords[bi])
            delta=b-a
            distance=np.linalg.norm(delta)
            direction=delta/distance
            normal=np.asarray(face_dir)-np.dot(face_dir,direction)*direction
            normal/=np.linalg.norm(normal)
            basis=np.empty((3,3))
            basis[:,long]=direction
            basis[:,wide]=np.cross(direction,normal)
            basis[:,thick]=normal
            if np.linalg.det(basis)<0:
                basis[:,wide]*=-1
            e=elements[name]
            r=np.radians(e.get("rotation",[0,0,0])[2])
            source_basis=np.array(((np.cos(r),-np.sin(r),0),(np.sin(r),np.cos(r),0),(0,0,1)))
            p,n,uv,face=lookup[name]
            local=(p-p.mean(axis=0))@source_basis
            measure=np.ptp(local,axis=0)
            target=measure.copy()
            target[long]=distance+.012
            if long==1:
                target[wide]=.054
            else:
                target[wide]=.048
            target[thick]=.012
            scale=target/measure
            p=(local*scale)@basis.T+(a+b)*.5
            norms=((n@source_basis)/scale)@basis.T
            norms/=np.linalg.norm(norms,axis=-1,keepdims=True)
            shapes.append((f"{name} {ai}-{bi}",p,norms,uv,face))
        return shapes

    chest=worn.actor.world({},0)[worn.qslot]
    inverse=np.linalg.inv(chest)
    local_quiver=worn.quiver_setup((.065,-.035,.25))
    clips=helper["CLIPS"]
    def check(shapes,phase_count,verbose=False):
        strips=np.concatenate([p[idx] for _,p,_,_,idx in shapes])
        names=np.array([name for name,_,_,_,idx in shapes for _ in idx])
        bound=strips@inverse[:3,:3].T+inverse[:3,3]
        reports={}
        totals=Counter()
        for act in clips:
            frames=Counter()
            terms=Counter()
            for t in np.arange(phase_count)/phase_count:
                body,bone,bow=worn.get(act,float(t))
                blocks=bound@bone[:3,:3].T+bone[:3,3]
                quiver=local_quiver@bone[:3,:3].T+bone[:3,3]
                for role,obj,g in (("body",body,worn.skin[-1]),("quiver",quiver,worn.groups),
                                   ("bow",bow,worn.bow_groups)):
                    if role=="bow" and act not in ("Idle","Walk"):
                        continue
                    hits=worn.cross(blocks,obj)
                    if len(hits):
                        frames[role]+=1
                        totals[role]+=len(hits)
                        if verbose:
                            terms.update(f"{names[i]} / {g[j]}" for i,j in hits)
            reports[act]={"samples_with_crossings":dict(frames),"pairs":dict(terms)}
        return {"summary":{k:totals[k] for k in ("body","quiver","bow")},"clips":reports}

    def path(shoulder_y,waist_y,front,back,side):
        return [(-.152,shoulder_y-.039,-front),(.138,waist_y,-front),
                (side,waist_y,-front+.022),(side,waist_y,back-.02),
                (.135,waist_y,back),(-.152,shoulder_y-.033,back),(-.152,shoulder_y,0)]
    cache={}
    def weigh(coords):
        results=[]
        for name,ai,bi,*_ in PLAN:
            key=(ai,bi,coords[ai],coords[bi])
            if key not in cache:
                mesh=make(coords)[len(results)]
                cache[key]=check([mesh],8)["summary"]
            results.append(cache[key])
        return {role:sum(row[role] for row in results) for role in ("body","quiver","bow")}

    scored=[]
    for sy,wy,fz,bz,side,drop in product((1.525,1.548),(1.018,1.06,1.09),(.184,.194),
                                      (.143,.146,.149),(.207,.216,.225),(-.10,-.055,0,.04)):
        coords=path(sy,wy,fz,bz,side)
        for i in (2,3):
            x,y,z=coords[i]
            coords[i]=(x,y+drop,z)
        scores=weigh(coords)
        size=(sy-1.5)+abs(wy-1.018)+(fz-.17)+(bz-.14)+(side-.20)+abs(drop)
        scored.append({"path":coords,"param":(sy,wy,fz,bz,side,drop),"scores":scores,"space_cost":size})
    scored.sort(key=lambda a:(sum(a["scores"].values()),a["space_cost"]))
    print(f"Scored {len(scored)} paths with {len(cache)} distinct segments",flush=True)
    validated=[]
    for row in scored[:10]:
        dense=check(make(row["path"]),121,True)
        validated.append((row,dense))
        if not any(dense["summary"].values()):
            break
    chosen,final=min(validated,key=lambda r:(sum(r[1]["summary"].values()),r[0]["space_cost"]))
    geometry=make(chosen["path"])
    original["write_glb"](worn,root/"refined-harness.glb",original_model,geometry,
                          {"scale":[1,1,1],"offset":[0,0,0]})
    data={"source":meta,"candidate":chosen,"tried":scored,"dense_121":final,
          "finalists":[{"param":r["param"],"dense_121":d} for r,d in validated],
          "ribbon_width_guideline":.054,"ribbon_depth":.012}
    (root/"REFINED_FIT.json").write_text(json.dumps(data,indent=2)+"\n",encoding="UTF-8")
    print(chosen,final,flush=True)


if __name__=="__main__":
    main(*map(Path,sys.argv[1:]))
