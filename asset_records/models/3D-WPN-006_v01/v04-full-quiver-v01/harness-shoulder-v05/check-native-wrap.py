"""Check the final native ribbon's topology, garment clearance, and exact motion intervals."""
from collections import Counter
from pathlib import Path
import hashlib,json,runpy,sys
import numpy as np
from PIL import Image

R=Path("asset_records/models/3D-VMD-008_v01/runtime-attachment-v01")
F=Path("asset_records/models/3D-ENM-004_v01/appearance-v14-review/fit-coat-motion.py")
P=Path("asset_records/models/3D-WPN-006_v01/v04-full-quiver-v01")
NEW="v05 continuous crossbody hemp"
OLD=("hemp shoulder bridge 5-6","hemp shoulder bridge 6-0")
WAIST=("front sash pocket fold","front sash pocket facing","rear sash pocket fold","rear sash pocket facing")

def verify(repo,baseline,stage,out):
    model=runpy.run_path(str(repo/F))
    pack=runpy.run_path(str(repo/R/"equipment-follow/build-equipment-follow.py"))["fixture"]
    cross=runpy.run_path(str(repo/R/"equipped-walk-v04/check-equipped-crossings.py"))
    cross["positive_control"]()
    def asset(path):
        m=object.__new__(model["Model"])
        m.doc,m.data=pack.read_glb(path)
        m.nodes=m.doc["nodes"]
        m.ids={n["name"]:i for i,n in enumerate(m.nodes)}
        m.parents={c:i for i,n in enumerate(m.nodes) for c in n.get("children",[])}
        assert not m.doc.get("skins")
        return m
    old=asset(baseline)
    new=asset(stage/"v05-full.glb")
    assert len(old.doc["meshes"])==125 and len(new.doc["meshes"])==122
    modes=[x["name"] for x in old.doc["animations"]]
    assert modes==[x["name"] for x in new.doc["animations"]] and len(modes)==7

    def transform(v,M):
        return v@M[:3,:3].T+M[:3,3]
    def primitive(m,i):
        n=m.nodes[i]
        result=[]
        for p in m.doc["meshes"][n["mesh"]]["primitives"]:
            a=p["attributes"]
            v=m.acc(a["POSITION"])
            u=m.acc(a["TEXCOORD_0"])
            face=m.acc(p["indices"]).astype(int).reshape(-1,3)
            result.append((v,u,face))
        return result

    def identity(target,key):
        i=target.ids[key]
        vs=[]
        for v,u,f in primitive(target,i):
            p=transform(v,target.world({},0)[i])
            vs.append(np.c_[p,u])
        return np.concatenate(vs)

    unchanged={}
    for name in (*WAIST,"cross linen collar","short linen collar","quiver_body","arrow_slot_3"):
        a=identity(old,name)
        b=identity(new,name)
        d=np.max(np.abs(a[:,None]-b[None,:]),axis=2)
        unchanged[name]=float(max(d.min(axis=0).max(),d.min(axis=1).max()))
        assert unchanged[name]<1e-6,name

    node=new.ids[NEW]
    assert new.nodes[new.parents[new.parents[node]]]["name"]=="Chest"
    rv,ru,tri=primitive(new,node)[0]
    actual=transform(rv,new.world({},0)[node])
    u_native=json.loads((out/"BLOCKBENCH_NATIVE.json").read_bytes())
    uv=np.array(u_native["uv"]).reshape(-1,2)*np.array((1,-1))+np.array((0,1))
    nativexyz=np.array(u_native["positions"])/16
    distance=np.max(np.abs(actual[:,None]-nativexyz[None,:]),axis=2)
    uv_error=np.max(np.abs(ru[:,None]-uv[None,:]),axis=2)
    proof_uv=float(np.min(np.where(distance<2e-6,uv_error,100),axis=1).max())
    proof_xyz=float(max(distance.min(axis=0).max(),distance.min(axis=1).max()))
    assert proof_uv<1e-6 and proof_xyz<2e-6
    weld,lookup=np.unique(np.round(actual,7),axis=0,return_inverse=True)
    topology=lookup[tri]
    directed=Counter((int(a),int(b)) for f in topology for a,b in zip(f,np.roll(f,-1)))
    assert all(n==directed[b,a]==1 for (a,b),n in directed.items())
    assert len(weld)-len(directed)//2+len(tri)==2
    geometry=actual[tri]
    self_check=runpy.run_path(str(Path(__file__).with_name("check-ribbon-seams.py")))["self_check"]
    own=self_check(geometry,cross["overlaps"])
    assert not own["unintended_transverse_pairs"],own

    # Compare the strap's inner surface to the same raised shoulder drape, only over its supported span.
    def y_cross(tris,x,z):
        a,bb,c=np.moveaxis(tris,1,0)
        u=bb-a;v=c-a
        d=u[:,0]*v[:,2]-v[:,0]*u[:,2]
        ok=np.abs(d)>1e-11
        div=np.where(ok,d,1)
        q=(x-a[:,0]);r=(z-a[:,2])
        k=(q*v[:,2]-r*v[:,0])/div
        l=(r*u[:,0]-q*u[:,2])/div
        y=a[:,1]+k*u[:,1]+l*v[:,1]
        return y[ok&(k>=-1e-6)&(l>=-1e-6)&(k+l<=1+1e-6)]
    old_rest=old.world({},0)
    prev=[]
    for name in OLD:
        i=old.ids[name]
        for v,_,f in primitive(old,i):
            prev.extend(transform(v,old_rest[i])[f])
    before=np.asarray(prev)
    c0=json.loads((out/"FITTED_ROUTE.json").read_bytes())["center_sections"]
    settings=json.loads((repo/P/"harness-layers-v03/SHOULDER.json").read_bytes())
    xp=[settings["front"][0],settings["selected_crest"],settings["rear"][1]]
    folds=[]
    for z in np.linspace(-.087,.089,21):
        x1=np.interp(z,[p[2] for p in xp],[p[0] for p in xp])
        x2=np.interp(z,[p[2] for p in c0],[p[0] for p in c0])
        a=y_cross(before,x1,z)
        b=y_cross(geometry,x2,z)
        assert len(a) and len(b)
        folds.append({"z":float(z),"old_clearance":float(a.min()-1.466875),"new_clearance":float(b.min()-1.466875)})
    assert all(a["new_clearance"]>=-2e-6 for a in folds)
    original_ends=[identity(old,"front diagonal hemp strap 0-1")[:,:3],
                   identity(old,"back diagonal hemp strap 4-5")[:,:3]]
    reconstruction=[]
    for k,label in enumerate(("front","rear")):
        guess=np.asarray(c0[0 if k==0 else -1])
        q=np.unique(np.round(original_ends[k],7),axis=0)
        endpoint=q[np.argsort(np.linalg.norm(q-guess,axis=1))[:4]]
        err=np.max(np.min(np.linalg.norm(endpoint[:,None]-weld[None,:],axis=2),axis=1))
        assert err<2e-6
        reconstruction.append(float(err))

    def descendants(i):
        return {i}.union(*(descendants(c) for c in new.nodes[i].get("children",[])))
    armed=descendants(new.ids["C4 bow"])
    sources=[]
    for i,n in enumerate(new.nodes):
        if "mesh" not in n or i==node:
            continue
        for v,u,f in primitive(new,i):
            sources.append((i,n["name"],v[f]))
    clips={name:new.curves(name) for name in modes}

    def solve(act,t):
        w=new.world(clips[act],float(t))
        pocket=transform(rv[tri],w[node])
        lo,hi=pocket.min(axis=(0,1)),pocket.max(axis=(0,1))
        problems=Counter()
        for i,key,p in sources:
            if i in armed and act not in ("Idle","Walk"):
                continue
            other=transform(p,w[i])
            if np.all((other.min(axis=(0,1))<=hi+1e-7)&(other.max(axis=(0,1))>=lo-1e-7)):
                hits,_=cross["overlaps"](pocket,other)
                if len(hits):
                    problems[key]+=len(hits)
        return problems

    poses={}
    frames={}
    version=None
    for line in (out/"DORA_SHOULDER.txt").read_text(encoding="utf-8-sig").splitlines():
        if "[SHOULDER] " not in line:
            continue
        kind,*parts=line.split("[SHOULDER] ",1)[1].split()
        if kind=="VERSION":
            version=parts[0]
        if kind=="POSE":
            label,act,t,mode=parts
            poses[label]={"clip":act,"time":float(t),"mode":mode}
        if kind=="FRAME":
            label,clock,size=parts
            assert size=="1280x720"
            file=out/"frames"/(label+".png")
            frames[label]={"sha256":hashlib.sha256(file.read_bytes()).hexdigest(),"capture_time":float(clock)}
    assert version and len(poses)==18 and frames.keys()==poses.keys()
    comparisons={}
    for angle in ("FRONT","LEFT","REAR","TOP","WALK","RAISE","CROSS","TURN"):
        a,b=angle+"_OLD",angle+"_NEW"
        assert poses[a]["clip"]==poses[b]["clip"] and poses[a]["time"]==poses[b]["time"]
        alpha,beta=(np.asarray(Image.open(out/"frames"/(n+".png")).convert("RGB"),np.int16) for n in (a,b))
        diff=np.abs(beta-alpha).max(axis=2)
        y,x=np.where(diff>0)
        comparisons[angle]={"diff_pixels":len(x),"bounds":list(map(int,(x.min(),y.min(),x.max(),y.max()))) if len(x) else []}
    motion_native={key:solve(v["clip"],v["time"]) for key,v in poses.items() if key.endswith("_NEW")}
    final={"engine":version,"same_pose_comparison":comparisons,"actual_frame_new_crossings":motion_native,
           "poses":poses,"frames":frames,"max_blockbench_position_delta":proof_xyz,
           "max_blockbench_uv_delta":proof_uv,"unaltered_named_pieces_max_delta":unchanged,
           "watertight_topology":{"vertices":len(weld),"edges":len(directed)//2,"triangles":len(tri)},
           "self_intersections":own,
           "waist_endpoint_max_delta":reconstruction,"under_crest_vertical_clearance":folds}
    (out/"NATIVE_RESULTS.json").write_text(json.dumps(final,indent=2)+"\n",encoding="UTF-8")
    print("clearance median",np.median([r["old_clearance"] for r in folds]),np.median([r["new_clearance"] for r in folds]),flush=True)
    print("native crossings",motion_native,flush=True)
    scans={}
    for clip in modes:
        hits=Counter()
        affected=[]
        for t in np.arange(481)/481:
            errors=solve(clip,t)
            if errors:
                affected.append(round(float(t),9))
                hits.update(errors)
        scans[clip]={"samples":481,"problem_phases":affected,"triangle_intersections":hits}
        print(clip,len(affected),hits,flush=True)
    key_hash=hashlib.sha256((stage/"v05-full.glb").read_bytes()).hexdigest()
    (out/"MOTION_EXACT.json").write_text(json.dumps({"native_GLTF_sha256":key_hash,"motion":scans},indent=2)+"\n",encoding="UTF-8")

if __name__=="__main__":
    verify(*map(Path,sys.argv[1:]))
