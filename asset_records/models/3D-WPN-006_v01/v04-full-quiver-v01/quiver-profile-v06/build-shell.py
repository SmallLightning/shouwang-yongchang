"""Build a bevelled, hollow quiver shell against the measured WPN-006 v05 envelope."""
from pathlib import Path
from collections import Counter
from itertools import product
import hashlib,json,runpy,sys
import numpy as np

P=Path("asset_records/models/3D-WPN-006_v01/v04-full-quiver-v01")
SHIFT=.355
SCALE=16
MOUTH_LOW=9.93
MOUTH_HIGH=10.27
Z_MOUTH=1.19
SLOPE=(MOUTH_HIGH-MOUTH_LOW)/(2*Z_MOUTH)
PILLAR=(MOUTH_LOW+MOUTH_HIGH)/2
SIDE_A=(1,1,7,7)
SIDE_B=(49,1,55,7)
SIDE_EDGE=(97,1,103,7)
RIM=(65,9,71,15)
RIM_EDGE=(113,9,119,15)
INSIDE=(17,9,23,15)

def corners(y,x,z,c,tilt=False,left_limit=None):
    c=min(c,x*.4,z*.4)
    positions=((-x+c,-z),(x-c,-z),(x,-z+c),(x,z-c),
               (x-c,z),(-x+c,z),(-x,z-c),(-x,-z+c))
    def narrowed(a):
        return a*left_limit/x if left_limit is not None and a<0 else a
    return np.array([(narrowed(a)/SCALE,(y+(SLOPE*b if tilt else 0))/SCALE-SHIFT,b/SCALE) for a,b in positions])

def make(lip_bevel,heel_bevel):
    specs=[
        (0,1.27,.86,heel_bevel),
        (.34,1.27,.87,heel_bevel),
        (.62,1.27,.91,heel_bevel),
        (.92,1.34,.94,heel_bevel),
        (2.60,1.34,.94,heel_bevel),
        (2.66,1.40,1.0,heel_bevel),
        (4.63,1.40,1.0,heel_bevel),
        (4.69,1.45,1.05,heel_bevel),
        (6.78,1.45,1.05,heel_bevel+.02),
        (6.84,1.52,1.11,heel_bevel+.02),
        (8.94,1.52,1.11,heel_bevel+.04),
        (9.06,1.59,1.19,lip_bevel),
    ]
    outer=[corners(*p) for p in specs]
    outer.extend((corners(9.56,1.59,1.19,lip_bevel,True),
                  corners(PILLAR,1.56,1.19,lip_bevel,True)))
    inside=[corners(.64,1.11,.71,.10),
            corners(2.6,1.11,.71,.10),
            corners(4.63,1.17,.77,.11),
            corners(6.78,1.22,.82,.11),
            corners(8.56,1.285,.873,.12,left_limit=1.205),
            corners(9.29,1.29,.88,.12,left_limit=1.205),
            corners(9.54,1.28,.88,.12),
            corners(PILLAR,1.28,.88,max(.065,lip_bevel-.06),True)]
    faces=[]
    def edge(i):
        return SIDE_EDGE if i%2 or i in (2,6) else (SIDE_A if i==0 else SIDE_B)

    for i,(a,b) in enumerate(zip(outer,outer[1:])):
        for j in range(8):
            k=(j+1)%8
            tex=edge(j)
            if i==len(outer)-2:
                tex=RIM_EDGE if j%2 else RIM
            elif i in (0,1,2,4,6,8,10):
                tex=SIDE_EDGE
            faces.append(("outer",np.array((a[j],b[j],b[k],a[k])),tex))
    for i,(a,b) in enumerate(zip(inside,inside[1:])):
        for j in range(8):
            k=(j+1)%8
            tex=SIDE_EDGE if i==len(inside)-2 else INSIDE
            faces.append(("inside",np.array((a[j],a[k],b[k],b[j])),tex))
    a,b=outer[-1],inside[-1]
    for j in range(8):
        k=(j+1)%8
        faces.append(("open lip",np.array((a[j],b[j],b[k],a[k])),RIM))
    a,b=outer[0],inside[0]
    for j in range(8):
        k=(j+1)%8
        faces.append(("underside",np.asarray((a.mean(axis=0),a[j],a[k])),SIDE_EDGE))
        faces.append(("cavity floor",np.asarray((b.mean(axis=0),b[k],b[j])),INSIDE))
    return faces,outer,inside

def triangulate(faces):
    return np.concatenate([p[np.array([[0,1,2],[0,2,3]])] if len(p)==4 else p[None] for _,p,_ in faces])

def render(repo,fixture,out):
    helpers=runpy.run_path(str(repo/P/"check-full-quiver.py"))
    trial=helpers["Trial"](repo,fixture)
    api=trial.rig["fixture"]
    original_path=repo/"asset_records/models/3D-WPN-006_v01/quiver-wear-motion-v01/wear-quiver.glb"
    old,old_data=api.read_glb(original_path)
    material=next(old["meshes"][n["mesh"]]["primitives"][0]["material"] for n in old["nodes"] if n["name"]=="quiver_body")
    old_tri=trial.quiver[trial.groups=="quiver_body"]
    strap=trial.quiver[trial.groups=="linen_harness"]
    slots={f"arrow_slot_{n}":trial.quiver[trial.groups==f"arrow_slot_{n}"] for n in range(1,6)}
    def probe(tri):
        fit={}
        for key,part in slots.items():
            fit[key]=len(trial.cross(tri,part))
        q=trial.cross(tri,strap)
        pairs=Counter()
        if len(q):
            vy=tri[q[:,0],:,1].mean(axis=1)
            for mid in vy:
                side="mouth" if mid>.16 else ("heel" if mid<-.18 else "mid-body")
                pairs[side]+=1
        return fit,dict(pairs)
    baseline=probe(old_tri)
    print("Source contacts",baseline,flush=True)
    choices=[]
    for lip,base in product((.13,.17,.20,.24),(.095,.13,.16)):
        faces,o,i=make(lip,base)
        own=triangulate(faces)
        hits=probe(own)
        bad=sum(hits[0].values())>sum(baseline[0].values()) or any(
               hits[0].get(slot,0)>baseline[0].get(slot,0) for slot in slots)
        new_mid=hits[1].get("mid-body",0)>baseline[1].get("mid-body",0)
        choices.append({"lip_BB":lip,"heel_BB":base,"arrows":hits[0],"harness_pairs":hits[1],
                        "passes":not bad and not new_mid})
    approved=[c for c in choices if c["passes"]]
    assert approved,choices
    selected=min(approved,key=lambda c:(abs(c["lip_BB"]-.20),abs(c["heel_BB"]-.13)))
    faces,o,i=make(selected["lip_BB"],selected["heel_BB"])
    tex_idx=old["materials"][material]["pbrMetallicRoughness"]["baseColorTexture"]["index"]
    source_index=old["textures"][tex_idx]["source"]
    sampler_index=old["textures"][tex_idx]["sampler"]
    v=old["bufferViews"][old["images"][source_index]["bufferView"]]
    start=v.get("byteOffset",0)
    png=old_data[start:start+v["byteLength"]]
    from PIL import Image
    from io import BytesIO
    atlas_size=np.array(Image.open(BytesIO(png)).size)
    mat=json.loads(json.dumps(old["materials"][material]))
    mat["pbrMetallicRoughness"]["baseColorTexture"]["index"]=0
    d={"asset":{"version":"2.0","generator":"Yongchang WPN-006 v06 profile fitting"},"scene":0,
       "scenes":[{"nodes":[0]}],"nodes":[{"name":"quiver_body","mesh":0}],
       "meshes":[],"buffers":[{}],"bufferViews":[{"buffer":0,"byteLength":len(png)}],"accessors":[],
       "materials":[mat],"samplers":[old["samplers"][sampler_index]],"textures":[{"sampler":0,"source":0}],
       "images":[{"bufferView":0,"mimeType":"image/png"}]}
    raw=bytearray(png);raw.extend(bytes(-len(raw)%4))
    verts=[];tex=[];norm=[];idx=[]; roles=[]
    for role,p,atlas_box in faces:
        face_points=len(p)
        base=len(verts)
        u0,v0,u1,v1=atlas_box
        uv=np.array([[u0,v1],[u0,v0],[u1,v0],[u1,v1]])/atlas_size
        n=np.cross(p[1]-p[0],p[2]-p[0])
        n/=np.linalg.norm(n)
        verts.extend(p.tolist());tex.extend(uv[:face_points].tolist());norm.extend([n.tolist()]*face_points)
        idx.extend([[base+k] for k in ((0,1,2,0,2,3) if face_points==4 else (0,1,2))])
        roles.append(role)
    ac={
        "POSITION":api.append_accessor(d,raw,verts,"f","VEC3",5126,34962,True),
        "NORMAL":api.append_accessor(d,raw,norm,"f","VEC3",5126,34962),
        "TEXCOORD_0":api.append_accessor(d,raw,tex,"f","VEC2",5126,34962),
    }
    ix=api.append_accessor(d,raw,idx,"H","SCALAR",5123,34963)
    d["meshes"]=[{"primitives":[{"attributes":ac,"indices":ix,"material":0}]}]
    path=out/"v06-quiver-shell.glb"
    api.write_glb(d,raw,path)
    stats={"selected":selected,"choices":choices,"source_arrows_and_harness":baseline,
           "body_material_atlas_sha256":hashlib.sha256(png).hexdigest(),
           "lip_tilt_degrees":float(np.degrees(np.arctan(SLOPE))),
           "lip_low_BB":MOUTH_LOW,"lip_high_BB":MOUTH_HIGH,
           "minimum_internal_depth_BB":float((i[-1][:,1].min()-i[0][0,1])*SCALE),
           "face_groups":dict(Counter(roles)),
           "mesh_sha256":hashlib.sha256(path.read_bytes()).hexdigest(),
           "quiver_offset_from_v05":[-.065,.095,.275],"body_axis":"unworn local +Y",
           "liner_repair":{"interval_BB":[8.56,9.29],"left_wall_BB":-1.205,
                "purpose":"Cover the two older linen anchor vertices extending into the visible upper cavity."}}
    (out/"PROFILE.json").write_text(json.dumps(stats,indent=2)+"\n",encoding="UTF-8")
    print("selected",selected,"tilt",stats["lip_tilt_degrees"],"min depth",stats["minimum_internal_depth_BB"],flush=True)

if __name__=="__main__":
    render(*map(Path,sys.argv[1:]))
