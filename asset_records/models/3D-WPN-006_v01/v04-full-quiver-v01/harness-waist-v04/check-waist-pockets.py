"""Verify the serialized sash pieces, actual native rig, and Dora frame evidence."""
from collections import Counter
import hashlib
import json
import math
from pathlib import Path
import runpy
import sys
import numpy as np
from PIL import Image

P=Path("asset_records/models/3D-WPN-006_v01/v04-full-quiver-v01")

def check(repo,fixture,out):
    base=repo/"asset_records/models/3D-VMD-008_v01/runtime-attachment-v01"
    fit=runpy.run_path(str(repo/"asset_records/models/3D-ENM-004_v01/appearance-v14-review/fit-coat-motion.py"))
    pack=runpy.run_path(str(base/"equipment-follow/build-equipment-follow.py"))["fixture"]
    collisions=runpy.run_path(str(base/"equipped-walk-v04/check-equipped-crossings.py"))
    collisions["positive_control"]()
    native=object.__new__(fit["Model"])
    native.doc,native.data=pack.read_glb(fixture/"reference-complete.glb")
    native.nodes=native.doc["nodes"]
    native.ids={n["name"]:i for i,n in enumerate(native.nodes)}
    native.parents={c:i for i,n in enumerate(native.nodes) for c in n.get("children",[])}
    h=native.ids["Hips"]
    rest=native.world({},0)
    hi=np.linalg.inv(rest[h])
    p_native=json.loads((out/"BLOCKBENCH_NATIVE.json").read_bytes())
    assert len(p_native["parts"])==4 and p_native["cubes"]==111 and p_native["meshes"]==14
    assert all(b["parent"]=="Hips" and b["texture"]==["woven-hemp.png"] and b["faces"]==6
               for b in p_native["parts"].values())
    pockets,pocket_data=pack.read_glb(fixture/"waist-pockets.glb")
    shapes={}
    texture_parity={}
    for node in pockets["nodes"]:
        name=node["name"]
        p,=pockets["meshes"][node["mesh"]]["primitives"]
        a,pix=p["attributes"],p_native["parts"][name]
        v=fit["accessor"](pockets,pocket_data,a["POSITION"])
        vi=fit["accessor"](pockets,pocket_data,p["indices"]).astype(int).reshape(-1,3)
        tex=fit["accessor"](pockets,pocket_data,a["TEXCOORD_0"])*np.asarray((1,-1))+np.asarray((0,1))
        actual=np.asarray(pix["positions"])/16
        uv=np.asarray(pix["uv"]).reshape(-1,2)
        pos_error=np.max(np.abs(actual[:,None]-v[None,:]),axis=2)
        uv_error=np.max(np.abs(uv[:,None]-tex[None,:]),axis=2)
        candidate=np.where(pos_error<2e-6,uv_error,100)
        score=(float(max(pos_error.min(axis=0).max(),pos_error.min(axis=1).max())),
               float(max(candidate.min(axis=0).max(),candidate.min(axis=1).max())))
        assert score[0]<2e-6 and score[1]<1e-6
        texture_parity[name]={"component_difference":score[0],"uv_difference":score[1]}
        shapes[name]=(v,vi)

    def leaves(i):
        return {i}.union(*(leaves(j) for j in native.nodes[i].get("children",[])))
    wearing={key:leaves(native.ids[name]) for key,name in (("strap","V03 cross-body hemp"),
                ("quiver","Five-arrow quiver"),("bow","C4 bow"))}
    parts={k:[] for k in ("body",*wearing)}
    by_name={}
    for i,node in enumerate(native.nodes):
        if "mesh" not in node:
            continue
        role=next((k for k,indices in wearing.items() if i in indices),"body")
        name=node["name"]
        groups=[]
        for primitive in native.doc["meshes"][node["mesh"]]["primitives"]:
            v=native.acc(primitive["attributes"]["POSITION"])
            f=native.acc(primitive["indices"]).astype(int).reshape(-1,3)
            parts[role].append((name,i,v[f]))
            groups.append(v)
        by_name[name]=(i,np.unique(np.concatenate(groups),axis=0))

    def transform(pts,m):
        return pts@m[:3,:3].T+m[:3,3]
    actual={}
    layout=json.loads((out/"FIT.json").read_bytes())["fitting"]
    mark=json.loads((repo/P/"harness-layers-v03/SHOULDER.json").read_bytes())
    dep_meta={}
    for side,name,e,sign in (("front","front diagonal hemp strap 0-1",1,-1),
                              ("rear","back diagonal hemp strap 4-5",0,1)):
        i,v=by_name[name]
        p=transform(v,rest[i])
        order=np.argsort(np.linalg.norm(p-np.asarray(mark[side][e]),axis=1))[:4]
        actual[side]=(i,v[order],sign)
        pocket=shapes[side+" sash pocket facing"][0]
        connecting=shapes[side+" sash pocket fold"][0]
        left,right,y0,y1,depth,sash=layout[side]["pocket_bounds"]
        lower,upper=pocket.min(axis=0),pocket.max(axis=0)
        assert max(abs(left-lower[0]),abs(right-upper[0]),abs(max(y0,y1)-upper[1]))<1e-7
        assert abs(min(sign*pocket[:,2])-depth)<1e-7
        assert abs(min(sign*connecting[:,2])-sash)<1e-7
        fit_i,belt=by_name["linen waist wrap"]
        box=transform(belt,rest[fit_i])
        connect_contact=connecting[np.isclose(connecting[:,2]*sign,sash,atol=1e-7)]
        assert len(connect_contact)==12 or len(connect_contact)==4 or len(connect_contact)==8
        assert np.all(connect_contact[:,:2]>=box[:,:2].min(axis=0)-1e-7)
        assert np.all(connect_contact[:,:2]<=box[:,:2].max(axis=0)+1e-7)
        assert abs((box[:,2]*sign).max()-sash)<1e-7
        area=float(np.prod(np.ptp(connect_contact[:,:2],axis=0)))
        dep_meta[side]={"left":left,"right":right,"floor":float(lower[1]),"top0":y0,"top1":y1,
                        "depth":depth,"sash_contact_rectangle_area":area}

    pieces=list(shapes.items())
    for k,(name,(v,idx)) in enumerate(pieces):
        for another,(vertices,faces) in pieces[k+1:]:
            assert not len(collisions["overlaps"](v[idx],vertices[faces])[0]),(name,another)
    for side,sign in (("front",-1),("rear",1)):
        fold=shapes[side+" sash pocket fold"][0]
        facing=shapes[side+" sash pocket facing"][0]
        inner=float(np.min(facing[:,2]*sign))
        outer=float(np.max(fold[:,2]*sign))
        assert abs(inner-outer)<1e-7
        assert min(fold[:,2]*sign)<inner<max(facing[:,2]*sign)
        y0=max(float(fold[:,1].min()),float(facing[:,1].min()))
        y1=min(float(fold[:,1].max()),float(facing[:,1].max()))
        xl=max(float(fold[:,0].min()),float(facing[:,0].min()))
        xr=min(float(fold[:,0].max()),float(facing[:,0].max()))
        contact=(xr-xl)*(y1-y0)
        assert xr>xl and y1>y0
        dep_meta[side]["fold_facing_shared_plane_area"]=contact
        dep_meta[side]["fold_facing_plane_difference"]=abs(inner-outer)
    shell=np.concatenate([v[i] for v,i in shapes.values()])
    clips={a["name"]:native.curves(a["name"]) for a in native.doc["animations"]}

    def check_phase(name,t):
        w=native.world(clips[name],float(t))
        posed=transform(shell,w[h]@hi)
        lo,upper=posed.min(axis=(0,1)),posed.max(axis=(0,1))
        problems=Counter()
        for role,values in parts.items():
            if role=="bow" and name not in ("Idle","Walk"):
                continue
            for label,i,t in values:
                q=transform(t,w[i])
                if np.all((q.min(axis=(0,1))<=upper+1e-7)&(q.max(axis=(0,1))>=lo-1e-7)):
                    pairs=collisions["overlaps"](posed,q)[0]
                    if len(pairs):
                        problems[f"{role}/{label}"]+=len(pairs)
        covered={}
        for side,(i,v,sign) in actual.items():
            xy=transform(v,rest[h]@np.linalg.inv(w[h])@w[i])
            q=dep_meta[side]
            ceiling=q["top0"]+(q["top1"]-q["top0"])*(xy[:,0]-q["left"])/(q["right"]-q["left"])
            low=(xy[:,0]>=q["left"])&(xy[:,0]<=q["right"])&(xy[:,1]>=q["floor"])
            high=(xy[:,1]<=ceiling)&(xy[:,2]*sign<=q["depth"])
            covered[side]=int((low&high).sum())
        return problems,covered

    dora={}
    points={}
    for log in ("DORA_MAIN.txt","DORA_REAR.txt"):
        for line in (out/log).read_text(encoding="utf-8-sig").splitlines():
            if "[WAIST] " not in line:
                continue
            stage,*row=line.split("[WAIST] ",1)[1].split()
            if stage=="POSE":
                key,act,t,shown=row
                dora[key]={"act":act,"time":float(t),"pockets":shown=="true"}
            if stage=="POINT":
                key,i,*xyz=row
                points.setdefault(key,{})[int(i)]=list(map(float,xyz))
    assert len(dora)==len(points)==19
    locations=np.asarray(json.loads((out/"CONTROL_POINTS.json").read_bytes())["control_inputs"])
    y180=np.diag((-1,1,-1))
    imgs={}
    pose_hits={}
    for key,row in dora.items():
        w=native.world(clips[row["act"]],row["time"])
        expected=transform(locations,w[h]@hi)@y180
        observed=np.asarray([points[key][i] for i in range(1,4)])
        row["max_world_distance"]=float(np.max(np.linalg.norm(expected-observed,axis=1)))
        image=out/"frames"/(key+".png")
        row["png_sha256"]=hashlib.sha256(image.read_bytes()).hexdigest()
        imgs[key]=Image.open(image).convert("RGB")
        assert imgs[key].size==(1280,720)
        if row["pockets"]:
            problems,coverage=check_phase(row["act"],row["time"])
            pose_hits[key]={"crossings":problems,"covered_end_corners":coverage}
    comparisons={}
    for key in ("FRONT","REAR","SIDE","CROSS","REAR_ALT","OPEN"):
        old,new=key+"_OLD",key+"_FIT"
        assert dora[old]["time"]==dora[new]["time"]
        v=np.any(np.asarray(imgs[old])!=np.asarray(imgs[new]),axis=-1)
        y,x=np.where(v)
        comparisons[key]={"pixel_diff":len(x),"bbox":list(map(int,(x.min(),y.min(),x.max(),y.max()))) if len(x) else []}
    evidence={"dora_poses":dora,"max_measured_point_error":max(v["max_world_distance"] for v in dora.values()),
              "motion_at_actual_dora_times":pose_hits,"same_pose":comparisons,
              "Blockbench_vs_GLTF":texture_parity}
    (out/"NATIVE_RESULTS.json").write_text(json.dumps(evidence,indent=2)+"\n",encoding="UTF-8")
    print("Dora",comparisons,"point distance",evidence["max_measured_point_error"],flush=True)

    scan={}
    for act in clips:
        problematic=0
        minima={"front":4,"rear":4}
        intersections=Counter()
        for t in np.arange(481)/481:
            issues,cover=check_phase(act,float(t))
            problematic+=bool(issues)
            intersections.update(issues)
            for key,n in cover.items():
                minima[key]=min(minima[key],n)
        scan[act]={"checked":481,"phases_with_crossings":problematic,"accumulated_pairs":intersections,
                   "minimum_corners_covered":minima}
        print(act,scan[act],flush=True)
    (out/"MOTION_EXACT.json").write_text(json.dumps({"pocket_glb_sha256":hashlib.sha256((fixture/"waist-pockets.glb").read_bytes()).hexdigest(),
        "sash_pocket_shapes":dep_meta,"motion":scan},indent=2)+"\n",encoding="UTF-8")

if __name__=="__main__":
    check(*map(Path,sys.argv[1:]))
