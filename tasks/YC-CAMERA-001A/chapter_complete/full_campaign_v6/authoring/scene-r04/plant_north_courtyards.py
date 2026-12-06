"""Plant the surveyed north garden rows with the existing baked green-leaf meshes."""
import argparse
import io
import json
from pathlib import Path
import sys

import numpy as np
from PIL import Image

sys.path.insert(0, str(Path(__file__).resolve().parents[1]/"map-r02"))
from build_field_tool_rack import BATCH, GAME, image_view, replace_accessor, replace_image, rotation, surface
from refinish_north_courtyards import BED_ROWS, polygons
from refinish_work_yards import distance_inside, read, segment_distance

COMPONENTS = [(x,z) for x in (-.300,0,.300) for z in (-.236,.236)]
BRANCH = (3,1)
SLOT = {1:(8,8),2:(264,8)}
CHART = 240
APRON_APPROACH = ((95.23,37.1),(95.30,35.22),(96.04,33.98),(96.30,32.18))
SHELTER_APPROACH = ((85.5,34.76),(85.5,32.64),(85.5,30.48),(85.5,28.42))
FENCE_APPROACHES = (
    ((94.17,31.59),(94.15,30.55),(94.04,29.70)),
    ((98.51,31.22),(98.42,30.38),(98.35,29.34)),
)


def leaf_sources(root):
    """Divide the original six rosettes by their measured root coordinates."""
    files={}
    plants={}
    for stage in SLOT:
        src=root/f"scene_new/garden/greens-{stage}.glb"
        model=surface.GLB(src)
        mesh,=model.d["meshes"]
        prim,=mesh["primitives"]
        assert "indices" not in prim and not prim.get("mode")
        source={key:model.read(index) for key,index in prim["attributes"].items()}
        verts=source["POSITION"].reshape(-1,3,3)
        centers=verts[:,:,[0,2]].mean(axis=1)
        nearest=np.argmin(np.linalg.norm(centers[:,None,:]-COMPONENTS,axis=2),axis=1)
        samples=[]
        for i,(x,z) in enumerate(COMPONENTS):
            mask=np.repeat(nearest==i,3)
            assert mask.sum() == (84 if stage==1 else 144)*3
            attributes={key:data[mask].copy() for key,data in source.items()}
            pos=attributes["POSITION"]
            y=pos[:,1].min()
            pos-=np.array((x,y,z))
            assert abs(float(y)-.122)<.0001
            samples.append(attributes)
        files[stage]=(model,prim)
        plants[stage]=samples
    return files,plants


def floor_height(triangles, points):
    a=triangles[:,0]
    b=triangles[:,1]-a
    c=triangles[:,2]-a
    det=b[:,0]*c[:,2]-b[:,2]*c[:,0]
    assert (abs(det)>1e-10).all()
    x,z=np.asarray(points).T[:,:,None]
    rx=x-a[:,0]
    rz=z-a[:,2]
    u=(rx*c[:,2]-rz*c[:,0])/det
    v=(b[:,0]*rz-b[:,2]*rx)/det
    inside=(u>=-1e-6)&(v>=-1e-6)&(u+v<=1+1e-6)
    return np.max(np.where(inside,a[:,1]+u*b[:,1]+v*c[:,1],-np.inf),axis=1)


def plant_beds(terrain,variants):
    plots=polygons()
    mask=(np.ptp(terrain[:,:,1],axis=1)<.004)
    grass=terrain[mask]
    areas={}
    planted=[]
    routes=(APRON_APPROACH,SHELTER_APPROACH,*FENCE_APPROACHES)
    lane,=(p for p in read("layout-r01.json")["new_paths"] if p["id"]=="lane-north")
    side_limits=((np.asarray(lane["points"]),lane["width"]/2),*((route,.31) for route in routes))
    entries=[]
    canopy=[]
    for i,(bed,angle) in enumerate(BED_ROWS.items()):
        rng=np.random.default_rng(611+i)
        poly=plots[bed]; mid=poly.mean(0)
        mins=np.min(poly,axis=0); maxs=np.max(poly,axis=0)
        interval=.40 if bed=="03-5" else .47
        rows=[]
        for row,offset in enumerate((-.58,0,.58)):
            row_count=0
            for number,x in enumerate(np.arange(mins[0]+.22+(.08 if row%2 else 0), maxs[0]-.18, interval)):
                along=x+rng.uniform(-.062,.062)
                across=mid[1]+angle*(along-mid[0])+offset+rng.uniform(-.053,.053)
                center=np.array([along,across])
                period=3 if bed=="03-5" else 6
                stage=2 if (i+2*row+number)%period==0 else 1
                component=(i*4+number+2*row)%6
                scale=rng.uniform(.98,1.33) if stage==1 else rng.uniform(1.12,1.42)
                yaw=float(rng.uniform(-180,180))
                turn=rotation(yaw)
                template=variants[stage][component]
                geometry=(template["POSITION"]*scale)@turn
                radius=np.linalg.norm(geometry[:,[0,2]],axis=1).max()
                if any(np.linalg.norm(center-point)-radius-span<.015 for point,span in canopy):
                    continue
                vertices=geometry[:,[0,2]]+center
                boundary=distance_inside(vertices,poly).min()
                if boundary<.063 or distance_inside(vertices,plots["C2"]).max()>-.11:
                    continue
                if any(segment_distance(vertices, path).min()<clearance for path,clearance in side_limits):
                    continue
                y=float(floor_height(grass,center[None,:])[0])
                support=floor_height(grass,vertices)
                if not np.isfinite(y) or abs(y-.018)>1e-6 or not (abs(support-y)<.000002).all():
                    continue
                world=geometry+np.array((along,y,across))
                texel=(template["TEXCOORD_0"]*CHART+SLOT[stage][0:2])/512
                uv=(texel+BRANCH)/(4,2)
                tangent=template["TANGENT"].copy()
                tangent[:,:3]=tangent[:,:3]@turn
                planted.append({"POSITION":world, "TEXCOORD_0":uv,
                                "NORMAL":template["NORMAL"]@turn,"TANGENT":tangent})
                row_count+=1
                canopy.append((center,radius))
                entries.append({"bed":bed,"row":row+1,"stage":stage,"part":component+1,
                    "center":[float(along),y,float(across)],"scale":float(scale),"yaw":yaw,
                    "bed_edge_clearance_H":float(boundary),
                    "apron_clearance_H":float(-distance_inside(vertices,plots["C2"]).max()),
                    "lane_clearance_H":float(segment_distance(vertices,lane["points"]).min()-lane["width"]/2),
                    "walk_clearance_H":float(min(segment_distance(vertices,route).min() for route in routes)),
                    "height_H":float(world[:,1].max()-y)})
            rows.append(row_count)
        assert all(n>=3 for n in rows), (bed,rows)
        areas[bed]=rows
    gap=min(float(np.linalg.norm(a-b)-r-s) for i,(a,r) in enumerate(canopy) for b,s in canopy[:i])
    return planted,{"rows":areas,"plants":entries,"min_canopy_clearance_H":gap}


def material_slots(model,part):
    mat=model.d["materials"][part["material"]]
    pbr=mat["pbrMetallicRoughness"]
    return (pbr["baseColorTexture"],pbr["metallicRoughnessTexture"],mat["normalTexture"])


def fill_atlas(file, props, sources):
    for idx, info in enumerate(material_slots(file,props)):
        view,page=image_view(file,info)
        h,w=page.shape[:2]
        assert h%2==0 and w%4==0
        tw,th=w//4,h//2
        column,row=BRANCH
        part=np.s_[row*th:(row+1)*th,column*tw:(column+1)*tw]
        prior=page.copy()
        tile=page[part].copy()
        for stage,(src,primitive) in sources.items():
            _,pixels=image_view(src,material_slots(src,primitive)[idx])
            if idx==0:
                color=pixels.astype(np.float32)
                luma=color@np.array((.25,.60,.15),dtype=np.float32)
                pixels=np.rint(np.clip((color*.92+luma[...,None]*.08)*(.98,.98,.95),0,255)).astype(np.uint8)
            x,z=SLOT[stage]
            x,nx=round(x*tw/512),round(CHART*tw/512)
            z,nz=round(z*th/512),round(CHART*th/512)
            guard=tw//128
            image=np.asarray(Image.fromarray(pixels).resize((nx,nz),Image.Resampling.BOX))
            image=np.pad(image,((guard,guard),(guard,guard),(0,0)),mode="edge")
            tile[z-guard:z+nz+guard,x-guard:x+nx+guard]=image
        page[part]=tile
        data=io.BytesIO()
        Image.fromarray(page).save(data,format="PNG",compress_level=6)
        replace_image(file,view,data.getvalue())
        _,updated=image_view(file,info)
        outside=np.ones((h,w),dtype=bool)
        outside[part]=False
        np.testing.assert_array_equal(updated[outside],prior[outside])


def patch(baseline,output):
    batch=surface.GLB(baseline/BATCH)
    prior=surface.GLB(baseline/BATCH)
    tags=batch.d["asset"].setdefault("extras",{})
    assert tags.get("yongchangNorthCourtyards")==1 and "yongchangNorthCourtyardGreens" not in tags
    tags["yongchangNorthCourtyardGreens"]=1
    floor,props=batch.d["meshes"][0]["primitives"]
    terrain=batch.read(floor["attributes"]["POSITION"]).reshape(-1,3,3)
    files,variants=leaf_sources(GAME)
    patches,record=plant_beds(terrain,variants)
    existing=batch.read(props["attributes"]["TEXCOORD_0"])
    placement=existing*(4,2)
    used=(placement>=BRANCH)&(placement<np.array(BRANCH)+1)
    assert not used.all(axis=1).any()
    count=len(existing)
    for name,index in props["attributes"].items():
        vertices=np.concatenate([batch.read(index),*(variant[name] for variant in patches)])
        replace_accessor(batch,index,vertices)
    fill_atlas(batch,props,files)
    p=output/BATCH
    p.parent.mkdir(parents=True,exist_ok=True)
    batch.save(p)
    saved=surface.GLB(p)
    assert len(saved.d["meshes"][0]["primitives"])==2
    for index in props["attributes"].values():
        np.testing.assert_array_equal(saved.read(index)[:count],prior.read(index))
    for index in floor["attributes"].values():
        np.testing.assert_array_equal(saved.read(index),prior.read(index))
    for info in material_slots(saved,floor):
        np.testing.assert_array_equal(image_view(saved,info)[1],image_view(prior,info)[1])
    added=len(saved.read(props["attributes"]["POSITION"]))-count
    record.update({"render_primitives":2,"added_triangles":added//3,"before_bytes":(baseline/BATCH).stat().st_size,
                   "after_bytes":p.stat().st_size,"bed_materials_and_existing_props_identical":True})
    return record


if __name__=="__main__":
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--baseline",type=Path,default=GAME)
    ap.add_argument("--output",type=Path,required=True)
    args=ap.parse_args()
    assert args.baseline.resolve()!=args.output.resolve()
    metrics=patch(args.baseline,args.output)
    (args.output.parent/"plant-layout-and-geometry.json").write_text(json.dumps(metrics,indent=2)+"\n",encoding="utf-8")
    print({k:v for k,v in metrics.items() if k!="plants"}, len(metrics["plants"]))
