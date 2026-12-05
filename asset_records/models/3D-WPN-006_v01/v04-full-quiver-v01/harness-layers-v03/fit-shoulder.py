"""Find a fitted cloth route through the belt region of the v04 archer."""
import json
from itertools import product
from pathlib import Path
import runpy
import sys

import numpy as np

def fit(repo,fixture,prior,source_run,work):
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
    data=json.loads((source_run/"REFINED_FIT.json").read_bytes())
    chest=trial.actor.world({},0)[trial.qslot]
    q_local=trial.quiver_setup(data['quiver_offset'])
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


    clipped=trial.fit["Model"](work/"actor-lapel.glb")
    skin=trial.c["skinned_triangles"](clipped)
    bow_local=trial.local_bow
    chest_id=clipped.ids["Chest"]
    clips={clip:clipped.curves(clip) for clip in checks["CLIPS"]}
    def frame(act,t):
        world=clipped.world(clips[act],t)
        body=trial.c["pose_triangles"](skin,world)
        common=chest@np.linalg.inv(world[chest_id])
        geom=body@common[:3,:3].T+common[:3,3]
        if act in ("Idle","Walk"):
            h=common@world[trial.bslot]
            geom=np.concatenate((geom,bow_local@h[:3,:3].T+h[:3,3]))
        return row(geom)

    def row(tri):
        return tri,tri.min(axis=1),tri.max(axis=1)

    def clear(tri,samples):
        bot,top=tri.min(axis=(0,1)),tri.max(axis=(0,1))
        for geom,low,high in samples:
            within=np.all((low<=top)&(high>=bot),axis=1)
            if within.any() and len(trial.cross(tri,geom[within])):
                return False
        return True

    sample=[frame(a,t) for a in clips for t in np.arange(121)/121]
    neutral=trial.c["pose_triangles"](skin,clipped.world({},0))
    shoulder=neutral[np.isin(skin[-1],("Chest","UpperArmL"))]
    x0,z0=shoulder[:,0,0],shoulder[:,0,2]
    u=shoulder[:,1]-shoulder[:,0]
    v=shoulder[:,2]-shoulder[:,0]
    areas=u[:,0]*v[:,2]-u[:,2]*v[:,0]
    usable=np.abs(areas)>1e-10
    def clearance(a,b,peak):
        locations=[]
        missing=0
        for c,d in ((a,peak),(peak,b)):
            c,d=np.array(c),np.array(d)
            for t in np.linspace(.1,.9,9):
                x,y,z=c+(d-c)*t
                p=(v[:,2]*(x-x0)-v[:,0]*(z-z0))/np.where(usable,areas,1)
                k=(-u[:,2]*(x-x0)+u[:,0]*(z-z0))/np.where(usable,areas,1)
                valid=usable&(p>=0)&(k>=0)&(p+k<=1)
                if valid.any():
                    y_actual=shoulder[:,0,1]+u[:,1]*p+v[:,1]*k
                    locations.append(float(y-y_actual[valid].max()))
                else:
                    missing+=1
        return locations,missing

    a,f_end=data["front"]
    b_start,b=data["rear"]
    baseline=tuple(data["shoulder_top"])
    candidates=[]
    for x,y,z in product((-.174,-.163,-.152,-.141),
                         (1.476,1.482,1.486,1.489,1.492,1.496),
                         (-.051,-.025,0,.025,.05)):
        top=(x,y,z)
        first=make(5,b,top)
        second=make(6,top,a)
        tris=np.concatenate((first[1][first[-1]],second[1][second[-1]]))
        if not clear(tris,(row(q),)) or not clear(tris,sample):
            continue
        gap,missing=clearance(a,b,top)
        cost=(float(np.mean(np.abs(gap))) if gap else 1)+.01*missing + .12*abs(z)
        candidates.append((cost,top,first,second,gap,missing))
    assert candidates
    score,top,first,second,gaps,missing=min(candidates,key=lambda r:r[0])

    # The existing front and rear geometry is recovered byte-for-byte as triangles/UVs.
    doc,raw=trial.rig["fixture"].read_glb(source_run/"fixtures/refined-harness.glb")
    for idx,m in enumerate(doc["meshes"][:2]):
        src=m["primitives"][0]
        generated=(make(0,a,f_end),make(4,b_start,b))[idx]
        assert np.allclose(generated[1],trial.fit["accessor"](doc,raw,src["attributes"]["POSITION"]),atol=2e-7)
    shapes=[make(0,a,f_end),make(4,b_start,b),first,second]
    original["write_glb"](trial,work/"shoulder-fit.glb",legacy,shapes,{"scale":[1,1,1],"offset":[0,0,0]})
    old_gaps,old_missing=clearance(a,b,baseline)
    result={"front":data["front"],"rear":data["rear"],"original_crest":baseline,"selected_crest":top,
            "quiver_offset":data["quiver_offset"],"passing_crest_choices":len(candidates),
            "phases_per_clip":121,
            "centerline_vertical_clearance":{"old":old_gaps,"old_unsampled_over_body":old_missing,
                                              "new":gaps,"new_unsampled_over_body":missing}}
    (work/"SHOULDER.json").write_text(json.dumps(result,indent=2)+"\n",encoding="UTF-8")
    print(result,flush=True)

if __name__=="__main__":
    fit(*map(Path,sys.argv[1:]))
