"""Replace two floating market-alley material patches with a grade-conforming surface."""
import argparse
import io
import json
from pathlib import Path
import sys

import numpy as np
from PIL import Image

HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parent/"scene-r04"))
from build_field_tool_rack import replace_accessor
from build_market_side_counter import BASE, BEARINGS, POSTS, STONE_HALF_X, STONE_HALF_Z, YAW, rotation, supports
from plant_north_courtyards import floor_height
from refinish_work_yards import (GAME, LAYOUT, bilinear, distance_inside, image_view,
                                 read, replace_image, rgb_linear, segment_distance, smooth, soil_noise, srgb, surface)

SCENE=Path("scene_new/static-terrain.glb")
SOURCE=Path("quality_models/market-bridge-plaza.glb")
LAND=Path("quality_models/land.glb")
NODE="market-bridge-plaza"
DENSITY=82
GUTTER=12
FLOAT=.00125
FOOTPRINT=np.array(((65.20,72.37),(65.58,71.89),(67.23,71.72),(68.57,72.35),
                    (68.62,74.09),(67.58,77.02),(66.93,77.44),(65.72,77.36),(65.20,76.62)))
TRACK=((67.27,72.02),(66.59,72.70),(66.23,73.45),(66.23,75.38),(66.64,76.97))
TEXTURE_NAMES=("baseColorTexture","metallicRoughnessTexture","normalTexture")
TAGS="yongchangMarketAlleyGrade"


def cross(a,b):
    return a[...,0]*b[...,1]-a[...,1]*b[...,0]


def area(ring):
    return cross(ring,np.roll(ring,-1,axis=0)).sum()*.5


def clip(tri, ring):
    result=list(tri)
    for a,b in zip(ring,np.roll(ring,-1,axis=0),strict=True):
        clipped=[]
        for old,new in zip(result[-1:]+result[:-1],result,strict=True):
            u=cross(b-a,old-a)
            v=cross(b-a,new-a)
            if (u>=0)!=(v>=0):
                clipped.append(old+(new-old)*(u/(u-v)))
            if v>=0:
                clipped.append(new)
        result=clipped
        if len(result)<3:
            return np.empty((0,2))
    return np.asarray(result)


def weights(xz, triangle):
    x,y,z=triangle
    u,v=y-x,z-x
    a=cross(xz-x,v)/cross(u,v)
    b=cross(u,xz-x)/cross(u,v)
    return np.column_stack((1-a-b,a,b))


def landscape(baseline):
    land=surface.GLB(baseline/LAND if (baseline/LAND).is_file() else GAME/LAND)
    prim,=land.d["meshes"][0]["primitives"]
    ids=land.read(prim["indices"]).reshape(-1,3)
    attr={k:land.read(i) for k,i in prim["attributes"].items()}
    xyz=attr["POSITION"][ids]
    xz=xyz[:,:,[0,2]]
    near=((xz.min(1)<FOOTPRINT.max(0))&(xz.max(1)>FOOTPRINT.min(0))).all(1)
    top=(np.abs(cross(xz[:,1]-xz[:,0],xz[:,2]-xz[:,0]))>1e-9)&(xyz[:,:,1].min(1)>-.03)
    selected=ids[near&top]
    xyz=attr["POSITION"][selected]
    mat=land.d["materials"][prim["material"]]["pbrMetallicRoughness"]
    _,image=image_view(land,mat["baseColorTexture"])
    assert mat.get("metallicFactor")==0 and "baseColorFactor" not in mat
    return xyz,{k:attr[k][selected] for k in ("NORMAL","TEXCOORD_0","COLOR_0")},image[:,:,:3]


def grade(terrain, normals, origin, size):
    ring=FOOTPRINT
    edge=np.roll(ring,-1,axis=0)-ring
    assert (cross(edge,np.roll(edge,-1,axis=0))>0).all()
    vertices=[]
    frames=[]
    for triangle,n in zip(terrain,normals,strict=True):
        keys=triangle[:,[0,2]]
        outline=clip(keys,ring)
        if len(outline)<3 or abs(area(outline))<1e-8:
            continue
        if area(outline)>0:
            outline=outline[::-1]
        for i in range(1,len(outline)-1):
            face=outline[[0,i,i+1]]
            if abs(area(face))<1e-9:
                continue
            fit=weights(face,keys)
            p=fit@triangle
            p[:,1]+=FLOAT
            vertices.extend(p)
            frames.extend(fit@n)
    positions=np.asarray(vertices)
    normals=np.asarray(frames)
    normals/=np.linalg.norm(normals,axis=1)[:,None]
    tangent=np.array((1,0,0))-normals[:,[0]]*normals
    tangent/=np.linalg.norm(tangent,axis=1)[:,None]
    tangent=np.column_stack((tangent,np.full(len(tangent),-1)))
    uv=(positions[:,[0,2]]-origin)*DENSITY/size
    triangles=positions.reshape(-1,3,3)
    projected=sum(abs(area(t[:,[0,2]])) for t in triangles)
    np.testing.assert_allclose(projected,area(FOOTPRINT),rtol=0,atol=1e-5)
    probe=np.concatenate((positions,triangles.mean(1)))
    below=floor_height(terrain,probe[:,[0,2]])
    np.testing.assert_allclose(probe[:,1]-below,FLOAT,rtol=0,atol=.00015)
    return {"POSITION":positions,"NORMAL":normals,"TANGENT":tangent,"TEXCOORD_0":uv}


def underlying(terrain,attrs,albedo,world):
    height=np.full(len(world),-np.inf)
    color=np.empty((len(world),3))
    color[:]=rgb_linear(np.array((126,140,94))/255)
    for i,triangle in enumerate(terrain):
        xz=triangle[:,[0,2]]
        box=((world>=xz.min(0))&(world<=xz.max(0))).all(1)
        pixels=np.flatnonzero(box)
        if not len(pixels):continue
        w=weights(world[pixels],xz)
        y=w@triangle[:,1]
        allowed=(w>=-1e-6).all(1)&(y>=height[pixels])
        if not allowed.any():continue
        target=pixels[allowed]
        height[target]=y[allowed]
        p=w[allowed]
        color[target]=bilinear(albedo,p@attrs["TEXCOORD_0"][i],(33071,33071))*(p@attrs["COLOR_0"][i])
    return color,height


def material(terrain,attrs,albedo,origin,size):
    w,h=size
    shape=(h,w)
    world=origin+(np.indices(shape,dtype=np.float64)[::-1].transpose(1,2,0)+.5).reshape(-1,2)/DENSITY
    base,ground=underlying(terrain,attrs,albedo,world)
    base=base.reshape(h,w,3)
    signed=distance_inside(world,FOOTPRINT).reshape(shape)
    inside=signed>0
    assert np.isfinite(ground[inside.ravel()]).all()
    rng=np.random.default_rng(134377)
    broad,mid,grit,fine=(soil_noise(rng,w,h,step) for step in (52,18,5,2))
    transition=smooth(.006,.50,signed+(mid*.19+grit*.047)*smooth(.04,.38,signed))
    axis=segment_distance(world,TRACK).reshape(shape)
    tread=1-smooth(.26,1.02,axis+mid*.16+grit*.07)
    shoulder=.19*(1-smooth(.6,1.37,axis))*(.48+mid*.73)
    wear=transition*np.clip(tread*.78+shoulder,0,1)
    fine_gravel=np.maximum(.0,grit*.55+fine*.45-.22)
    light=(broad*12+mid*12+grit*7+fine*2+fine_gravel*15)
    earth=(np.array((151,136,111))+light[...,None]
          -np.maximum(0,mid*.60+broad*.31)[...,None]*15)
    rgb=base+(rgb_linear(np.clip(earth/255,0,1))-base)*wear[...,None]
    rocky_height=np.zeros(shape)
    rock=np.zeros(shape)
    tonal=np.zeros(shape)
    # Irregular stones sit only at the street mouth. The middle of the lane is packed earth.
    for row,z in enumerate((72.15,72.44,72.75,73.05)):
        for i,x in enumerate((66.30,66.65,67.0,67.37,67.68)):
            if row==3 and i in (0,2,4) or row==2 and i==4:
                continue
            x+=rng.uniform(-.073,.073)-row*.093
            zc=z+rng.uniform(-.039,.038)
            angle=rng.uniform(-.15,.15)
            dx,dz=(world-[x,zc]).T
            u=(dx*np.cos(angle)+dz*np.sin(angle))/rng.uniform(.12,.18)
            v=(dz*np.cos(angle)-dx*np.sin(angle))/rng.uniform(.10,.145)
            implicit=1-(np.abs(u)**3+np.abs(v)**3).reshape(shape)**(1/3)
            edge=implicit+mid*.14+grit*.10
            coverage=smooth(-.15,.09,edge)*(.96-.13*row)*transition
            active=coverage>rock
            rock[active]=coverage[active]
            tonal[active]=rng.uniform(-16,9)
            rocky_height=np.maximum(rocky_height,smooth(-.15,.27,edge)*.33*transition)
    stone_rgb=np.array((156,148,131))+(tonal+mid*13+grit*9+fine*6)[...,None]
    rgb+=(rgb_linear(np.clip(stone_rgb/255,0,1))-rgb)*rock[...,None]
    bump=((.21*grit+.095*fine+.16*mid+fine_gravel*.21)*wear)+rocky_height
    dz,dx=np.gradient(bump)
    normal=np.stack((-dx*.94,-dz*.94,np.ones_like(dx)),axis=-1)
    normal/=np.linalg.norm(normal,axis=-1,keepdims=True)
    orm=np.empty(shape+(3,),dtype=np.uint8)
    orm[:]=255,230,0
    orm[:,:,1]=np.rint(230+wear*(5+grit*9)-rock*(19+grit*8)).astype(np.uint8)
    pack=lambda col:np.rint(np.clip(col,0,1)*255).astype(np.uint8)
    color=pack(srgb(np.maximum(rgb,0)))
    np.testing.assert_array_equal(color[~inside],pack(srgb(np.maximum(base[~inside],0))))
    return (color,orm,pack((normal+1)*.5)),{"tread_texels":int((wear>.4).sum()),
        "stone_texels":int((rock>.3).sum()),"boundary_texels_identical_to_base":int((~inside).sum())}


def image_slot(file, image, sampler):
    view=io.BytesIO()
    Image.fromarray(image).save(view,format="PNG",compress_level=6)
    img=file.d.setdefault("images",[])
    img.append({"bufferView":file.view(view.getvalue()),"mimeType":"image/png"})
    tex=file.d.setdefault("textures",[])
    tex.append({"source":len(img)-1,"sampler":sampler})
    return {"index":len(tex)-1}


def write_surface(file, prim, attributes, pages, reuse_base):
    sampler=len(file.d.setdefault("samplers",[]))
    file.d["samplers"].append({"magFilter":9729,"minFilter":9987,"wrapS":33071,"wrapT":33071})
    material=file.d["materials"][prim["material"]]
    pbr=material["pbrMetallicRoughness"]
    if reuse_base:
        color=pbr["baseColorTexture"]
        view,_=image_view(file,color)
        data=io.BytesIO()
        Image.fromarray(pages[0]).save(data,format="PNG",compress_level=6)
        replace_image(file,view,data.getvalue())
        file.d["textures"][color["index"]]["sampler"]=sampler
    else:
        pbr["baseColorTexture"]=image_slot(file,pages[0],sampler)
    pbr["metallicRoughnessTexture"]=image_slot(file,pages[1],sampler)
    material["normalTexture"]=image_slot(file,pages[2],sampler)
    pbr.update(roughnessFactor=1,metallicFactor=0)
    prim.pop("indices",None)
    prim["attributes"]={k:file.acc(v,f"VEC{v.shape[1]}") for k,v in attributes.items()}


def save(file, target):
    target.parent.mkdir(parents=True,exist_ok=True)
    file.save(target)


def accessors(file, primitive):
    return {name:file.read(i) for name,i in primitive["attributes"].items()}


def fit(baseline,output):
    xyz,attrs,albedo=landscape(baseline)
    origin=FOOTPRINT.min(0)-GUTTER/DENSITY
    size=np.ceil((FOOTPRINT.max(0)-origin)*DENSITY+GUTTER).astype(int)
    input_attrs=grade(xyz,attrs["NORMAL"],origin,size)
    pages,stats=material(xyz,attrs,albedo,origin,size)
    static=surface.GLB(baseline/SCENE)
    old=surface.GLB(baseline/SCENE)
    mesh_id,=[n["mesh"] for n in static.d["nodes"] if n.get("name")==NODE]
    prim,=static.d["meshes"][mesh_id]["primitives"]
    previous=accessors(static,prim)["POSITION"]
    assert (distance_inside(previous[:,[0,2]],FOOTPRINT)>=-1e-6).all(), "Footprint clips historical paving"
    assert len([p for m in static.d["meshes"] for p in m["primitives"] if p["material"]==prim["material"]])==1
    tex=pbr_albedo(static,prim)
    assert len([m for m in static.d["materials"] if m["pbrMetallicRoughness"].get("baseColorTexture")==tex])==1
    write_surface(static,prim,input_attrs,pages,reuse_base=True)
    static.d["asset"].setdefault("extras",{})[TAGS]=1
    save(static,output/SCENE)
    new=surface.GLB(output/SCENE)
    for i,m in enumerate(old.d["meshes"]):
        if i==mesh_id:continue
        assert new.d["meshes"][i]==m
        for p in m["primitives"]:
            for idx in [*p["attributes"].values(),*([p["indices"]] if "indices" in p else [])]:
                np.testing.assert_array_equal(old.read(idx),new.read(idx))
            descriptor=pbr_albedo(old,p)
            np.testing.assert_array_equal(image_view(old,descriptor)[1],image_view(new,descriptor)[1])
    single=surface.GLB()
    primitive={"material":0,"attributes":{}}
    single.d["asset"]["generator"]="Yongchang surveyed market alley"
    single.d["materials"]=[{"pbrMetallicRoughness":{},"doubleSided":True}]
    single.d["meshes"]=[{"primitives":[primitive]}]
    single.d["nodes"]=[{"mesh":0,"name":NODE}]
    write_surface(single,primitive,input_attrs,pages,reuse_base=False)
    save(single,output/SOURCE)
    for name,index in primitive["attributes"].items():
        np.testing.assert_array_equal(single.read(index),new.read(prim["attributes"][name]))
    for a,b in zip(material_slots(single,primitive),material_slots(new,prim),strict=True):
        np.testing.assert_array_equal(image_view(single,a)[1],image_view(new,b)[1])
    removed=remove_court(baseline,output)
    foot=check_shelf(xyz,input_attrs["POSITION"].reshape(-1,3,3),removed)
    return {"old_layout_tiles_removed":2,"old_plaza_faces":6,"alley_faces":len(input_attrs["POSITION"])//3,
            "world_area_H2":area(FOOTPRINT),"lift_over_land_H":FLOAT,"texture_size":size.tolist(),
            "static_mesh_parts":sum(len(m["primitives"]) for m in static.d["meshes"]),
            "nearby_shelf":foot,**stats}


def pbr_albedo(model,prim):
    return model.d["materials"][prim["material"]]["pbrMetallicRoughness"]["baseColorTexture"]


def material_slots(model,prim):
    mat=model.d["materials"][prim["material"]]
    return (mat["pbrMetallicRoughness"]["baseColorTexture"],mat["pbrMetallicRoughness"]["metallicRoughnessTexture"],
            mat["normalTexture"])


def remove_court(baseline,output):
    batch=surface.GLB(baseline/LAYOUT)
    before=surface.GLB(baseline/LAYOUT)
    floor,props=batch.d["meshes"][0]["primitives"]
    original=accessors(batch,floor)
    xyz=original["POSITION"].reshape(-1,3,3)
    plot,=[v for v in read("layout-r01.json")["plots"] if v["id"]=="02-3"]
    polygon=np.asarray(plot["polygon"])
    mask=(np.linalg.norm(xyz[:,:,None,[0,2]]-polygon,axis=3)<1.e-5).any(axis=2).all(axis=1)
    selected=mask&(abs(xyz[:,:,1]-.018)<1e-6).all(axis=1)
    assert int(selected.sum())==2
    assert (distance_inside(xyz[selected][:,:,[0,2]].reshape(-1,2),FOOTPRINT)>0).all()
    for k,accessor in floor["attributes"].items():
        replace_accessor(batch,accessor,original[k][~np.repeat(selected,3)])
    batch.d["asset"].setdefault("extras",{})[TAGS]=1
    save(batch,output/LAYOUT)
    saved=surface.GLB(output/LAYOUT)
    for index in props["attributes"].values():
        np.testing.assert_array_equal(saved.read(index),before.read(index))
    for k,idx in floor["attributes"].items():
        np.testing.assert_array_equal(saved.read(idx),original[k][~np.repeat(selected,3)])
    return xyz[selected]


def check_shelf(land,grade_faces,old_tiles):
    report={}
    heights=supports()
    for idx,(x,z) in enumerate(((x,z) for x in POSTS for z in BEARINGS),1):
        points=np.array([(x+u,0,z+v) for u in np.linspace(-STONE_HALF_X,STONE_HALF_X,9)
                                      for v in np.linspace(-STONE_HALF_Z,STONE_HALF_Z,9)])@rotation(YAW)+BASE
        xy=points[:,[0,2]]
        land_height=floor_height(land,xy)
        old=np.maximum(land_height,floor_height(old_tiles,xy))
        new=np.maximum(land_height,floor_height(grade_faces,xy))
        sole=heights[x,z]["sole"]
        assert (new-sole>=0).all() and (new-sole<.007).all(),(idx,sole,new)
        report[str(idx)]={"old_tile_samples":int((old-land_height>.01).sum()),
                          "max_overlap_before_H":float(max(old-sole)),"max_overlap_after_H":float(max(new-sole))}
    return report


if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--baseline",type=Path,default=GAME)
    parser.add_argument("--output",type=Path,required=True)
    args=parser.parse_args()
    assert args.baseline.resolve()!=args.output.resolve()
    data=fit(args.baseline,args.output)
    text=json.dumps(data,indent=2)+"\n"
    (args.output.parent/"grade-geometry.json").write_text(text,encoding="utf8")
    print(text)
