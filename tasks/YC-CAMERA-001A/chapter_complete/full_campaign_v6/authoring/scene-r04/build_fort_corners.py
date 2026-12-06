"""Replace the four solid fort corner platforms while retaining the wall and gate assemblies."""
import argparse
from collections import Counter
from copy import deepcopy
import json
from pathlib import Path
import re

from build_props import Asset, finish, maps, np, surface, write_bbmodel
from build_road_props import pack_charts
from build_roof_flues import export_white
from build_curtain_masonry import accessor, keep_primitive
from build_water_gate_junctions import compact_static_mesh

KEY="fort-corner"
DETAIL=Path("stages/fort.glb")
OVERVIEW=Path("scene_new/fort-overview.glb")
MODEL=Path("scene_new/props_r04/fort-corner-preview.glb")
GAME=Path(__file__).resolve().parents[2]
surface.MATERIALS.update({
    "corner-ashlar":((144,138,123),.90,"stone"),
    "corner-ashlar-cool":((132,132,122),.92,"stone"),
    "corner-quoin":((149,143,130),.92,"stone"),
    "corner-foundation":((123,121,110),.95,"stone"),
    "corner-joint":((102,99,89),.96,"stone"),
    "corner-drip":((114,116,109),.89,"stone"),
    "corner-coping":((138,137,128),.88,"stone"),
    "corner-paving":((134,132,122),.91,"stone"),
})


def ring(x0,x1,z0,z1,y,cut):
    if cut==0:
        return [(x0,y,z0),(x0,y,z1),(x1,y,z1),(x1,y,z0)]
    return [(x0+cut,y,z0),(x0,y,z0+cut),(x0,y,z1-cut),(x0+cut,y,z1),
            (x1-cut,y,z1),(x1,y,z1-cut),(x1,y,z0+cut),(x1-cut,y,z0)]


def shell(asset,name,profiles,role,cut=0):
    vertices=[point for x0,x1,z0,z1,y in profiles for point in ring(x0,x1,z0,z1,y,cut)]
    n=8 if cut else 4
    last=len(vertices)-n
    faces=[tuple(range(n-1,-1,-1)),tuple(range(last,last+n))]
    for j in range(0,last,n):
        for i in range(n):
            nxt=(i+1)%n
            faces.append((j+i,j+nxt,j+n+nxt,j+n+i))
    asset.add(name,vertices,faces,role)


def square(y,half):
    return -half,half,-half,half,y


def solid_box(asset,name,rect,y0,y1,role,cut=0):
    shell(asset,name,[(*rect,y0),(*rect,y1)],role,cut)


def build():
    a=Asset(KEY,(3.24,3.72,3.24))
    shell(a,"Continuous mortar backing",[square(0,1.493),square(.22,1.471),
           square(.224,1.445),square(3.096,1.433)],"corner-joint")
    nodes=(0,.22,.53,.852,1.168,1.486,1.804,2.132,2.45,2.77,3.096)
    for j,(lo,hi) in enumerate(zip(nodes,nodes[1:])):
        low=1.505 if j==0 else 1.457-(lo-.22)*.004
        top=1.483 if j==0 else 1.457-(hi-.22)*.004
        if j==0:
            # Under the plinth face, leave a continuous bearing surface at Y=0.
            foot=1.505
            shell(a,"Continuous foundation",[square(0,foot),square(.027,foot)],"corner-foundation",.024)
        lo+=.003 if j else .023
        hi-=.004
        corner_x=.49 if j%2 else .61
        corner_z=.61 if j%2 else .49
        for sx in (-1,1):
            for sz in (-1,1):
                def q(y,w):
                    x=sorted((w*sx,(w-corner_x)*sx))
                    z=sorted((w*sz,(w-corner_z)*sz))
                    return *x,*z,y
                shell(a,f"Tied quoin {j+1}",[q(lo,low),q(hi,top)],
                      "corner-quoin" if j else "corner-foundation",.021)
        for side,along in ((-1,0),(1,0),(-1,1),(1,1)):
            width=corner_z if along else corner_x
            inside=low-width
            cuts=(-inside,(-.13 if j%2 else .11)*inside,inside)
            if (j+along)%3:
                cuts=(-inside,-inside*.32+(j%2)*.108,inside*.37+(j%2)*.06,inside)
            for i,(l,r) in enumerate(zip(cuts,cuts[1:])):
                def q(y,w):
                    delta=w-low
                    x=tuple(sorted((side*(w-.109),side*w)))
                    z=(l+(.007+delta*abs(l)/low),r-(.007+delta*abs(r)/low))
                    return (*z,*x,y) if along else (*x,*z,y)
                role="corner-foundation" if j<=1 else ("corner-ashlar","corner-ashlar-cool","corner-ashlar")[(j+i+along)%3]
                shell(a,f"Staggered course {j+1}",[q(lo,low),q(hi,top)],role)
    shell(a,"Inclined crowning bed",[square(3.082,1.455),square(3.148,1.514)],"corner-coping",.025)
    shell(a,"Drip ledge",[square(3.147,1.544),square(3.176,1.544),
                          square(3.202,1.573),square(3.224,1.574)],"corner-drip",.023)
    shell(a,"Coping slab",[square(3.223,1.579),square(3.254,1.62),
                          square(3.299,1.62),square(3.344,1.600)],"corner-coping",.024)
    for i in range(4):
        x=-1.17+i*.78
        for j in range(4):
            z=-1.17+j*.78
            solid_box(a,"Crown paving", (x-.386,x+.386,z-.386,z+.386),3.343,3.362,
                      "corner-paving" if (j+i)%3 else "corner-ashlar")
    for side in (-1,1):
        r=tuple(sorted((side*1.212,side*1.608)))
        for tr in (False,True):
            ext=tuple(sorted((-.98,.98)))
            solid_box(a,"Low inner parapet", (*r,*ext) if tr else (*ext,*r),
                      3.352,3.436,"corner-coping",.018)
    for x,z in [(x,z) for x in (-1.35,0,1.35) for z in (-1.35,0,1.35) if x or z]:
        def q(y,w):
            return x-w,x+w,z-w,z+w,y
        shell(a,"Merlon lower stone",[q(3.351,.256),q(3.644,.248)],"corner-quoin",.024)
        shell(a,"Eased merlon crown",[q(3.638,.259),q(3.682,.259),q(3.720,.228)],"corner-coping",.023)
    for part in a.parts:
        edges=Counter(tuple(sorted((face[i-1],v))) for face in part["faces"] for i,v in enumerate(face))
        assert set(edges.values())=={2},part["name"]
        assert np.max(abs(np.array(part["vertices"])[:,[0,2]]))<=1.621
    return a


def centers(root):
    path=GAME/"FortCornerPlatforms.lua"
    if not path.exists():
        path=root/"white-assets/FortCornerPlatforms.lua"
    rows=re.findall(r"\{([-\d.]+),([-\d.]+)\}",path.read_text(encoding="utf-8"))
    assert len(rows)==4
    return [(float(x),float(z)) for x,z in rows]


def detail_material(dst,src,primitive):
    material=deepcopy(src.d["materials"][primitive["material"]])
    pbr=material["pbrMetallicRoughness"]
    samplers=src.d.get("samplers",[])
    maps={}
    for slot in (pbr.get("baseColorTexture"),pbr.get("metallicRoughnessTexture"),material.get("normalTexture")):
        if not slot:
            continue
        index=slot["index"]
        if index not in maps:
            source=deepcopy(src.d["textures"][index])
            image=deepcopy(src.d["images"][source["source"]])
            view=src.d["bufferViews"][image["bufferView"]]
            start=view.get("byteOffset",0)
            payload=src.buf[start:start+view["byteLength"]]
            image["bufferView"]=dst.view(payload)
            source["source"]=len(dst.d.setdefault("images",[]))
            dst.d["images"].append(image)
            if "sampler" in source:
                original=samplers[source["sampler"]]
                source["sampler"]=len(dst.d.setdefault("samplers",[]))
                dst.d["samplers"].append(original)
            maps[index]=len(dst.d.setdefault("textures",[]))
            dst.d["textures"].append(source)
        slot["index"]=maps[index]
    material["name"]="Fort corners · fitted ashlar"
    i=len(dst.d["materials"])
    dst.d["materials"].append(material)
    return i


def append_near(dst,proto,sites):
    p,=proto.d["meshes"][0]["primitives"]
    attrs={key:proto.read(i) for key,i in p["attributes"].items()}
    packed=np.ascontiguousarray(np.column_stack(tuple(attrs.values())),dtype="<f4")
    _,ordered,lookup=np.unique(
        packed.view(np.dtype(("V",packed.shape[1]*packed.itemsize))).ravel(),
        return_index=True,return_inverse=True)
    indices=proto.read(p["indices"]).reshape(-1) if "indices" in p else np.arange(len(packed))
    indices=lookup[indices]
    count=len(ordered)
    out={key:[] for key in attrs}
    for x,z in sites:
        for key,values in attrs.items():
            data=values[ordered]
            out[key].append(data+np.array((x,0,z),dtype=data.dtype) if key=="POSITION" else data)
    attrs={key:accessor(dst,np.concatenate(parts),parts[0].shape[1]) for key,parts in out.items()}
    joined=np.concatenate([indices+count*i for i in range(4)])
    idx=accessor(dst,joined,1,target=34963,component=5125 if count*4>65535 else 5123)
    item=dict(attributes=attrs,indices=idx,material=detail_material(dst,proto,p))
    dst.d["meshes"][0]["primitives"].append(item)
    return len(joined)//3


def add_far(dst,existing,extra):
    count=len(dst.read(existing["attributes"]["POSITION"]))
    p,n,c=np.concatenate(extra).transpose(1,0,2)
    if existing["material"]==5:
        facing=abs(n[:,0])>abs(n[:,2])
        uv=np.stack((np.where(facing,p[:,2],p[:,0])/5.6,1-np.mod(p[:,1],2.82)/2.82),axis=1)
    else:
        uv=p[:,[0,2]]/np.array((2.7,2.64))
    payload={"POSITION":p,"NORMAL":n,"COLOR_0":.88+.1*c,"TEXCOORD_0":uv}
    attrs={}
    for key,index in existing["attributes"].items():
        old=dst.read(index)
        all_values=np.concatenate((old,payload[key]))
        assert all_values.shape[1]==old.shape[1]
        attrs[key]=accessor(dst,all_values,old.shape[1])
    old=dst.read(existing["indices"]).reshape(-1)
    idx=accessor(dst,np.concatenate((old,count+np.arange(len(p)))),1,target=34963,
                 component=5125 if count+len(p)>65535 else 5123)
    return dict(existing,attributes=attrs,indices=idx)


def assemble(root,target,preview,near):
    path=DETAIL if near else OVERVIEW
    dst=surface.GLB(root/"before-assets"/path)
    mesh=dst.d["meshes"][0]
    extras={5:[],6:[]}
    sites=centers(root)
    removed=[0]*4
    retained=[]
    expected=288 if near else 96
    for p in mesh["primitives"]:
        if p["material"] not in (1,4):
            retained.append(p)
            continue
        position=dst.read(p["attributes"]["POSITION"])
        indices=dst.read(p["indices"]).reshape(-1,3)
        tris=position[indices]
        excluded=np.zeros(len(tris),dtype=bool)
        for i,point in enumerate(sites):
            at=(abs(tris[:,:,[0,2]]-point)<1.66).all(axis=(1,2))
            if not at.any():
                continue
            assert at.sum()==expected,(p["material"],point,int(at.sum()))
            excluded|=at
            removed[i]+=int(at.sum())
        if not excluded.any():
            retained.append(p)
            continue
        if not near:
            j=indices[excluded]
            pos,n,c=(dst.read(p["attributes"][key])[j] for key in ("POSITION","NORMAL","COLOR_0"))
            top=n[:,:,1].mean(1)>.62
            values=np.stack((pos,n,c),axis=2).reshape(-1,3,3)
            mask=np.repeat(top,3)
            extras[5].append(values[~mask])
            extras[6].append(values[mask])
        if (~excluded).any():
            retained.append(keep_primitive(dst,p,indices[~excluded]))
    assert removed==[expected]*4,removed
    mesh["primitives"]=retained
    if near:
        inserted=append_near(dst,surface.GLB(preview),sites)
    else:
        mesh["primitives"]=[add_far(dst,p,extras[p["material"]]) if p["material"] in extras else p for p in retained]
        inserted=sum(len(m) for group in extras.values() for m in group)//3
        assert inserted==sum(removed)
    compact_static_mesh(dst)
    out=target/path
    out.parent.mkdir(parents=True,exist_ok=True)
    dst.save(out)
    return {"removed_per_corner":removed,"inserted_triangles":inserted,"bytes":out.stat().st_size}


def white(work):
    root=work.parent
    folder=work/KEY;folder.mkdir(parents=True,exist_ok=True)
    a=build()
    (folder/"white-mesh.json").write_text(json.dumps({
        "id":KEY,"size":a.size,"parts":a.parts,"bakeProfile":(.005,.0019,.034,.019,.037)
    }),encoding="utf-8")
    write_bbmodel(a,folder/"white.bbmodel")
    target=root/"white-assets"
    path=target/MODEL;path.parent.mkdir(parents=True,exist_ok=True)
    export_white(a,path)
    assemble(root,target,path,True)


def unwrap(work):
    root=work.parent
    white_path=root/"white-assets"/MODEL
    original=white_path.read_bytes()
    maps(work,(KEY,),{KEY:MODEL},{KEY:(1536,(152,138,124,110,98,84,72,63,54,45))},lambda *args:None,pack_charts)
    checker=root/"checker-assets"
    path=checker/MODEL
    path.parent.mkdir(parents=True,exist_ok=True)
    path.write_bytes(white_path.read_bytes());white_path.write_bytes(original)
    assemble(root,checker,path,True)


def final(work):
    root=work.parent
    finish(work,(KEY,),{KEY:MODEL},runtime_sizes=(1024,768,768))
    target=root/"candidate-assets"
    stats={path.as_posix():assemble(root,target,target/MODEL,near) for path,near in ((DETAIL,True),(OVERVIEW,False))}
    (root/"assembly.json").write_text(json.dumps(stats,indent=2),encoding="utf-8")


if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("stage",choices=("white","maps","finish"))
    parser.add_argument("--work",type=Path,required=True)
    args=parser.parse_args()
    {"white":white,"maps":unwrap,"finish":final}[args.stage](args.work)
