"""Rebuild the surveyed main-gate masonry stair in every construction phase."""
import argparse
from collections import Counter
import io
import json
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw
from build_curtain_masonry import accessor, append_image, keep_primitive
from build_fort_corners import detail_material
from build_props import Asset, finish, maps, surface, write_bbmodel
from build_road_props import pack_charts
from build_roof_flues import export_white
from install_farm_terraces import compact

ORIGIN = np.array((145.4, 0, 29.0))
FOOT, LANDING_END, DEPTH, WIDTH = 32.345, 25.39, .38, 2.70
LEVELS = {"works":.65,"raised":1.55,"fort":2.25}
KEYS = tuple(f"gate-stair-{stage}" for stage in LEVELS)
PATHS = {key:Path("scene_new/props_r04")/f"{key}.glb" for key in KEYS}
STAGES = {
    "stages/works.glb":("works", (9.5/13,10.5/13),396),
    "stages/raised.glb":("raised", (9.5/13,10.5/13),436),
    "stages/fort.glb":("fort", (15.5/17,16.5/17),452),
    "scene_new/fort-overview.glb":("fort", (15.5/17,16.5/17),156),
}
surface.MATERIALS["stair-limestone"]=((142,136,121),.91,"stone")


def stair(stage):
    top=LEVELS[stage]
    asset=Asset(f"gate-stair-{stage}",(WIDTH,top+.012,FOOT-LANDING_END))
    verts, faces, ids=[],[],{}
    def face(points):
        indices=[]
        for x,y,z in points:
            xyz=(round(x,8),round(y,8),round(z-ORIGIN[2],8))
            if xyz not in ids:
                ids[xyz]=len(verts)
                verts.append(xyz)
            indices.append(ids[xyz])
        faces.append(tuple(indices))

    underside=-.012
    a,b=-WIDTH/2,WIDTH/2
    for i in range(12):
        near=FOOT-i*DEPTH
        far=FOOT-(i+1)*DEPTH if i<11 else LANDING_END
        last=top*i/12 if i else underside
        y=top*(i+1)/12
        face([(a,y,near),(b,y,near),(b,y,far),(a,y,far)])
        face([(a,last,near),(b,last,near),(b,y,near),(a,y,near)])
        face([(a,underside,far),(b,underside,far),(b,underside,near),(a,underside,near)])
        for side in (a,b):
            # Keep the intermediate riser level as a shared edge, so the mesh seals.
            boundary=[(side,underside,near)]
            if i:
                boundary.append((side,last,near))
            boundary.extend(((side,y,near),(side,y,far),(side,underside,far)))
            if side>0:
                boundary.reverse()
            center=(side,(y+underside)*.5,(near+far)*.5)
            for j,point in enumerate(boundary):
                face([center,point,boundary[(j+1)%len(boundary)]])
    face([(a,underside,LANDING_END),(a,top,LANDING_END),
          (b,top,LANDING_END),(b,underside,LANDING_END)])
    edge_count=Counter(tuple(sorted((f[i-1],v))) for f in faces for i,v in enumerate(f))
    assert set(edge_count.values())=={2},Counter(edge_count.values())
    directed=Counter((f[i-1],v) for f in faces for i,v in enumerate(f))
    assert all(directed[a,b]==directed[b,a] for a,b in directed)
    asset.add("Stone stair · 12 treads and upper landing",verts,faces,"stair-limestone")
    return asset


def chart_pixels(world, uv, atlas):
    pts=np.asarray(uv)*atlas
    # The projection is affine. Recover the world coordinates of each padded texel.
    model=np.column_stack((pts,np.ones(len(pts))))
    world_map=np.linalg.lstsq(model,world,rcond=None)[0]
    assert np.max(abs(model@world_map-world))<1e-6
    lo=np.maximum(0,np.floor(pts.min(0)).astype(int)-3)
    hi=np.minimum(atlas,np.ceil(pts.max(0)).astype(int)+4)
    yy,xx=np.mgrid[lo[1]:hi[1],lo[0]:hi[0]]
    pixel=np.stack((xx+.5,yy+.5,np.ones_like(xx)),axis=-1)@world_map
    mask=Image.new("1",(hi[0]-lo[0],hi[1]-lo[1]))
    ImageDraw.Draw(mask).polygon([tuple(v-lo) for v in pts],fill=1)
    mask=np.asarray(mask)
    # Continue each chart by three texels for minification, without touching other islands.
    expanded=np.pad(mask,3)
    bleed=np.logical_or.reduce([expanded[i:i+mask.shape[0],j:j+mask.shape[1]]
                                 for i in range(7) for j in range(7)])
    region=(slice(lo[1],hi[1]),slice(lo[0],hi[0]))
    return region,pixel,bleed


def mortar(source, base, relief):
    atlas=source["atlasSize"]
    for part in source["parts"]:
        for face,uv in zip(part["faces"],part["uvs"]):
            world=np.array([part["vertices"][i] for i in face])
            face_normal=np.cross(world[1]-world[0],world[2]-world[0])
            normal=face_normal/np.linalg.norm(face_normal)
            region,coords,mask=chart_pixels(world,uv,atlas)
            x,y,z=coords.transpose(2,0,1)
            z+=ORIGIN[2]
            noise=(.42*np.sin(31*x+19*y-15*z)+.19*np.cos(79*z+41*y+39*x)
                   +.28*np.sin(10.3*z-8.8*x+np.cos(13*y)))
            wear=.54*np.sin(3.7*z+.49*x)*np.cos(5.7*y+1.42*x)+.30*np.cos(17.1*z-7*x)
            if abs(normal[0])>.98 or normal[2]<-.98:
                # Masonry is painted in world coordinates across every side island.
                along=z if abs(normal[0])>.98 else x+2.0
                floor=np.maximum(y,0)
                row=np.floor(floor/.235)
                span=.66
                offset=span*.50*(row%2)+.034*np.sin(2.8*row)
                along+=offset
                course=floor%.235
                run=along%span
                d=np.minimum.reduce((course,.235-course,run,span-run))
                block=np.floor(along/span)
                tint=2.0*np.sin(block*2.18+row*1.8)+2.9*np.cos(block*1.29-row*3.01)
                damp=np.exp(-floor*11.7)
                tint-=9*damp
                palette=(137,133,117)
                depth=.011
            elif normal[1]<-.98:
                continue
            else:
                # Laid treads and coped noses share their cuts into the vertical riser.
                step=np.clip(np.floor((FOOT-z+1e-6)/DEPTH),0,11)
                step=np.where(abs(normal[2])>.98,
                              np.clip(np.rint((FOOT-z)/DEPTH),0,11),step)
                span=.885
                offset=.056*np.where(step%2==0,1,-1)
                block=np.floor((x+offset+.444)/span)
                within=(x+offset+.444)%span
                d=np.minimum(within,span-within)
                if np.all(world[:,2]+ORIGIN[2]<FOOT-DEPTH*11+.001) and normal[1]>.98:
                    cap_run=(z-LANDING_END)%.61
                    d=np.minimum(d,np.minimum(cap_run,.61-cap_run))
                    block+=np.floor((z-LANDING_END)/.61)*.74
                tint=2.0*np.sin(block*2.9+step*.71)+3.7*np.cos(block+step*1.71)
                palette=(156,149,130) if normal[1]>.98 else (145,139,120)
                depth=.008
                if normal[1]>.98:
                    nose=world[:,2].max()+ORIGIN[2]-z
                    tint+=3.0*np.exp(-np.maximum(0,nose)*31)*(.8+wear*.25)
            d-=.0026*np.maximum(wear,0)
            form=np.clip((d-.006)/.017,0,1)
            form=form*form*(3-2*form)
            rgb=np.array(palette)+(tint+noise*3.1+wear*2.7)[...,None]
            joint=np.array((98,95,84))+(noise*2.1+wear*1.2)[...,None]
            color=joint*(1-form[...,None])+rgb*form[...,None]
            base[region][mask]=np.clip(color[mask],0,255).astype("uint8")
            relief[region][mask]=depth*form[mask]+.0010*noise[mask]+.0008*wear[mask]


def prepare(work):
    for stage in LEVELS:
        asset=stair(stage)
        folder=work/asset.name
        folder.mkdir(parents=True,exist_ok=True)
        proto=work.parent/"white-assets"/PATHS[asset.name]
        proto.parent.mkdir(parents=True,exist_ok=True)
        export_white(asset,proto)
        write_bbmodel(asset,folder/"white.bbmodel")
        (folder/"white-mesh.json").write_text(json.dumps({
            "id":asset.name,"size":asset.size,"parts":asset.parts,
            "bakeProfile":(.0068,.0016,.040,.012,.031),
        }),encoding="utf-8")


def unwrap(work):
    for key in KEYS:
        base=work.parent/"white-assets"/PATHS[key]
        saved=base.read_bytes()
        target=work.parent/"checker-assets"/PATHS[key]
        target.parent.mkdir(parents=True,exist_ok=True)
        maps(work,(key,),PATHS,{key:(1024,(150,137,124,112,100,90,80,70,60,50,40))},lambda *_:None,pack_charts)
        target.write_bytes(base.read_bytes())
        base.write_bytes(saved)
        folder=work/key
        source=json.loads((folder/"mesh.json").read_text(encoding="utf-8"))
        color=np.array(Image.open(folder/"basecolor.png"))
        detail=np.load(folder/"relief.npy")
        mortar(source,color,detail)
        Image.fromarray(color).save(folder/"basecolor.png")
        np.save(folder/"relief.npy",detail)


def triangle_indices(mesh,p):
    if "indices" in p:
        return mesh.read(p["indices"]).reshape(-1,3)
    return np.arange(mesh.d["accessors"][p["attributes"]["POSITION"]]["count"]).reshape(-1,3)


def old_faces(mesh,p,h,palette):
    idx=triangle_indices(mesh,p)
    points=mesh.read(p["attributes"]["POSITION"])[idx]
    uv=mesh.read(p["attributes"]["TEXCOORD_0"])[idx]
    fit=((points.min(1)>=[144.0499,-.0032,25.3998]).all(1)
         &(points.max(1)<=[146.7501,h+.0032,32.3451]).all(1))
    swatch=np.logical_or.reduce([abs(uv[:,:,0]-c).max(1)<.00005 for c in palette])
    return idx,fit&swatch&(abs(uv[:,:,1]-.5).max(1)<.00001)


def add_stair(dst,source,far):
    p,=source.d["meshes"][0]["primitives"]
    idx=triangle_indices(source,p).reshape(-1)
    streams={name:source.read(i)[idx] for name,i in p["attributes"].items()
             if not (far and name=="TANGENT")}
    streams["POSITION"]+=ORIGIN.astype(np.float32)
    packed=np.ascontiguousarray(np.column_stack(tuple(streams.values())),dtype="<f4")
    _,used,indices=np.unique(packed.view(np.dtype(("V",packed.shape[1]*4))).ravel(),
                              return_index=True,return_inverse=True)
    attrs={name:accessor(dst,stream[used],stream.shape[1]) for name,stream in streams.items()}
    index=accessor(dst,indices,1,target=34963,component=5123)
    material=detail_material(dst,source,p)
    doc=dst.d["materials"][material]
    doc["name"]="Main-gate stairs · dressed limestone"
    if far:
        doc.pop("normalTexture",None)
        doc["pbrMetallicRoughness"].pop("metallicRoughnessTexture",None)
        doc["pbrMetallicRoughness"]["roughnessFactor"]=.94
        doc["pbrMetallicRoughness"]["metallicFactor"]=0
        color=doc["pbrMetallicRoughness"].get("baseColorTexture")
        if color:
            texture=dst.d["textures"][color["index"]]
            image=dst.d["images"][texture["source"]]
            view=dst.d["bufferViews"][image["bufferView"]]
            start=view.get("byteOffset",0)
            bits=dst.buf[start:start+view["byteLength"]]
            original=Image.open(io.BytesIO(bits)).convert("RGB")
            size=min(320,original.width)
            texture["source"]=append_image(dst,original.resize((size,size),Image.Resampling.LANCZOS))
    dst.d["meshes"][0]["primitives"].append(dict(attributes=attrs,indices=index,material=material))
    return len(idx)//3


def assemble(work,variant):
    root=work.parent
    pack=root/f"{variant}-assets"
    audit={}
    for relative,(stage,palette,expected) in STAGES.items():
        src=root/"before-assets"/relative
        mesh=surface.GLB(src)
        old=mesh.d["meshes"][0]["primitives"]
        remaining,retained=[],[]
        count=0
        for p in old:
            indices,take=old_faces(mesh,p,LEVELS[stage],palette)
            count+=int(take.sum())
            if take.all():
                continue
            retained.append({name:mesh.read(i)[indices[~take]] for name,i in p["attributes"].items()})
            remaining.append(keep_primitive(mesh,p,indices[~take]) if take.any() else p)
        assert count==expected,(relative,count,expected)
        mesh.d["meshes"][0]["primitives"]=remaining
        prototype=surface.GLB(pack/PATHS[f"gate-stair-{stage}"])
        added=add_stair(mesh,prototype,relative=="scene_new/fort-overview.glb")
        compact(mesh)
        target=pack/relative
        target.parent.mkdir(parents=True,exist_ok=True)
        mesh.save(target)
        result=surface.GLB(target)
        new=result.d["meshes"][0]["primitives"]
        for primitive,expected_attrs in zip(new[:-1],retained,strict=True):
            ids=triangle_indices(result,primitive)
            for name,values in expected_attrs.items():
                assert np.array_equal(result.read(primitive["attributes"][name])[ids],values),(relative,name)
        audit[relative]=dict(removed_triangles=count,new_triangles=added,
                             original_primitives=len(old),new_primitives=len(new),
                             before_bytes=src.stat().st_size,after_bytes=target.stat().st_size,
                             outside_stair_unchanged=True)
    (root/f"assembly-{variant}.json").write_text(json.dumps(audit,indent=2),encoding="utf-8")
    print(json.dumps(audit))


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("task",choices=("prepare","maps","finish","assemble"))
    parser.add_argument("--work",type=Path,required=True)
    parser.add_argument("--variant",choices=("white","checker","candidate"),default="candidate")
    args=parser.parse_args()
    work=args.work.resolve()
    if args.task=="finish":
        finish(work,KEYS,PATHS,runtime_sizes=(768,384,384))
    elif args.task=="assemble":
        assemble(work,args.variant)
    else:
        {"prepare":prepare,"maps":unwrap}[args.task](work)


if __name__=="__main__":
    main()
