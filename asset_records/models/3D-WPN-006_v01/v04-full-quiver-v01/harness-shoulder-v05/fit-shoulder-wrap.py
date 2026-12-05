from pathlib import Path
from itertools import product
import json,sys,runpy
import numpy as np

RIG=Path("asset_records/models/3D-VMD-008_v01/runtime-attachment-v01/equipment-follow/build-equipment-follow.py")
FIT=Path("asset_records/models/3D-ENM-004_v01/appearance-v14-review/fit-coat-motion.py")
P=Path("asset_records/models/3D-WPN-006_v01/v04-full-quiver-v01")

def unit(v):
    return v/np.linalg.norm(v)

def create(repo,source,strip,out):
    orchestrate=runpy.run_path(str(repo/RIG))
    pack=orchestrate["fixture"]
    fit=runpy.run_path(str(repo/FIT))
    cross=runpy.run_path(str(repo/RIG.parent.parent/"equipped-walk-v04/check-equipped-crossings.py"))
    cross["positive_control"]()
    native=object.__new__(fit["Model"])
    native.doc,native.data=pack.read_glb(source)
    native.nodes=native.doc["nodes"]
    native.parents={c:i for i,n in enumerate(native.nodes) for c in n.get("children",[])}
    native.ids={n["name"]:i for i,n in enumerate(native.nodes)}
    c=native.ids["Chest"]
    rest=native.world({},0)
    crest_meta=json.loads((repo/P/"harness-layers-v03/SHOULDER.json").read_bytes())
    legacy,data=pack.read_glb(strip)
    def read(n):
        node=next(v for v in legacy["nodes"] if v["name"]==n)
        g=legacy["meshes"][node["mesh"]]["primitives"][0]
        p=fit["accessor"](legacy,data,g["attributes"]["POSITION"])
        uv=fit["accessor"](legacy,data,g["attributes"]["TEXCOORD_0"])
        faces=fit["accessor"](legacy,data,g["indices"]).astype(int).reshape(-1,6)
        return p,uv,faces
    old_front=read("front diagonal hemp strap 0-1")
    old_back=read("back diagonal hemp strap 4-5")

    def cap(p,d,outward):
        distinct=np.unique(np.round(p,8),axis=0)
        assert len(distinct)==8
        v=distinct@d
        near=distinct[np.argsort(v)[:4]]
        far=distinct[np.argsort(v)[-4:]]
        outward=unit(outward-np.dot(outward,d)*d)
        across=np.cross(outward,d)
        assert across[0]>.5
        def order(z):
            d0=z-np.mean(z,axis=0)
            return np.asarray([z[np.argmax((d0@across)*u+(d0@outward)*v)] for u,v in ((-1,-1),(1,-1),(1,1),(-1,1))])
        return order(near),order(far)

    def uv_lookup(raw,A,B):
        p,uv,faces=raw
        sides=[]
        for i in range(4):
            j=(i+1)%4
            points=np.asarray((A[i],A[j],B[j],B[i]))
            chosen=None
            for face in faces:
                nums=np.unique(face)
                d=np.linalg.norm(points[:,None]-p[nums][None,:],axis=2)
                if float(np.max(d.min(axis=1)))<1e-6:
                    chosen=uv[nums[d.argmin(axis=1)]]
                    break
            assert chosen is not None
            sides.append(chosen)
        return sides

    fup,flo=np.asarray(crest_meta["front"])
    blo,bup=np.asarray(crest_meta["rear"])
    fdir=unit(fup-flo)
    bdir=unit(blo-bup)
    fa,fb=cap(old_front[0],fdir,np.asarray((0,0,-1)))
    ba,bb=cap(old_back[0],bdir,np.asarray((0,0,1)))
    uf,ub=uv_lookup(old_front,fa,fb),uv_lookup(old_back,ba,bb)
    def atheight(a,b,y):
        t=(y-a.mean(axis=0)[1])/(b.mean(axis=0)[1]-a.mean(axis=0)[1])
        return a+(b-a)*t,float(t)
    fcut,tf=atheight(fa,fb,1.391)
    bcut,tb=atheight(ba,bb,1.382)
    start,end=fcut.mean(axis=0),bcut.mean(axis=0)

    def sliceUv(coords,t0,t1):
        uv0,uv1,uv2,uv3=coords
        return np.array([uv0+(uv3-uv0)*t0,uv1+(uv2-uv1)*t0,uv1+(uv2-uv1)*t1,uv0+(uv3-uv0)*t1])

    def tube(points,width):
        nodes=np.array([start,*points,end])
        ring=[fa,fcut]
        for i,mid in enumerate(nodes[1:-1],1):
            direction=unit(unit(mid-nodes[i-1])+unit(nodes[i+1]-mid))
            span=unit(np.asarray([1.,0,0])-direction[0]*direction)
            orient=np.cross(direction,span)
            a=span*width*.5
            b=orient*.0045
            ring.append(np.array((mid-a-b,mid+a-b,mid+a+b,mid-a+b)))
        ring.extend((bcut,bb))
        return np.asarray(ring)

    def quads(ring):
        faces=[]
        for i in range(len(ring)-1):
            a,b=ring[i:i+2]
            for j in range(4):
                k=(j+1)%4
                raw=np.asarray([a[j],a[k],b[k],b[j]])
                ctr=(a.mean(axis=0)+b.mean(axis=0))*.5
                orient=np.cross(raw[1]-raw[0],raw[2]-raw[0])
                inward=np.dot(orient,raw.mean(axis=0)-ctr)
                if i==0: uv=sliceUv(uf[j],0,tf)
                elif i==len(ring)-2: uv=sliceUv(ub[j],tb,1)
                else: uv=(uf if i<len(ring)/2 else ub)[j]
                if inward<0:
                    raw=raw[[0,3,2,1]]
                    uv=uv[[0,3,2,1]]
                faces.append((raw,uv))
        for i,j in ((0,1),(-1,-2)):
            p=ring[i]
            uv=uf[0] if i==0 else ub[0]
            out=ring[i].mean(axis=0)-ring[j].mean(axis=0)
            if np.dot(np.cross(p[1]-p[0],p[2]-p[0]),out)<0:
                p=p[[0,3,2,1]]
                uv=uv[[0,3,2,1]]
            # End caps sit below the existing waist receiver facings.
            faces.append((p,uv))
        return faces

    def triangulate(faces):
        return np.concatenate([p[[[0,1,2],[0,2,3]]] for p,_ in faces])

    branches={}
    def branch(name):
        i=native.ids[name]
        def walk(key):
            return {key}.union(*(walk(ch) for ch in native.nodes[key].get("children",[])))
        return walk(i)
    for k,name in (("existing_harness","V03 cross-body hemp"),("quiver","Five-arrow quiver"),("bow","C4 bow")):
        branches[k]=branch(name)
    asset_rows=[]
    for i,n in enumerate(native.nodes):
        if "mesh" not in n:
            continue
        role=next((k for k,v in branches.items() if i in v),"body")
        if role=="existing_harness":
            continue
        for p in native.doc["meshes"][n["mesh"]]["primitives"]:
            v=native.acc(p["attributes"]["POSITION"])
            ix=native.acc(p["indices"]).astype(int).reshape(-1,3)
            asset_rows.append((i,role,n["name"],v[ix]))
    curves={x["name"]:native.curves(x["name"]) for x in native.doc["animations"]}
    def samples(times):
        rows=[]
        for name,a in curves.items():
            for t in times:
                w=native.world(a,float(t))
                chest_space=rest[c]@np.linalg.inv(w[c])
                triangles=[]
                names=[]
                for i,role,label,local in asset_rows:
                    if role=="bow" and name not in ("Idle","Walk"):
                        continue
                    m=chest_space@w[i]
                    tri=local@m[:3,:3].T+m[:3,3]
                    # Entire candidate is between knees and collar and inside the left half of the chest.
                    select=(tri[:,:,1].max(axis=1)>=.975)&(tri[:,:,1].min(axis=1)<=1.52)
                    if np.any(select):
                        triangles.extend(tri[select])
                        names.extend([role+"/"+label]*int(select.sum()))
                r=np.asarray(triangles)
                rows.append((name,float(t),r,r.min(axis=1),r.max(axis=1),np.asarray(names)))
        return rows
    stage=samples(sorted(set(np.arange(19)/19)|{.16,.195426,.23333375,.26534319,.4,.804574,.85}))
    def issues(tris,frames,early=False):
        lo,hi=tris.min(axis=(0,1)),tris.max(axis=(0,1))
        result=[]
        for act,t,bounds,lower,upper,names in frames:
            chosen=np.all((lower<=hi+1e-7)&(upper>=lo-1e-7),axis=1)
            if chosen.any():
                collisions,_=cross["overlaps"](tris,bounds[chosen])
                if len(collisions):
                    labels=names[chosen][collisions[:,1]]
                    result.append((act,t,np.unique(labels).tolist(),len(collisions)))
                    if early:
                        break
        return result

    pool=[]
    for x,dy0,dy1,dz,w in product((-.174,-.168,-.162),(0,.003,.006),(0,.005),(-.004,0,.004),(.038,.044)):
        pts=[
            (-.116,1.416+dy0,-.166),
            (-.137,1.439+dy0,-.170),
            (-.153,1.452+dy0,-.165),
            (x,1.468+dy0,-.137),
            (x,1.471+dy0,-.112),
            (x,1.472+dy0,-.088),
            (x,1.472+dy1,.098),
            (x,1.471+dy1,.108+dz),
            (x,1.440+dy1,.127+dz),
            (-.137,1.411,.143),
        ]
        m=tube(pts,w)
        mesh=quads(m)
        found=issues(triangulate(mesh),stage,True)
        if not found:
            length=float(np.linalg.norm(np.diff(m.mean(axis=1),axis=0),axis=1).sum())
            front_nodes=np.asarray([start,*pts[:5]])[:,:2]
            directions=np.diff(front_nodes,axis=0)
            directions/=np.linalg.norm(directions,axis=1,keepdims=True)
            variance=float(np.sum(np.linalg.norm(np.diff(directions,axis=0),axis=1)**2))
            score=(dy0+dy1+abs(dz)*.3+(.044-w)*.10+abs(x+.167)*.25+.001*variance,length)
            pool.append((score,pts,w,m,mesh))
    print("Route options with zero coarse crossings",len(pool),flush=True)
    if not pool:
        raise RuntimeError("No fit in fixed shoulder candidate range")
    dense=samples(np.arange(121)/121)
    chosen=None
    for _,pts,w,m,mesh in sorted(pool,key=lambda x:x[0]):
        if not issues(triangulate(mesh),dense,True):
            chosen=pts,w,m,mesh
            break
    assert chosen is not None,"No route passes 121 phases in all animations"
    pts,w,m,mesh=chosen
    # Save a single watertight editable ribbon with the original atlas.
    doc={"asset":{"version":"2.0","generator":"Yongchang v05 continuous hemp route"},"scene":0,
         "scenes":[{"nodes":[0]}],"nodes":[{"name":"v05 continuous crossbody hemp","mesh":0}],
         "meshes":[],"buffers":[{}],"bufferViews":[],"accessors":[],
         "materials":legacy["materials"],"samplers":legacy["samplers"],"textures":legacy["textures"],
         "images":[]}
    picture=legacy["images"][0]
    v=legacy["bufferViews"][picture["bufferView"]]
    offset=v.get("byteOffset",0)
    raw=bytearray(data[offset:offset+v["byteLength"]])
    raw.extend(bytes(-len(raw)%4))
    doc["bufferViews"].append({"buffer":0,"byteLength":v["byteLength"]})
    doc["images"].append({"bufferView":0,"mimeType":picture["mimeType"]})
    all_p=np.concatenate([p for p,_ in mesh])
    all_uv=np.concatenate([uv for _,uv in mesh])
    normals=[]
    for p,_ in mesh:
        n1=unit(np.cross(p[1]-p[0],p[2]-p[0]))
        n2=unit(np.cross(p[2]-p[0],p[3]-p[0]))
        middle=unit(n1+n2)
        normals.extend((middle,n1,middle,n2))
    indices=(np.arange(len(mesh))[:,None]*4+np.array([0,1,2,0,2,3])).reshape(-1,1)
    ac={
        "POSITION":pack.append_accessor(doc,raw,all_p.tolist(),"f","VEC3",5126,34962,True),
        "NORMAL":pack.append_accessor(doc,raw,np.asarray(normals).tolist(),"f","VEC3",5126,34962),
        "TEXCOORD_0":pack.append_accessor(doc,raw,all_uv.tolist(),"f","VEC2",5126,34962)
    }
    idx=pack.append_accessor(doc,raw,indices.tolist(),"H","SCALAR",5123,34963)
    doc["meshes"].append({"primitives":[{"attributes":ac,"indices":idx,"material":0}]})
    pack.write_glb(doc,raw,out/"shoulder-wrap-v05.glb")
    (out/"FITTED_ROUTE.json").write_text(json.dumps({"center_sections":m.mean(axis=1).tolist(),"stations":pts,"width":w,
           "woven_atlas_preserved":True,"facing_thickness":.009,"retained_lower_section_cut_y":{"front":1.391,"rear":1.382},
           "number_of_quads":len(mesh),"kept_waist_endpoints":True,"coarse_passing_options":len(pool),
           "number_of_clips":len(curves),"fit_phases_per_clip":121},indent=2)+"\n",encoding="UTF-8")
    print("Selected route",pts,w,len(mesh),flush=True)


if __name__=="__main__":
    create(*map(Path,sys.argv[1:]))
