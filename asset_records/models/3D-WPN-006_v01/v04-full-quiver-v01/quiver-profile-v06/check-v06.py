"""Check v06's actual native files, visible opening, and independent-arrow clearance."""
from collections import Counter
from pathlib import Path
import hashlib, json, math, runpy, sys
import numpy as np
from PIL import Image

R=Path("asset_records/models/3D-VMD-008_v01/runtime-attachment-v01")
F=Path("asset_records/models/3D-ENM-004_v01/appearance-v14-review/fit-coat-motion.py")
ARROWS=tuple(f"arrow_slot_{i}" for i in range(1,6))
BODY="quiver_body"

def verify(repo,base,stage,first,out):
    env=runpy.run_path(str(repo/F))
    pack=runpy.run_path(str(repo/R/"equipment-follow/build-equipment-follow.py"))["fixture"]
    tests=runpy.run_path(str(repo/R/"equipped-walk-v04/check-equipped-crossings.py"))
    tests["positive_control"]()
    own=runpy.run_path(str(Path(__file__).with_name("check-ribbon-seams.py")))["self_check"]
    def load(p):
        model=object.__new__(env["Model"])
        model.doc,model.data=pack.read_glb(p)
        model.nodes=model.doc["nodes"]
        model.ids={n["name"]:i for i,n in enumerate(model.nodes)}
        model.parents={j:i for i,n in enumerate(model.nodes) for j in n.get("children",[])}
        assert not model.doc.get("skins")
        return model
    old=load(base)
    new=load(stage/"new-worn-full.glb")
    loose=load(stage/"new-loose.glb")
    empty=load(stage/"new-empty.glb")
    assert len(new.doc["meshes"])==len(old.doc["meshes"])==122 and len(loose.doc["meshes"])==7
    assert all(n in loose.ids and n not in empty.ids for n in ARROWS)
    assert "quiver_body" in empty.ids and "linen_harness" in empty.ids
    assert loose.data==empty.data
    assert loose.doc["materials"]==empty.doc["materials"] and loose.doc["meshes"]==empty.doc["meshes"]

    def collect(m,idx):
        pieces=[]
        for p in m.doc["meshes"][m.nodes[idx]["mesh"]]["primitives"]:
            a=p["attributes"]
            pieces.append((m.acc(a["POSITION"]),m.acc(a["TEXCOORD_0"]),
                           m.acc(p["indices"]).astype(int).reshape(-1,3)))
        return pieces

    def transform(v,r):
        return v@r[:3,:3].T+r[:3,3]

    def sheet(m,n):
        i=m.ids[n]
        mat=m.world({},0)[i]
        return np.concatenate([np.c_[transform(v,mat),uv] for v,uv,_ in collect(m,i)])

    unchanged={}
    for name in (*ARROWS,"linen_harness","v05 continuous crossbody hemp","front sash pocket facing","rear sash pocket facing"):
        a,b=sheet(old,name),sheet(new,name)
        delta=np.max(np.abs(a[:,None]-b[None,:]),axis=-1)
        d=float(max(delta.min(axis=1).max(),delta.min(axis=0).max()))
        assert d<1e-6,(name,d)
        unchanged[name]=d
    curves={}
    for a,b in zip(old.doc["animations"],new.doc["animations"],strict=True):
        assert a["name"]==b["name"]
        name=a["name"]
        def expand(m,clip):
            d={}
            for c in clip["channels"]:
                t=c["target"]
                s=clip["samplers"][c["sampler"]]
                d[(m.nodes[t["node"]]["name"],t["path"])]=(s.get("interpolation","LINEAR"),
                      m.acc(s["input"]).tolist(),m.acc(s["output"]).tolist())
            return d
        assert expand(old,a)==expand(new,b),name
        curves[name]=new.curves(name)
    assert len(curves)==7

    i=loose.ids[BODY]
    v,uv,faces=collect(loose,i)[0]
    points=transform(v,loose.world({},0)[i])
    w,ix=np.unique(np.round(points,7),axis=0,return_inverse=True)
    edges=Counter((int(x),int(y)) for f in ix[faces] for x,y in zip(f,np.roll(f,-1)))
    assert all(n==edges[b,a]==1 for (a,b),n in edges.items())
    assert len(w)-len(edges)//2+len(faces)==2
    topology={"vertices":len(w),"edges":len(edges)//2,"triangles":len(faces)}
    self_hit=own(points[faces],tests["overlaps"])
    assert not self_hit["unintended_transverse_pairs"],self_hit
    select=points[:,1]*16>9.9
    top=w[w[:,1]*16>9.9]
    assert len(top)==16
    plan=np.column_stack((top[:,0],top[:,2],np.ones(len(top))))
    slope=np.linalg.lstsq(plan,top[:,1],rcond=None)[0]
    residual=float(np.max(np.abs(plan@slope-top[:,1])))
    angle=float(np.degrees(np.arctan(slope[1])))
    assert 8.12<angle<8.14 and residual<1e-6
    if not select.any():
        raise AssertionError("Mouth not available")

    def intersects_down_from(geom,x,z,start):
        a,b,c=np.moveaxis(geom,1,0)
        u=b-a;v=c-a
        dx=x-a[:,0];dz=z-a[:,2]
        det=u[:,0]*v[:,2]-v[:,0]*u[:,2]
        good=np.abs(det)>1e-10; d=np.where(good,det,1)
        p=(dx*v[:,2]-dz*v[:,0])/d
        q=(dz*u[:,0]-dx*u[:,2])/d
        h=a[:,1]+p*u[:,1]+q*v[:,1]
        inside=good&(p>=-1e-7)&(q>=-1e-7)&(p+q<=1+1e-7)&(h<start)
        return float(h[inside].max()) if np.any(inside) else None
    inner=points[faces]
    rays=[(-.03,-.025),(0,0),(.03,.022)]
    floor=[intersects_down_from(inner,x,z,.8) for x,z in rays]
    assert all(abs(y-.64/16)<1e-6 for y in floor)
    initial=Image.open(first/"TOP_EMPTY_NEW.png").convert("RGB")
    final=Image.open(out/"frames/TOP_EMPTY_NEW.png").convert("RGB")
    img=np.asarray(initial,dtype=np.int16)
    edited=np.asarray(final,dtype=np.int16)
    delta=np.abs(img-edited)
    yy,xx=np.where(delta.max(axis=2)>0)
    assert len(xx)>0
    liner={"inside_attachment_fixed_test_pixels":len(xx),"box_xyxy":list(map(int,(xx.min(),yy.min(),xx.max(),yy.max())))}
    same_pose={}
    phases={}
    frames={}
    for line in (out/"DORA_QUIVER.txt").read_text(encoding="utf-8-sig").splitlines():
        if "[QUIVER] " not in line:
            continue
        label,*data=line.split("[QUIVER] ",1)[1].split()
        if label=="POSE":
            key,act,t,style=data
            phases[key]={"clip":act,"time":float(t),"style":style}
        if label=="FRAME":
            key,t,size=data
            assert size=="1280x720"
            path=out/"frames"/(key+".png")
            frames[key]={"sha256":hashlib.sha256(path.read_bytes()).hexdigest(),"capture_time":float(t)}
    assert len(frames)==len(phases)==21 and frames.keys()==phases.keys()
    for key in ("OBJECT_FRONT","OBJECT_SIDE","OPEN","ACTOR_FRONT","ACTOR_REAR","WALK","CROSS","TURN"):
        a,b=key+"_OLD",key+"_NEW"
        assert phases[a]["clip"]==phases[b]["clip"] and phases[a]["time"]==phases[b]["time"]
        x,y=(np.asarray(Image.open(out/"frames"/(n+".png")).convert("RGB"),dtype=np.int16) for n in (a,b))
        diff=np.max(np.abs(x-y),axis=-1)
        py,px=np.where(diff>0)
        same_pose[key]={"pixels":len(px),"bbox":list(map(int,(px.min(),py.min(),px.max(),py.max()))) if len(px) else []}
    scene={"topology":topology,"self_intersections":self_hit,"actual_lip_angle_degrees":angle,
           "lip_fit_max_error":residual,"cavity_depth_rays_BB":[v*16 for v in floor],"lining_views":liner,
           "same_pose_differences":same_pose,"native_phases":phases,"frames":frames,
           "unchanged_gear_positions_and_UV":unchanged,"unchanged_clips":list(curves)}
    (out/"NATIVE_PROFILE_RESULTS.json").write_text(json.dumps(scene,indent=2)+"\n",encoding="UTF-8")
    print("native",topology,angle,np.round(np.array(floor)*16,5).tolist(),liner,flush=True)

    def node_branch(label):
        start=new.ids[label]
        def deep(i):
            return {i}.union(*(deep(k) for k in new.nodes[i].get("children",[])))
        return deep(start)
    bow=node_branch("C4 bow")
    ignore={new.ids["linen_harness"]}
    packed=[]
    for i,n in enumerate(new.nodes):
        if "mesh" not in n or i==new.ids[BODY] or i in ignore:
            continue
        for v,u,f in collect(new,i):
            packed.append((i,n["name"],v[f]))
    shell_node=new.ids[BODY]
    shell=np.concatenate([v[f] for v,u,f in collect(new,shell_node)])
    def crossed(clip,t):
        w=new.world(curves[clip],float(t))
        s=transform(shell,w[shell_node])
        lo,hi=s.min(axis=(0,1)),s.max(axis=(0,1))
        counts=Counter()
        for i,k,raw in packed:
            if i in bow and clip not in ("Idle","Walk"):
                continue
            q=transform(raw,w[i])
            if np.all((lo<=q.max(axis=(0,1))+1e-7)&(hi>=q.min(axis=(0,1))-1e-7)):
                hits,_=tests["overlaps"](s,q)
                if len(hits):
                    counts[k]+=len(hits)
        return counts
    status={}
    for clip in curves:
        pairs=Counter()
        phases_hit=[]
        for t in np.arange(481)/481:
            hit=crossed(clip,t)
            if hit:
                phases_hit.append(float(t))
                pairs.update(hit)
        status[clip]={"samples":481,"crossing_times":phases_hit,"pair_counts":pairs}
        print(clip,len(phases_hit),pairs,flush=True)
    exact={k:crossed(x["clip"],x["time"]) for k,x in phases.items()
           if k in ("ACTOR_FRONT_NEW","ACTOR_REAR_NEW","WALK_NEW","CROSS_NEW","TURN_NEW")}
    motion={"motion":status,"at_actual_new_frame_phases":exact,
            "native_body_sha256":hashlib.sha256((stage/"new-worn-full.glb").read_bytes()).hexdigest(),
            "intentional_existing_interface":"linen_harness meets the body at its two attachment regions. Separately compared against the old shell in PROFILE.json."}
    (out/"MOTION_NATIVE.json").write_text(json.dumps(motion,indent=2)+"\n",encoding="UTF-8")

if __name__=="__main__":
    verify(*map(Path,sys.argv[1:]))
