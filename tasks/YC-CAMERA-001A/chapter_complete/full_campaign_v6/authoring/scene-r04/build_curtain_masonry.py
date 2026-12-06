"""Author stone relief and apply it to the surveyed V6 curtain walls."""

import argparse
import io
import json
import math
from pathlib import Path
import re

import numpy as np
from PIL import Image, ImageDraw

from build_props import Asset, surface, write_bbmodel
from build_water_gate_junctions import BRANCHES, compact_static_mesh


GAME = Path(__file__).resolve().parents[2]
WALL = ("wall", 5.60, 2.82, 1024, 512)
DECK = ("deck", 2.70, 2.64, 512, 512)
SURFACES = (WALL, DECK)
STAGES = ("stages/fort.glb", "scene_new/fort-overview.glb")
WATER_RETURNS = {side[0] for gate in BRANCHES for side in gate}
BODY_PROFILE=((0,1.468),(.239,1.468),(.246,1.463),(.914,1.449),
              (1.585,1.434),(2.137,1.434),(2.146,1.468),(2.25,1.468))


def mortar_and_stone(spec, levels, seed):
    key, span, lift, width, height = spec
    random = np.random.default_rng(seed)
    xx = (np.arange(width) + .5) / width
    yy = 1 - (np.arange(height) + .5) / height
    v, u = np.meshgrid(yy * lift, xx * span, indexing="ij")
    x, y = np.meshgrid(xx * 2*np.pi, yy * 2*np.pi, indexing="xy")
    fine = (.38*np.sin(x*83+y*47) + .24*np.cos(x*133-y*101)
            + .20*np.sin(x*197+y*63) + .14*np.cos(x*51+y*164))
    aggregate = (.45*np.sin(x*14+y*7+np.cos(y*8+x*2)) + .32*np.cos(x*27-y*19)
                 + .25*np.sin(x*7-y*15+np.sin(y*9-x*2)))
    broad = np.sin(x*4+y*3+np.sin(y*8)) * np.cos(x*3-y*5)
    chips = np.maximum(0, broad+.6*aggregate-.64)
    base = np.zeros((height,width,3),dtype=np.float32)
    orm = np.zeros((height,width,3),dtype=np.uint8)
    relief = np.zeros((height,width),dtype=np.float32)
    layout = []
    palette = np.array(((140,135,120),(147,139,121),(131,131,121),
                        (137,133,120),(152,146,132),(127,128,118)),dtype=float)
    if key == "deck":
        palette += np.array((5,5,5))
    for row,(bottom,top) in enumerate(zip(levels,levels[1:])):
        section=(v>=bottom)&(v<top)
        count = int(random.integers(6,9)) if key=="wall" else int(random.integers(3,5))
        scale = random.uniform(.72,1.28,count)
        cuts = np.r_[0,np.cumsum(scale)/sum(scale)*span]
        offset=span*(.067+(row*.1123)%1)
        coord=np.mod(u+offset,span)
        layout.append(dict(bottom=bottom,top=top,phase=offset,stone_ends=cuts.tolist()))
        distance_y=np.minimum(v-bottom,top-v)
        for s,(a,b) in enumerate(zip(cuts,cuts[1:])):
            face=section&(coord>=a)&(coord<b)
            near_x=np.minimum(coord-a,b-coord)
            # The cut corners widen the joint locally and give the relief a physical bevel.
            corner=np.maximum(0,.062-near_x)*np.maximum(0,.052-distance_y)*10.7
            distance=np.minimum(near_x,distance_y)-corner
            joint=.0045 if key=="deck" else .0057
            bevel = np.clip((distance-joint-.0057*chips)/(.019+.006*chips),0,1)
            bevel = bevel*bevel*(3-2*bevel)
            damping=np.exp(-np.maximum(0,v)*6.1) if key=="wall" else 0
            tone=3.4*aggregate+2.4*fine+2.3*broad
            light=(7.5*bevel*(1-bevel)-4.5*np.exp(-abs(distance-.009)*84))
            stone=palette[(row*3+s+seed)%len(palette)] + random.uniform(-3,3)
            rgb=stone[None,None,:]+(tone+light)[...,None]
            rgb-=np.asarray(damping)[...,None]*np.array((9,7,7))
            mortar=np.array((103,101,90))+(2.6*fine+4*aggregate)[...,None]
            base[face]=(rgb*bevel[...,None]+mortar*(1-bevel[...,None]))[face]
            relief[face]=(bevel*(.020+random.uniform(-.005,.006)+.0027*fine+.003*aggregate) +
                          .0019*broad)[face]
            orm[face,0]=np.clip(211+44*bevel[face],0,255).astype(np.uint8)
            orm[face,1]=np.clip(241-18*bevel[face]+6*aggregate[face],0,255).astype(np.uint8)
    return np.clip(base,0,255).astype(np.uint8), orm, relief, layout


def prepare(work):
    work.mkdir(parents=True,exist_ok=True)
    module=Asset("fort-curtain-module",(2.94,2.76,5.60))
    boundary=[(-w,y) for y,w in BODY_PROFILE]+[(w,y) for y,w in reversed(BODY_PROFILE)]
    nodes=[(x,y,z) for z in (-2.80,2.80) for x,y in boundary]
    n=len(boundary)
    caps=[(i,i+1,n-2-i,n-1-i) for i in range(len(BODY_PROFILE)-1)]
    faces=caps+[tuple(j+n for j in reversed(face)) for face in caps]
    faces.extend((i,i+n,(i+1)%n+n,(i+1)%n) for i in range(n))
    module.add("Surveyed continuous masonry body",nodes,faces,"stone")
    for side in (-1,1):
        module.box(f"Parapet {side}",(side*1.41,2.35,0),(.12,.20,5.60),"stone")
        for i in (-2.16,-.72,.72,2.16):
            module.box(f"Crenel {side} at {i:.2f}",(side*1.41,2.597,i),(.14,.294,.79),"stone")
    write_bbmodel(module,work/"curtain-module-white.bbmodel")
    (work/"curtain-module-white.json").write_text(json.dumps(
        {"id":module.name,"parts":module.parts,"size":module.size},indent=2),encoding="utf-8")
    for spec,bounds,seed in (
        (WALL,(0,.245,.573,.915,1.25,1.585,1.91,2.144,2.25,2.453,2.82),31),
        (DECK,(0,.58,1.285,1.942,2.64),63),
    ):
        name=spec[0]
        color,orm,relief,layout=mortar_and_stone(spec,bounds,seed)
        Image.fromarray(color).save(work/f"{name}-basecolor.png")
        Image.fromarray(orm).save(work/f"{name}-orm.png")
        np.save(work/f"{name}-relief.npy",relief)
        (work/f"{name}-layout.json").write_text(json.dumps(layout,indent=2),encoding="utf-8")
        out=Image.fromarray(color).convert("RGB")
        draw=ImageDraw.Draw(out)
        for row in layout:
            y0=out.height*(1-row["top"]/spec[2])
            y1=out.height*(1-row["bottom"]/spec[2])
            draw.line((0,y0,out.width,y0),fill=(235,216,155))
            for p in row["stone_ends"][:-1]:
                x=(p-row["phase"])%spec[1]/spec[1]*out.width
                draw.line((x,y0,x,y1),fill=(235,216,155))
        out.save(work/f"{name}-layout.png")


def all_cells():
    rows=[]
    source=(GAME/"WallCells.lua").read_text(encoding="utf-8")
    for record in re.findall(r"\{([-.,0-9]+)\}",source):
        x,z,yaw,length,run,number=[float(v) for v in record.split(",")]
        if (int(run),int(number)) not in WATER_RETURNS:
            a=math.radians(yaw)
            rows.append((x,z,math.cos(a),math.sin(a),length,run,number))
    return np.array(rows)


def assign(tris,cells):
    centre=tris.mean(axis=1)
    height=(tris[:,:,1].min(1)>-.011)&(tris[:,:,1].max(1)<2.785)
    assigned=np.full(len(tris),-1,np.int32)
    rank=np.full(len(tris),np.inf)
    for j,(x,z,c,s,length,_,_) in enumerate(cells):
        subset=np.flatnonzero(height & (abs(centre[:,0]-x)<2) & (abs(centre[:,2]-z)<2))
        dx,dz=tris[subset,:,0]-x,tris[subset,:,2]-z
        uu,vv=c*dx-s*dz,s*dx+c*dz
        fit=(abs(uu).max(1)<1.486)&(abs(vv).max(1)<length/2+.035)
        weighted=abs(vv.mean(1))+.20*abs(uu.mean(1))
        use=fit & (weighted<rank[subset])
        rank[subset[use]]=weighted[use]
        assigned[subset[use]]=j
    return assigned


def projected_uv(tris,normals,owners,cells,paving):
    x,z,c,s,length,run,station=cells[owners].T
    along=tris[:,:,0]*s[:,None]+tris[:,:,2]*c[:,None]
    across=tris[:,:,0]*c[:,None]-tris[:,:,2]*s[:,None]
    if paving:
        return np.stack((along/DECK[1],across/DECK[2]),axis=-1)
    normal=normals.mean(1)
    side=abs(normal[:,0]*c-normal[:,2]*s)>abs(normal[:,0]*s+normal[:,2]*c)
    u=np.where(side[:,None],along,across+length[:,None]*station[:,None])
    v=1-np.clip(tris[:,:,1]/WALL[2],0,1)
    return np.stack((u/WALL[1],v),axis=-1)


def tangent_points(points,normals,uv):
    e,f=points[:,1]-points[:,0],points[:,2]-points[:,0]
    a,b=uv[:,1]-uv[:,0],uv[:,2]-uv[:,0]
    det=a[:,0]*b[:,1]-a[:,1]*b[:,0]
    valid=abs(det)>1e-9
    safe=np.where(valid,det,1)
    t=(e*b[:,1,None]-f*a[:,1,None])/safe[:,None]
    bit=(f*a[:,0,None]-e*b[:,0,None])/safe[:,None]
    original=t[:,None,:]-normals*np.sum(t[:,None,:]*normals,axis=2,keepdims=True)
    axis=np.where((abs(normals[:,:,0])>.85)[:,:,None],(0,0,1),(1,0,0))
    fallback=axis-normals*np.sum(axis*normals,axis=2,keepdims=True)
    good=valid[:,None,None]&(np.linalg.norm(original,axis=2,keepdims=True)>1e-7)
    t=np.where(good,original,fallback)
    t/=np.maximum(np.linalg.norm(t,axis=2,keepdims=True),1e-8)
    hand=np.where(np.sum(np.cross(normals,t)*bit[:,None,:],axis=2)<0,-1,1)
    return np.concatenate((t,hand[:,:,None]),axis=2)


def append_image(mesh, image):
    buf=io.BytesIO()
    image.save(buf,format="PNG")
    indices=mesh.d.setdefault("images",[])
    indices.append(dict(bufferView=mesh.view(buf.getvalue()),mimeType="image/png"))
    return len(indices)-1


def make_material(mesh,work,name,near):
    samplers=mesh.d.setdefault("samplers",[])
    repeat=len(samplers)
    samplers.append({"wrapS":10497,"wrapT":10497,"magFilter":9729,"minFilter":9987})
    textures=mesh.d.setdefault("textures",[])
    def texture(suffix):
        img=Image.open(work/f"{name}-{suffix}.png")
        if not near:
            img=img.resize(tuple(s//2 for s in img.size),Image.Resampling.LANCZOS)
        elif suffix=="basecolor":
            # Joints have diffuse self-occlusion. Bake the restrained AO into
            # the base so the large wall faces need no additional texture sample.
            rgb=np.asarray(img.convert("RGB"),dtype=np.float32)
            ao=np.asarray(Image.open(work/f"{name}-orm.png"),dtype=np.float32)[:,:,0]/255
            shade=(.50+.50*ao)**(1/2.2)
            img=Image.fromarray(np.rint(rgb*shade[:,:,None]).astype(np.uint8))
        textures.append(dict(source=append_image(mesh,img),sampler=repeat))
        return {"index":len(textures)-1}
    pbr=dict(baseColorTexture=texture("basecolor"),metallicFactor=0,roughnessFactor=.85 if near else .92)
    mat=dict(name=f"Curtain · {name}",pbrMetallicRoughness=pbr)
    if near:
        mat["normalTexture"]=texture("normal")
        mat["normalTexture"]["scale"]=.82
    mesh.d["materials"].append(mat)
    return len(mesh.d["materials"])-1


def accessor(mesh, values, width, target=34962, component=5126, normalized=False):
    kind="SCALAR" if width==1 else f"VEC{width}"
    i=mesh.acc(values.reshape(-1,width),kind,component)
    entry=mesh.d["accessors"][i]
    mesh.d["bufferViews"][entry["bufferView"]]["target"]=target
    if normalized:
        entry["normalized"]=True
    return i


def keep_primitive(mesh, primitive, indices):
    used,inverse=np.unique(indices.ravel(),return_inverse=True)
    attrs={}
    for key,i in primitive["attributes"].items():
        old=mesh.d["accessors"][i]
        values=mesh.read(i)[used]
        attrs[key]=accessor(mesh,values,values.shape[1],component=old["componentType"],
                            normalized=old.get("normalized",False))
    stream=accessor(mesh,inverse,1,target=34963,component=5125 if len(used)>65535 else 5123)
    return dict(primitive,attributes=attrs,indices=stream)


def new_primitive(mesh, work, name, values, near):
    pos,normals,color,uv=(np.concatenate(v) for v in zip(*values))
    streams=[("POSITION",pos,3),("NORMAL",normals,3),
             ("COLOR_0",np.round(color,4),3),("TEXCOORD_0",np.round(uv,5),2)]
    if near:
        streams.append(("TANGENT",np.round(tangent_points(pos,normals,uv),5),4))
    packed=np.ascontiguousarray(np.concatenate([p.reshape(-1,w) for _,p,w in streams],axis=1),
                                dtype="<f4")
    _,used,inverse=np.unique(packed.view(np.dtype(("V",packed.shape[1]*4))).ravel(),
                             return_index=True,return_inverse=True)
    attrs={}
    offset=0
    for name_key,_,w in streams:
        attrs[name_key]=accessor(mesh,packed[used,offset:offset+w],w)
        offset+=w
    idx=accessor(mesh,inverse,1,target=34963,component=5125 if len(used)>65535 else 5123)
    return dict(material=make_material(mesh,work,name,near),attributes=attrs,indices=idx)


def straighten_groups(source,cells):
    mesh=surface.GLB(source)
    standard=set()
    special=set()
    for p in mesh.d["meshes"][0]["primitives"]:
        pos=mesh.read(p["attributes"]["POSITION"])
        tris=pos[mesh.read(p["indices"]).reshape(-1,3)]
        owners=assign(tris,cells)
        marked=set(owners[owners>=0].tolist())
        if p["material"]==1:
            standard.update(marked)
        else:
            special.update(marked)
    sections=[]
    current=[]
    for i in range(len(cells)):
        last=cells[current[-1],-2:] if current else None
        run,index=cells[i,-2:]
        if i not in standard-special or (last is not None and
                (run!=last[0] or index!=last[1]+1)):
            if len(current)>=5:
                # The end courses still belong to their existing gate or corner joints.
                sections.append(current[1:-1])
            current=[]
        if i in standard-special:
            current.append(i)
    if len(current)>=5:
        sections.append(current[1:-1])
    return sections


def continuous_body(cells,ids):
    x,z,c,s,length,*_=cells[ids[0]]
    last=cells[ids[-1]]
    start=-length*.5-.006
    stop=(last[0]-x)*s+(last[1]-z)*c+last[4]*.5+.006
    # Crest height and outside batter follow the installed wall/collision survey.
    profile=BODY_PROFILE
    triangles=[]
    def quad(verts, reverse=False):
        if reverse:
            verts=verts[::-1]
        triangles.extend(((verts[0],verts[1],verts[2]),(verts[0],verts[2],verts[3])))
    for side in (-1,1):
        for (y0,w0),(y1,w1) in zip(profile,profile[1:]):
            quad(((side*w0,y0,start),(side*w1,y1,start),
                  (side*w1,y1,stop),(side*w0,y0,stop)),reverse=side<0)
    for edge in (start,stop):
        for (y0,w0),(y1,w1) in zip(profile,profile[1:]):
            quad(((-w0,y0,edge),(w0,y0,edge),(w1,y1,edge),(-w1,y1,edge)),
                 reverse=edge==start)
    for y,w in (profile[0],profile[-1]):
        quad(((-w,y,start),(-w,y,stop),(w,y,stop),(w,y,start)),reverse=y==0)
    result=np.array(triangles,dtype=np.float32)
    u,v=result[:,:,0].copy(),result[:,:,2].copy()
    result[:,:,0]=x+c*u+s*v
    result[:,:,2]=z-s*u+c*v
    return result


def add_surface(parts,q,n,color,owners,cells):
    paving=n.mean(axis=1)[:,1]>.63
    for label,mask in (("wall",~paving),("deck",paving)):
        coords,normals=q[mask],n[mask]
        tex=projected_uv(coords,normals,owners[mask],cells,paving=label=="deck")
        parts[label].append((coords,normals,color[mask],tex))


def face_bytes(faces):
    packed=np.ascontiguousarray(np.concatenate(faces).reshape(-1,9),dtype="<f4")
    return np.sort(packed.view(np.dtype(("V",packed.itemsize*9))).ravel())


def rewrite(source,destination,work,near,sections):
    mesh=surface.GLB(source)
    geometry=mesh.d["meshes"][0]
    cells=all_cells()
    phases=mesh.d["asset"]
    phases["generator"]="Yongchang curtain-wall relief"
    parts=dict(wall=[],deck=[])
    changed=0
    removed=0
    added=0
    kept=[]
    verified=[]
    occupied=set()
    continuous_ids=np.array([i for group in sections for i in group],dtype=np.int32)
    for p in geometry["primitives"]:
        pos=mesh.read(p["attributes"]["POSITION"])
        indices=mesh.read(p["indices"]).reshape(-1,3)
        tris=pos[indices]
        # Material three is the old distant water arch. Keep its authored appearance.
        owners=np.full(len(tris),-1,dtype=np.int32) if p["material"]==3 else assign(tris,cells)
        remove=(np.isin(owners,continuous_ids)&(tris[:,:,1].max(1)<=2.255)
                if p["material"]==1 else np.zeros(len(tris),dtype=bool))
        removed+=int(remove.sum())
        verified.append(tris[~remove])
        keep=owners<0
        if keep.all():
            kept.append(p)
            continue
        if keep.any():
            kept.append(keep_primitive(mesh,p,indices[keep]))
        selected=~keep&~remove
        idx=indices[selected]
        q,n=tris[selected],mesh.read(p["attributes"]["NORMAL"])[idx]
        mat=mesh.read(p["attributes"]["COLOR_0"])[idx]
        owner=owners[selected]
        occupied.update(owner.tolist())
        # Preserve the authored per-face shading at a controlled strength.
        color=np.clip(.56+.44*mat,.70,1)
        add_surface(parts,q,n,color,owner,cells)
        changed+=int(selected.sum())
    for group in sections:
        shell=continuous_body(cells,group)
        normal=np.cross(shell[:,1]-shell[:,0],shell[:,2]-shell[:,0])
        normal/=np.linalg.norm(normal,axis=1,keepdims=True)
        normal=np.repeat(normal[:,None,:],3,axis=1)
        color=np.full_like(normal,.965)
        add_surface(parts,shell,normal,color,np.full(len(shell),group[0]),cells)
        occupied.update(group)
        added+=len(shell)
        verified.append(shell)
    geometry["primitives"]=kept
    for name,values in parts.items():
        geometry["primitives"].append(new_primitive(mesh,work,name,values,near))
    compact_static_mesh(mesh)
    destination.parent.mkdir(parents=True,exist_ok=True)
    mesh.save(destination)
    reloaded=surface.GLB(destination)
    rebuilt=[]
    for p in reloaded.d["meshes"][0]["primitives"]:
        ip=reloaded.read(p["indices"]).reshape(-1,3)
        rebuilt.append(reloaded.read(p["attributes"]["POSITION"])[ip])
    assert np.array_equal(face_bytes(verified),face_bytes(rebuilt)),destination
    return dict(masonry_mapped_triangles=changed+added,old_body_triangles=removed,
                continuous_body_triangles=added,wall_cell_count=len(occupied),
                merged_wall_cells=len(continuous_ids),unaffected_triangles_preserved=True,
                source_triangles=sum(len(part) for part in verified)-added+removed,
                installed_triangles=sum(len(part) for part in rebuilt),
                draw_primitives=len(geometry["primitives"]),file_bytes=destination.stat().st_size)


if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("phase",choices=("prepare","finish"))
    parser.add_argument("--work",type=Path,required=True)
    parser.add_argument("--baseline",type=Path)
    args=parser.parse_args()
    if args.phase=="prepare":
        prepare(args.work)
    else:
        result={}
        sections=straighten_groups(args.baseline/STAGES[0],all_cells())
        for index,path in enumerate(STAGES):
            original=args.baseline/path
            target=args.work.parent/"candidate-assets"/path
            result[path]=rewrite(original,target,args.work,near=index==0,sections=sections)
        result["continuous_runs"]=len(sections)
        (args.work.parent/"curtain-mesh-audit.json").write_text(json.dumps(result,indent=2),encoding="utf-8")
        print(json.dumps(result))
