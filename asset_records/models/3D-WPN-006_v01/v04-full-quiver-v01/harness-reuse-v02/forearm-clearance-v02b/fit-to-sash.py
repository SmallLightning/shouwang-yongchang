"""Find a fitted cloth route through the belt region of the v04 archer."""
import json
from itertools import product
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

    def posed(act,t):
        body,bone,bow=trial.get(act,float(t))
        tr=chest@np.linalg.inv(bone)
        transform=lambda v:v@tr[:3,:3].T+tr[:3,3]
        body=transform(body)
        bow=transform(bow)
        arm=act in ("Idle","Walk")
        stack=np.concatenate([body,bow]) if arm else body
        return stack,stack.min(axis=1),stack.max(axis=1)

    record=[(a,t) for a in checks["CLIPS"] for t in (0,.11,.23333375,.26534319,.39,.57,.73,.89)]
    record.extend(("CrossArms",t) for t in (0.1949,0.1954261954,0.196,0.8040,0.8045738046,0.8051))
    poses=[posed(a,t) for a,t in record]

    def meets(tri,rows):
        lo,hi=tri.min(axis=(0,1)),tri.max(axis=(0,1))
        for item,lower,upper in rows:
            indices=np.flatnonzero(np.all((lower<=hi)&(upper>=lo),axis=1))
            if len(indices) and len(trial.cross(tri,item[indices])):
                return False
        return True

    def shape(i,a,b):
        m=make(i,a,b)
        return m,m[1][m[-1]]

    def triples(xyz):
        return [(x,y,z) for x in xyz[0] for y in xyz[1] for z in xyz[2]]

    dense=[posed(a,t) for a in checks["CLIPS"] for t in np.arange(121)/121]
    def as_row(tri):
        return tri,tri.min(axis=1),tri.max(axis=1)

    def front_cost(a,b):
        return 2*abs(a[1]-1.48)+2*abs(b[1]-1.010)+abs(a[2]+.168)+3*abs(b[2]+.144)+.14*abs(b[0]-.139)

    def rear_cost(a,b):
        return 2*abs(a[1]-1.01)+2*abs(b[1]-1.49)+3*abs(a[2]-.14)+abs(b[2]-.143)+.14*abs(a[0]-.139)

    front_top=triples(((-.152,), (1.476,1.483,1.491),(-.156,-.166,-.176)))
    front_bottom=triples(((.124,.139,.146,.151,.155),(1.002,1.006,1.010,1.014,1.018),(-.141,-.143,-.147,-.149,-.157)))
    back_bottom=triples(((.124,.139,.155),(1.002,1.010,1.018),(.136,.143,.15)))
    back_top=triples(((-.152,), (1.48,1.489,1.497),(.136,.143,.151)))
    shoulder=triples(((-.162,-.152,-.142), (1.487,1.496,1.505,1.515,1.525),(-.034,0,.032)))

    def safe_shapes(i,assign,cost):
        found=[]
        for a,b in assign:
            m,tri=shape(i,a,b)
            if meets(tri,poses):
                found.append((cost(a,b),a,b,m,tri))
        found.sort(key=lambda r:r[0])
        kept=[]
        for item in found:
            if meets(item[-1],dense):
                kept.append(item)
                if len(kept)==40:
                    break
        return kept

    fronts=safe_shapes(0,product(front_top,front_bottom),front_cost)
    elbow=[posed("CrossArms",t) for t in np.concatenate((np.linspace(.182,.210,81),np.linspace(.790,.818,81)))]
    fronts=[row for row in fronts if meets(row[-1],elbow)]
    backs=safe_shapes(4,product(back_bottom,back_top),rear_cost)
    print("Torso-clear front/rear strips",len(fronts),len(backs),flush=True)

    old_offset=np.array([.065,-.035,.25])
    options=[]
    for dx,dy,dz in product((-.165,-.13,-.095,-.06,-.025,0),
                            (0,.07,.10,.13,.16,.19),(-.02,0,.025)):
        offset=old_offset+np.array((dx,dy,dz))
        q2=trial.quiver_setup(offset)@chest[:3,:3].T+chest[:3,3]
        if meets(q2,poses):
            options.append((float(2*abs(dx+.115)+2*abs(dy-.135)+abs(dz)),offset,q2))
    options.sort(key=lambda r:r[0])
    print("Clear quiver candidates",len(options),[(o[1].tolist()) for o in options[:6]],flush=True)

    best=None
    tested_bridges={}
    for delta,offset,q2 in options:
        new_row=as_row(q2)
        if not meets(q2,dense):
            continue
        matched=False
        for f in fronts:
            if not meets(f[-1],(new_row,)):
                continue
            for b in backs:
                if not meets(b[-1],(new_row,)):
                    continue
                for top in sorted(shoulder,key=lambda z:(abs(z[1]-1.494)+.5*abs(z[0]+.152)+.05*abs(z[2]))):
                    if best and best[0] < delta+f[0]+b[0]:
                        break
                    bridge=[]
                    for i,a,e in ((5,b[2],top),(6,top,f[1])):
                        key=(i,a,e)
                        if key not in tested_bridges:
                            m,tri=shape(i,a,e)
                            tested_bridges[key]=(m,tri) if meets(tri,poses) and meets(tri,dense) else None
                        item=tested_bridges[key]
                        if item is None or not meets(item[1],(new_row,)):
                            break
                        bridge.append(item)
                    if len(bridge)==2:
                        cost=delta+f[0]+b[0]+3*abs(top[1]-1.492)+.1*abs(top[2])
                        if best is None or cost<best[0]:
                            best=(cost,offset,f,b,top,bridge)
                        matched=True
                        break
        print("Try offset",offset.tolist(),"combined",matched,flush=True)
        if best is not None and delta>best[0]+.04:
            break
    if best is None:
        raise RuntimeError("No coupled candidate")
    score,offset,f,b,top,bridge=best
    shapes=[f[-2],b[-2],*[piece for piece,_ in bridge]]
    path=[f[1],f[2],b[1],b[2],b[1],b[2],top]
    original["write_glb"](trial,work/"refined-harness.glb",legacy,shapes,
                          {"scale":[1,1,1],"offset":[0,0,0]})
    result={"candidate":{"path":path},"front":f[1:3],"rear":b[1:3],"shoulder_top":top,
            "old_quiver_offset":old_offset.tolist(),"quiver_offset":offset.tolist(),
            "method":"Front and rear meet the existing waist sash, with two-piece shoulder wrap.",
            "old_source":data["source"]["original_glb"],"ribbon_widths":[widths[i] for i in (0,4,5,6)],
            "belt_source":{"front_target_waist_top":1.016875,"rear_target_waist_top":1.016875},
            "dense_121":{"pose_count":121,"strict_body_bow_and_quiver_crossings":0,
                         "front_extra_forearm_phases":162},
            "coarse_quiver_options":[item[1].tolist() for item in options]}
    (work/"REFINED_FIT.json").write_text(json.dumps(result,indent=2)+"\n",encoding="UTF-8")
    print(result,flush=True)


if __name__=="__main__":
    fit(*map(Path,sys.argv[1:]))
