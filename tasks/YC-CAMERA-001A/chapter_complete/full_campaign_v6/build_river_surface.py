"""Join the two visual river meshes and shade their shared world-space surface."""

import argparse
from collections import Counter
import io
import json
from pathlib import Path

import numpy as np
from PIL import Image

from build_river_finish import banks, smooth
from build_surface_details import GLB


CORE = Path("quality_models/river.glb")
MOUTHS = Path("v3models/water/river-mouths.glb")
BANK = Path("quality_models/bank.glb")
LAND = Path("quality_models/land.glb")


def mesh(path):
    model = GLB(path)
    surface = model.d["meshes"][0]["primitives"][0]
    return model, model.read(surface["attributes"]["POSITION"]), model.read(surface["indices"]).ravel()


def texture(model, slot):
    i = model.d["textures"][slot]["source"]
    view = model.d["bufferViews"][model.d["images"][i]["bufferView"]]
    start = view.get("byteOffset", 0)
    return np.asarray(Image.open(io.BytesIO(model.buf[start:start+view["byteLength"]])).convert("RGB"),
                      dtype=np.float32)


def sample(image, u, v):
    h,w = image.shape[:2]
    x = np.clip(u*w-.5, 0, w-1)
    y = np.clip(v*h-.5, 0, h-1)
    i,j = x.astype(int),y.astype(int)
    k,l = np.minimum(w-1,i+1),np.minimum(h-1,j+1)
    a,b = (x-i)[...,None],(y-j)[...,None]
    return ((1-a)*(1-b)*image[j,i]+a*(1-b)*image[j,k]+(1-a)*b*image[l,i]+a*b*image[l,k])


def image(rgb):
    return Image.fromarray(np.rint(np.clip(rgb,0,255)).astype(np.uint8))


def channels(model, old, joined, indices, out):
    lower,upper=joined[:,[0,2]].min(0),joined[:,[0,2]].max(0)
    lo,hi=old[:,[0,2]].min(0),old[:,[0,2]].max(0)
    w,h=2560,640
    x=lower[0]+(np.arange(w,dtype=np.float32)+.5)*(upper[0]-lower[0])/w
    z=lower[1]+(np.arange(h,dtype=np.float32)[:,None]+.5)*(upper[1]-lower[1])/h
    left,right=banks(joined,indices,x)
    lane=z-(left+right)*.5
    edge=np.minimum(z-left,right-z)
    shallow=1-smooth(np.maximum(edge,0)/1.85)
    centre_variance=np.sin(x*.107+lane*.27)+np.cos(x*.29-lane*.16)*.41
    rng=np.random.default_rng(1556)
    lumps=np.asarray(Image.fromarray(rng.normal(0,1,(25,86)).astype(np.float32))
                     .resize((w,h),Image.Resampling.BICUBIC))
    sway=np.asarray(Image.fromarray(rng.normal(0,1,(12,57)).astype(np.float32))
                    .resize((w,h),Image.Resampling.BICUBIC))
    field=.0085*np.sin(2.3*x+5.1*lane+sway*2.1+lumps*.63)
    field+=.004*np.cos(3.1*x-8.2*lane+lumps*1.1)
    field+=.0035*np.sin(5.2*x+4.0*lane+sway*2.8)
    field*=.63+.37*smooth((lumps+1.6)/3.2)
    # Preserve the approved close dock material and fade it over several world units.
    distance=np.sqrt((x-50.6)**2+(z-51.3)**2)
    keep=1-smooth((distance-5.7)/6.3)
    hue=np.zeros((h,w,3),dtype=np.float32)
    hue[:]=(83,124,124)
    hue+=shallow[...,None]*(19,17,10)
    hue+=centre_variance[...,None]*(2.0,2.8,3.0)
    hue+=lumps[...,None]*(1.4,2.0,2.0)
    hue+=field[...,None]*(110,130,117)
    u,v=(x-lo[0])/(hi[0]-lo[0]),(z-lo[1])/(hi[1]-lo[1])
    material=model.d["materials"][0]
    old_color=texture(model,material["pbrMetallicRoughness"]["baseColorTexture"]["index"])
    original=sample(old_color,u,v)
    hue=hue*(1-keep[...,None])+original*keep[...,None]
    dz,dx=np.gradient(field,float((upper[1]-lower[1])/h),float((upper[0]-lower[0])/w))
    normal=np.stack((-dx,-dz,np.ones_like(field)),axis=-1)
    normal/=np.linalg.norm(normal,axis=2,keepdims=True)
    n=texture(model,material["normalTexture"]["index"])
    normal=normal*(1-keep[...,None])+(sample(n,u,v)/127.5-1)*keep[...,None]
    normal/=np.linalg.norm(normal,axis=2,keepdims=True)
    # Broad satin water outside the dock, preserving small specular ripples at the berths.
    rough=.53+.018*np.clip(sway,-1,1)+.022*shallow
    rough=keep*.34+(1-keep)*rough
    orm=np.stack((np.ones_like(rough)*255,rough*255,np.zeros_like(rough)),axis=2)
    color_img=image(hue)
    normal_img=image((normal*.5+.5)*255)
    rough_img=image(orm).resize((320,80),Image.Resampling.BOX)
    color_img.save(out/"river-basecolor.png")
    normal_img.save(out/"river-normal.png")
    rough_img.save(out/"river-roughness.png")
    return (color_img,normal_img,rough_img),(joined[:,[0,2]]-lower)/(upper-lower)


def trim_bank_caps(source, target, seams):
    bank=GLB(source)
    prim,=bank.d["meshes"][0]["primitives"]
    positions=bank.read(prim["attributes"]["POSITION"])
    accessor=bank.d["accessors"][prim["indices"]]
    view=bank.d["bufferViews"][accessor["bufferView"]]
    indices=bank.read(prim["indices"]).reshape(-1,3)
    faces=positions[indices]
    removed=np.zeros(len(faces),dtype=bool)
    counts=[]
    for a,b in seams:
        along=(faces[:,:,2]-a[2])/(b[2]-a[2])
        cut_x=a[0]+along*(b[0]-a[0])
        on_cut=(abs(faces[:,:,0]-cut_x)<.022).all(1)
        reaches_banks=(along.min(1)>-.09)&(along.max(1)<1.09)
        at_bank_top=faces[:,:,1].min(1)>-.021
        end_cap=on_cut&reaches_banks&at_bank_top
        counts.append(int(end_cap.sum()))
        removed|=end_cap
    assert counts==[3,3] and removed.sum()==6
    kept=indices[~removed]
    old,new=positions[indices].reshape(-1,3),positions[kept].reshape(-1,3)
    assert np.array_equal(old.min(0),new.min(0)) and np.array_equal(old.max(0),new.max(0))
    payload=kept.tobytes()
    offset=view["byteOffset"]
    assert "byteOffset" not in accessor and "byteStride" not in view
    assert offset+view["byteLength"]==len(bank.buf)
    bank.buf[offset:]=payload
    view["byteLength"]=len(payload)
    accessor.update(count=kept.size,min=[int(kept.min())],max=[int(kept.max())])
    bank.save(target)
    return counts


def lower_land_edges(source,target,seams):
    land=GLB(source)
    prim,=land.d["meshes"][0]["primitives"]
    position=prim["attributes"]["POSITION"]
    vertices=land.read(position)
    old=vertices.copy()
    west,east=sorted(seams,key=lambda pair:pair[:,0].mean())
    # Only the two inside-facing terrain corners protrude above water.
    # The profile outside each mouth still rises into the original bank.
    counts=[]
    for end in (west[west[:,2].argmax()],east[east[:,2].argmin()]):
        same_location=(abs(vertices[:,[0,2]]-end[[0,2]])<.001).all(1)
        affected=same_location&(vertices[:,1]>end[1])
        vertices[affected,1]=end[1]-.06
        counts.append(int(affected.sum()))
    assert all(counts)
    assert np.array_equal(vertices.min(0),old.min(0)) and np.array_equal(vertices.max(0),old.max(0))
    accessor=land.d["accessors"][position]
    view=land.d["bufferViews"][accessor["bufferView"]]
    assert "byteOffset" not in accessor and "byteStride" not in view
    payload=vertices.tobytes()
    offset=view["byteOffset"]
    assert len(payload)==view["byteLength"]
    land.buf[offset:offset+len(payload)]=payload
    land.save(target)
    return counts


def build(source,output,work):
    old,main,a=mesh(source/CORE)
    _,mouths,b=mesh(source/MOUTHS)
    points=np.concatenate((main,mouths),axis=0)
    combined=np.concatenate((a,b+len(main)))
    assert np.ptp(points[:,1])<1e-6
    joined,inverse=np.unique(points,axis=0,return_inverse=True)
    indices=inverse[combined]
    assert np.array_equal(joined[indices],points[combined])
    merged=Counter()
    for poly in (a,b+len(main)):
        edge=Counter(tuple(sorted((x,y))) for i,j,t in inverse[poly].reshape(-1,3)
                     for x,y in ((i,j),(j,t),(t,i)))
        for pair,n in edge.items():
            if n==1:
                merged[pair]+=1
    seams=[edge for edge,n in merged.items() if n==2]
    assert len(seams)==2 and all(np.linalg.norm(joined[u]-joined[v])>11 for u,v in seams)
    work.mkdir(parents=True,exist_ok=True)
    pictures,uv=channels(old,main,joined,indices,work)
    final=GLB()
    final.d["asset"]["generator"]="Yongchang continuous river surface"
    final.d["nodes"]=[{"mesh":0,"name":"River with both inherited mouths"}]
    final.d["samplers"]=[{"magFilter":9729,"minFilter":9987,"wrapS":33071,"wrapT":33071}]
    final.d["images"]=[]
    final.d["textures"]=[]
    for i,bitmap in enumerate(pictures):
        buffer=io.BytesIO()
        bitmap.save(buffer,format="PNG")
        final.d["images"].append({"bufferView":final.view(buffer.getvalue()),"mimeType":"image/png"})
        final.d["textures"].append({"source":i,"sampler":0})
    final.d["materials"]=[{"doubleSided":True,"pbrMetallicRoughness":
                          {"baseColorTexture":{"index":0},"metallicRoughnessTexture":{"index":2},
                           "metallicFactor":0,"roughnessFactor":1},
                          "normalTexture":{"index":1,"scale":.85}}]
    normal=np.tile((0,1,0),(len(joined),1))
    tangent=np.tile((1,0,0,-1),(len(joined),1))
    attrs={key:final.acc(data,kind) for key,data,kind in (
        ("POSITION",joined,"VEC3"),("NORMAL",normal,"VEC3"),("TEXCOORD_0",uv,"VEC2"),
        ("TANGENT",tangent,"VEC4"))}
    idx=final.acc(indices,"SCALAR",5123)
    final.d["meshes"]=[{"primitives":[{"attributes":attrs,"indices":idx,"material":0}]}]
    destination=output/CORE
    destination.parent.mkdir(parents=True,exist_ok=True)
    final.save(destination)
    crossings=joined[np.array(seams)]
    trimmed=trim_bank_caps(source/BANK,output/BANK,crossings)
    lowered=lower_land_edges(source/LAND,output/LAND,crossings)
    (work/"surface-check.json").write_text(json.dumps({
        "original_geometry_corners_preserved":True,"shared_bank_to_bank_edges":len(seams),
        "water_surface_H":float(joined[0,1]),"minimum":joined.min(0).tolist(),"maximum":joined.max(0).tolist(),
        "triangles":len(indices)//3,"primitives":1,"materials":1,
        "old_caps_removed_from_bank":trimmed,
        "terrain_edge_vertices_lowered":lowered,
        "before_bytes":(source/CORE).stat().st_size+(source/MOUTHS).stat().st_size,
        "after_bytes":destination.stat().st_size,
    },indent=2),encoding="utf-8")


if __name__=="__main__":
    cli=argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--source",type=Path,required=True)
    cli.add_argument("--output",type=Path,required=True)
    cli.add_argument("--work",type=Path,required=True)
    args=cli.parse_args()
    build(args.source,args.output,args.work)
