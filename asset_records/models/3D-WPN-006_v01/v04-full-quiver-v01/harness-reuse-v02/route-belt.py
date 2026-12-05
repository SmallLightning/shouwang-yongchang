"""Find a fitted cloth route through the belt region of the v04 archer."""
import json
from pathlib import Path
import runpy
import sys

import numpy as np

def fit(repo,fixture,prior,work):
    original=runpy.run_path(str(prior/"fit-legacy-harness.py"))
    checks=runpy.run_path(str(prior.parent/"check-full-quiver.py"))
    trial=checks["Trial"](repo,fixture)
    ref=repo/original["SRC"]/"3D-SOL-001_gray_DRAFT_v01.bbmodel"
    legacy=trial.fit["Model"](ref.with_suffix(".glb"))
    source=json.loads(ref.read_bytes())
    lookup={n:(v,b,u,f) for n,v,b,u,f in original["parts"](legacy,source,original["BARS"])}
    old={
        item["name"]:item for item in source["elements"] if item["name"] in lookup
    }
    data=json.loads((prior/"REFINED_FIT.json").read_bytes())
    known=data["candidate"]["path"]
    chest=trial.actor.world({},0)[trial.qslot]
    q_local=trial.quiver_setup((.065,-.035,.25))
    q=q_local@chest[:3,:3].T+chest[:3,3]
    names=("front diagonal hemp strap","hip connection","hip connection",
           "hip connection","back diagonal hemp strap","hemp shoulder bridge","hemp shoulder bridge")
    facing=((0,0,-1),(1,0,-1),(1,0,0),(1,0,1),(0,0,1),(0,1,0),(0,1,0))
    slots=((1,0,2),(2,1,0),(2,1,0),(2,1,0),(1,0,2),(2,0,1),(2,0,1))
    widths=(.046,.038,.031,.035,.051,.044,.044)
    depth=.009

    def make(i,a,b):
        name=names[i]
        p,n,uv,idx=lookup[name]
        long,wide,thin=slots[i]
        a,b=np.asarray(a),np.asarray(b)
        d=b-a
        distance=np.linalg.norm(d)
        direction=d/distance
        normal=np.asarray(facing[i])-np.dot(facing[i],direction)*direction
        normal/=np.linalg.norm(normal)
        basis=np.empty((3,3))
        basis[:,long]=direction
        basis[:,wide]=np.cross(direction,normal)
        basis[:,thin]=normal
        if np.linalg.det(basis)<0:
            basis[:,wide]*=-1
        r=np.radians(old[name].get("rotation",(0,0,0))[2])
        authored=np.array(((np.cos(r),-np.sin(r),0),(np.sin(r),np.cos(r),0),(0,0,1)))
        local=(p-p.mean(axis=0))@authored
        scale=np.empty(3)
        scale[long]=distance+.011
        scale[wide]=widths[i]
        scale[thin]=depth
        scale/=np.ptp(local,axis=0)
        vertices=(local*scale)@basis.T+(a+b)*.5
        normals=((n@authored)/scale)@basis.T
        normals/=np.linalg.norm(normals,axis=1,keepdims=True)
        return f"{name} {i}-{(i+1)%7}",vertices,normals,uv,idx

    # Cache all body and bow triangles in the same neutral Chest space as the harness.
    # Narrow the broad phase once per edge and use the repo's actual triangle test.
    def geo(act,t):
        body,bone,bow=trial.get(act,float(t))
        tr=chest@np.linalg.inv(bone)
        transform=lambda v:v@tr[:3,:3].T+tr[:3,3]
        body=transform(body)
        if act in ("Idle","Walk"):
            return np.concatenate([body,transform(bow)])
        return body

    def collection(samples):
        rows=[geo(act,t) for act,t in samples]
        return [(item,item.min(axis=1),item.max(axis=1)) for item in rows]

    coarse=[("CrossArms",t) for t in (0,.13,.20,.23333375,.26534319,.32,.4,.6,.75,.83,.88)]
    coarse += [(act,t) for act in ("Walk","RaiseHand","TurnHead","Idle") for t in (0,.13,.31,.49,.67,.84)]
    samples=collection(coarse)
    q_data=(q,q.min(axis=1),q.max(axis=1))

    def meets(tri,rows):
        lo,hi=tri.min(axis=(0,1)),tri.max(axis=(0,1))
        for item,lower,upper in rows:
            indices=np.flatnonzero(np.all((lower<=hi)&(upper>=lo),axis=1))
            if len(indices) and len(trial.cross(tri,item[indices])):
                return False
        return True

    def allowed(i,a,b,testing=samples):
        mesh=make(i,a,b)
        tri=mesh[1][mesh[-1]]
        return meets(tri,(q_data,)) and meets(tri,testing)

    def cost(i,a,b):
        a,b=np.array(a),np.array(b)
        dist=float(np.linalg.norm(b-a))
        if i in (1,2,3):
            return dist+0.52*abs(b[1]-.984)+0.35*abs(b[0]-.199)
        if i==0:
            return dist+.5*abs(b[1]-.981)+.8*abs(a[2]+.167)
        return dist

    # Wrap the belt below the moving elbow, with front and rear turns independently steerable.
    def layer(xs,ys,zs):
        return [(x,y,z) for x in xs for y in ys for z in zs]
    ly=(.891,.909,.928,.949,.971,.994,1.014,1.037,1.066,1.090,1.116)
    candidates=[
        layer((-.152,), (1.472,1.479,1.486),(-.166,-.176,-.184)),
        layer((.131,.147),ly,(-.164,-.174,-.184,-.197)),
        layer((.183,.196,.207,.218,.231,.244),ly,(-.183,-.162,-.142,-.122)),
        layer((.187,.198,.210,.222,.234),ly,(.108,.128,.139)),
        layer((.134,.150),ly,(.141,.148,.154)),
        [tuple(known[5])],
        [tuple(known[6])],
    ]
    # Only keep the best six paths to each vertex. Edges are physical parts shared by many paths.
    good={}
    starts=[]
    visited=0
    winners=[]
    end=tuple(known[6])
    for a in candidates[0]:
        if allowed(6,end,a):
            starts.append(a)
    for start in starts:
        best={start:[(cost(6,end,start),(start,))]}
        for i in range(6):
            target={}
            for b in candidates[i+1]:
                tally=[]
                for a,paths in best.items():
                    # The return should follow the belt without an abrupt long y excursion.
                    if i in (1,2,3) and abs(a[1]-b[1])>.075:
                        continue
                    key=(i,a,b)
                    if key not in good:
                        visited+=1
                        good[key]=allowed(i,a,b)
                    if good[key]:
                        extra=cost(i,a,b)
                        tally.extend((rank+extra,route+(b,)) for rank,route in paths)
                if tally:
                    target[b]=sorted(tally)[:6]
            if start==starts[0]: print('level',i,len(best),len(target),flush=True)
            best=target
            if not best:
                break
        for rank,route in best.get(end,[]):
            winners.append((rank,route))
    print("Belt edges",visited,"candidates",len(winners),flush=True)
    if not winners:
        raise RuntimeError("No coarse pass for the belt under direct routing")
    dense=collection([(act,t) for act in checks["CLIPS"] for t in np.arange(121)/121])
    decision=[]
    for score,route in sorted(winners):
        broken=[i for i in range(7) if not allowed(i,route[i],route[(i+1)%7],dense)]
        decision.append({"score":score,"coordinates":route,"failed_segments_at_121":broken})
        if not broken:
            break
    chosen=min(decision,key=lambda row:(len(row["failed_segments_at_121"]),row["score"]))
    route=chosen["coordinates"]
    shapes=[make(i,route[i],route[(i+1)%7]) for i in range(7)]
    original["write_glb"](trial,work/"refined-harness.glb",legacy,shapes,
                          {"scale":[1,1,1],"offset":[0,0,0]})
    data={"old_route":known,"candidate":{"path":route},"saved_route":chosen,
          "ribbon_widths":widths,"depth":depth,"candidates":decision,"scored_edges":visited,
          "coarse_pose_count":len(samples),"dense_times_per_clip":121}
    (work/"REFINED_FIT.json").write_text(json.dumps(data,indent=2)+"\n",encoding="UTF-8")
    print(chosen,flush=True)


if __name__=="__main__":
    fit(*map(Path,sys.argv[1:]))
