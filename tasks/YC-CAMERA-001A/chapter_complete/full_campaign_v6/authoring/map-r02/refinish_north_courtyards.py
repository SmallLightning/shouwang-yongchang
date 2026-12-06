"""Give the surveyed north courtyards, vegetable beds and apron one continuous finish."""
import argparse
import io
import json
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

from refinish_work_yards import (
    GAME, GUARD, LAYOUT, allocate, bilinear, channels, distance_inside, image_view,
    land_color, read, replace_image, rgb_linear, segment_distance, set_float_accessor,
    sample_underlay, smooth, soil_noise, srgb, surface, underlay_groups,
)

SOURCE = {
    "west-yard": ("03-1", "03-3", "C1"),
    "east-yard": ("03-2", "03-5", "C2"),
    "west-bed": ("03-4",),
}
BED_ROWS = {"03-4": .074, "03-5": -.16}
PATHS = {
    "west-yard": ((85.08, 34.45), (85.46, 32.49), (85.42, 30.82), (85.28, 29.43)),
    "east-yard": ((95.15, 36.37), (95.68, 34.69), (96.05, 33.3), (96.15, 32.01), (94.30, 31.19), (94.14, 29.28)),
}
CONTACTS = {
    "west-yard": tuple((85.5 + x, 29.52 + z) for x in (-2.015, 2.015) for z in (-1.07, 1.07)),
    "east-yard": tuple((96.3 + x * np.cos(np.deg2rad(8)), 30.6 + x * np.sin(np.deg2rad(8)))
                      for x in (-1.485, 0, 1.485)),
}


def polygons():
    plots = {p["id"]: np.asarray(p["polygon"]) for p in read("layout-r01.json")["plots"]}
    for surface_spec in read("layout-r02-additions.json")["surfaces"]:
        if surface_spec["id"] in ("C1", "C2"):
            plots[surface_spec["id"]] = np.asarray(surface_spec["polygon"])
    return plots


def survey_faces(xyz, plots):
    result = {}
    for names in SOURCE.values():
        for name in names:
            polygon = plots[name]
            matches = (np.linalg.norm(xyz[:, :, None, [0, 2]] - polygon, axis=3) < 1e-5).any(2).all(1)
            height = .034 if name in ("C1", "C2") else .018
            matches &= np.all(np.abs(xyz[:, :, 1] - height) < 1e-6, axis=1)
            assert matches.sum() == len(polygon)-2, (name, int(matches.sum()))
            result[name] = matches
    assert np.max(np.sum(list(result.values()),axis=0)) == 1
    return result


def inside_layer(world, shape, polygon, width, waviness):
    signed = distance_inside(world, polygon).reshape(shape)
    perturbed = signed + waviness*smooth(0., .24, signed)
    return smooth(.0, width, perturbed), signed


def project_stone(world, shape, xyz, old_uv, pages, ids):
    """Project the original sandstone UV onto world XZ at the actual apron vertices."""
    colors = np.zeros(shape+(3,),dtype=np.float64)
    for triangle, uv in zip(xyz[ids][:, :, [0, 2]], old_uv[ids],strict=True):
        a,b,c=triangle
        axis0=b-a
        axis1=c-a
        det=axis0[0]*axis1[1]-axis0[1]*axis1[0]
        rx,rz=(world-a).T
        s=(rx*axis1[1]-rz*axis1[0])/det
        t=(axis0[0]*rz-axis0[1]*rx)/det
        inside=(s>=-1e-6)&(t>=-1e-6)&(s+t<=1+1e-6)
        coords=uv[0]+s[inside,None]*(uv[1]-uv[0])+t[inside,None]*(uv[2]-uv[0])
        colors.reshape(-1,3)[inside]=bilinear(pages,coords,(10497,10497))
    return colors


def render(chart, polygons, world, shape, seed, land, land_attr, terrain, atlas_source, density):
    h,w=shape
    rng=np.random.default_rng(seed)
    broad, mid, grit, fine=(soil_noise(rng,w,h,step) for step in (56,16,5,2))
    waviness=mid*.31+grit*.10
    pos=np.column_stack((world[:,0],np.zeros(len(world)),world[:,1]))
    base,_,_=land_color(land,land_attr,pos)
    material, stone=sample_underlay(world,world[0]-.5/density,shape,base,terrain,density=density)
    rough=np.where(stone,220.,236.)
    micro=np.zeros(shape)
    masks={}
    if chart in PATHS:
        key="03-1" if chart=="west-yard" else "03-2"
        skirt,signed=inside_layer(world,shape,polygons[key],.67 if chart=="west-yard" else .61,waviness)
        walk=segment_distance(world,PATHS[chart]).reshape(shape)
        wear=np.exp(-.5*(walk/(.36+mid*.13))**2)
        warmth=np.array((161,139,109) if chart=="west-yard" else (145,128,100))
        weather=broad*15+mid*13+grit*9+fine*3
        grain=np.maximum(grit*.65+fine*.35-.17,0)*(1-.64*wear)
        shade=np.zeros(shape)
        for x,z in CONTACTS[chart]:
            dist=(world[:,0]-x)**2+(world[:,1]-z)**2
            shade=np.maximum(shade,np.exp(-dist.reshape(shape)/.040))
        if chart=="west-yard":
            beneath,_=inside_layer(world,shape,polygons["03-3"],.53,waviness)
            shade=shade*.57+beneath*.35
        damp=np.maximum(0,broad*.90+mid*.45)
        soil=warmth+weather[...,None]+wear[...,None]*np.array((7,5,2))-damp[...,None]*9
        soil+=32*grain[...,None]-shade[...,None]*np.array((19,17,13))
        if chart=="west-yard":
            hard,hard_dist=inside_layer(world,shape,polygons["C1"],.57,waviness)
            soil+=hard[...,None]*np.array((13,11,7))
            masks["C1"]=(hard_dist,hard)
        feather=skirt*np.where(stone,0.,1.)
        material=material+(rgb_linear(np.clip(soil/255,0,1))-material)*feather[...,None]
        rough+=feather*(240+grit*8-wear*8-rough)
        micro+=feather*((mid*.15+grit*.155+fine*.055)*(1-wear*.46)+grain*.12)
        masks[key]=(signed,feather)
    bed="03-5" if chart=="east-yard" else "03-4" if chart=="west-bed" else None
    if bed:
        beds,dist=inside_layer(world,shape,polygons[bed],.37,waviness*.74)
        p=polygons[bed].mean(0)
        angle=BED_ROWS[bed]
        lateral=(world[:,1]-p[1])-angle*(world[:,0]-p[0])
        center=np.array((-.58,0,.58))
        distance=np.min(np.abs(lateral[:,None]-center),axis=1).reshape(shape)
        crest=np.exp(-.5*(distance/(.139+mid*.038))**2)
        cap=smooth(.12,.43,dist+mid*.16)
        ridges=crest*cap*(1+grit*.14)
        shade=smooth(.09,.38,distance)
        soil=(np.array((115,94,70))+(broad*14+mid*12+grit*9+fine*4)[...,None]
              +ridges[...,None]*np.array((20,17,12))-shade[...,None]*np.array((7,6,4)))
        material+=(rgb_linear(np.clip(soil/255,0,1))-material)*beds[...,None]
        rough+=beds*(225+mid*12+grit*6-rough)
        micro+=beds*(ridges*.43+mid*.125+grit*.11)
        masks[bed]=(dist,beds)
    if chart=="east-yard":
        apron,distance=inside_layer(world,shape,polygons["C2"],.31,waviness*.68)
        existing=project_stone(world,shape,*atlas_source)
        grit_and_loam=1-smooth(.12,.63,distance+mid*.29)
        weather=1+(mid*.09+grit*.043+fine*.015)-.13*grit_and_loam
        stone_finish=np.clip(existing*weather[...,None],0,1)
        material+=(stone_finish-material)*apron[...,None]
        rough+=apron*(218+broad*8+fine*5-rough)
        micro=(1-apron)*micro+apron*(grit*.09+fine*.065)
        masks["C2"]=(distance,apron)
    dz,dx=np.gradient(micro)
    normals=np.stack((-dx*.82,-dz*.82,np.ones_like(dx)),axis=-1)
    normals/=np.linalg.norm(normals,axis=-1,keepdims=True)
    orm=np.empty(shape+(3,),dtype=np.uint8)
    orm[:]=255,235,0
    orm[:,:,1]=np.rint(np.clip(rough,0,255)).astype(np.uint8)
    base=np.rint(np.clip(srgb(np.maximum(material,0)),0,1)*255).astype(np.uint8)
    norms=np.rint(np.clip((normals+1)*127.5,0,255)).astype(np.uint8)
    measures={key:{"material_pixels": int(np.count_nonzero(mask>.75)),
                   "protected_boundary_pixels":int(np.count_nonzero((dist<=0)&(mask==0)))}
              for key,(dist,mask) in masks.items()}
    return (base,orm,norms),measures


def atlas_layout(occupancy, plots):
    options=(60, 52, 44, 36, 30)
    for density in options:
        mask=occupancy.copy()
        result={}
        try:
            for chart,names in SOURCE.items():
                cloud=np.concatenate([plots[n] for n in names])
                origin=cloud.min(0)-GUARD/density
                wh=(2*np.ceil(((cloud.max(0)-origin)*density+GUARD)/2)).astype(int)
                xy=allocate(mask,*wh)
                result[chart]=(origin,wh,xy)
        except ValueError:
            continue
        return density,result
    raise ValueError("Existing atlas has no room for the courtyard UV islands")


def patch(baseline,output):
    src=baseline/LAYOUT
    baseline_batch=surface.GLB(src)
    modified=surface.GLB(src)
    tags=modified.d["asset"].setdefault("extras",{})
    assert "yongchangNorthCourtyards" not in tags
    tags["yongchangNorthCourtyards"]=1
    terrain, props=baseline_batch.d["meshes"][0]["primitives"]
    attrs=terrain["attributes"]
    xyz=baseline_batch.read(attrs["POSITION"]).reshape(-1,3,3)
    old_uv=baseline_batch.read(attrs["TEXCOORD_0"]).reshape(-1,3,2).copy()
    uv=old_uv.copy()
    locations=polygons()
    faces=survey_faces(xyz,locations)
    selected=np.any(list(faces.values()),axis=0)
    ground=surface.GLB(GAME/"quality_models/land.glb")
    _,land_attr=channels(ground)
    full=surface.GLB(GAME/"scene_new/static-terrain.glb")
    groups=list(underlay_groups(baseline_batch,full))
    prior=groups[0]
    # Keep the changed and unchanged meshes separate in the underlay projection.
    flat=(np.ptp(xyz[:,:,1],axis=1)<.004)&(xyz[:,:,1].max(axis=1)<.0335)
    groups[0]=tuple(v[~selected[flat]] if k in (0,1,3) else v for k,v in enumerate(prior))
    material=modified.d["materials"][terrain["material"]]
    pbr=material["pbrMetallicRoughness"]
    images=[image_view(modified,part) for part in (pbr["baseColorTexture"],pbr["metallicRoughnessTexture"],material["normalTexture"])]
    w,h=images[0][1].shape[1::-1]
    pixels=np.array((w,h))
    occupancy=Image.new("L",(w,h))
    draw=ImageDraw.Draw(occupancy)
    for tri in old_uv:
        draw.polygon([tuple(v) for v in tri*pixels-.5],fill=255)
    occupancy=occupancy.filter(ImageFilter.MaxFilter(2*GUARD+1))
    density,charts=atlas_layout(occupancy,locations)
    source=(xyz,old_uv,images[0][1][:,:,:3].copy(),faces["C2"])
    original_images=[image.copy() for _,image in images]
    bake={}
    for i,(chart,(origin,wh,xy)) in enumerate(charts.items()):
        tw,th=wh
        x,y=xy
        world=origin+(np.indices((th,tw),dtype=np.float32)[::-1].transpose(1,2,0)+.5).reshape(-1,2)/density
        pages,measures=render(chart,locations,world,(th,tw),519+i,ground,land_attr,groups,source,density)
        for data,(_,atlas) in zip(pages,images,strict=True):
            ah,aw=atlas.shape[:2]
            dx,dy=w//aw,h//ah
            assert w%aw==h%ah==0 and x%dx==y%dy==tw%dx==th%dy==0
            if dx!=1 or dy!=1:
                data=np.asarray(Image.fromarray(data).resize((tw//dx,th//dy),Image.Resampling.BOX))
            atlas[y//dy:(y+th)//dy,x//dx:(x+tw)//dx,:3]=data
        ids=np.any([faces[key] for key in SOURCE[chart]],axis=0)
        uv[ids]=((xyz[ids][:,:,[0,2]]-origin)*density+np.array(xy))/pixels
        bake[chart]={"density_pixels_per_H":density,"atlas_xy_px":list(xy),
                     "atlas_wh_px":wh.tolist(),"triangles":int(ids.sum()),"surfaces":measures}
    set_float_accessor(modified,attrs["TEXCOORD_0"],uv.reshape(-1,2))
    for view,image in images:
        encoded=io.BytesIO()
        Image.fromarray(image).save(encoded,format="PNG",compress_level=6)
        replace_image(modified,view,encoded.getvalue())
    target=output/LAYOUT
    target.parent.mkdir(parents=True,exist_ok=True)
    modified.save(target)
    model=surface.GLB(target)
    assert len(model.d["meshes"][0]["primitives"])==2
    for channel,index in attrs.items():
        a,b=baseline_batch.read(index),model.read(index)
        if channel=="TEXCOORD_0":
            np.testing.assert_array_equal(a[~np.repeat(selected,3)],b[~np.repeat(selected,3)])
        else:
            np.testing.assert_array_equal(a,b)
    for index in props["attributes"].values():
        np.testing.assert_array_equal(baseline_batch.read(index),model.read(index))
    for k,texture in enumerate((pbr["baseColorTexture"],pbr["metallicRoughnessTexture"],material["normalTexture"])):
        _,page=image_view(model,texture)
        old=original_images[k]
        ah,aw=page.shape[:2]
        dx,dy=w//aw,h//ah
        keep=np.ones((ah,aw),dtype=bool)
        for _,(tw,th),(x,y) in charts.values():
            keep[y//dy:(y+th)//dy,x//dx:(x+tw)//dx]=False
        np.testing.assert_array_equal(old[keep],page[keep])
    return {"charts":bake,"selected_faces":int(selected.sum()),"draw_primitives":2,
            "before_bytes":src.stat().st_size,"after_bytes":target.stat().st_size,
            "terrain_positions_normals_tangents_and_all_props_unchanged":True}


if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--baseline",type=Path,default=GAME)
    parser.add_argument("--output",type=Path,required=True)
    args=parser.parse_args()
    assert args.baseline.resolve()!=args.output.resolve()
    metrics=patch(args.baseline,args.output)
    text=json.dumps(metrics,indent=2)+"\n"
    (args.output.parent/"mesh-and-atlas-check.json").write_text(text,encoding="utf8")
    print(text)
