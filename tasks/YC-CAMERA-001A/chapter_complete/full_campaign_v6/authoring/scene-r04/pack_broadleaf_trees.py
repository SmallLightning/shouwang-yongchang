"""Install measured tree templates without changing scene anchors or unrelated draw data."""
import argparse
from collections import Counter
from pathlib import Path
import json
import math
import shutil

import numpy as np

import bake_canopy_camera as camera
import bake_tree_collision as trunks
from build_overview_batches import emit
from pack_river_reeds import BankSurface
from pack_shore_stones import GLB, attach_material, attribute_ids, compact, components, first, indices, vertices


GAME=camera.GAME
XZ=[0,2]
NEAR=Path("scene_new/static-decor.glb")
WIDE=Path("scene_new/overview-static-decor.glb")
SINGLE=Path("scene_new/94-canopy-tree-color.glb")
LOD_CAP=510


def part_geometry(attributes,faces):
    points=attributes["POSITION"]
    clusters=components(points,faces)
    return [np.unique(points[faces[clusters==i]].reshape(-1,3),axis=0) for i in np.unique(clusters)]


def read_library(path):
    model=GLB(path)
    templates={}
    for node in model.d["nodes"]:
        assert not {"translation","rotation","matrix","scale"} & node.keys(),node
        primitive,=model.d["meshes"][node["mesh"]]["primitives"]
        attributes,faces=vertices(model,primitive),indices(model,primitive)
        key=int(node["name"].split("_")[-1].split(".")[0])
        templates[key]=(attributes,faces,part_geometry(attributes,faces))
    assert set(templates)=={0,1,2}
    return model,templates


def rotation(yaw):
    c,s=np.cos(yaw),np.sin(yaw)
    return np.array(((c,0,-s),(0,1,0),(s,0,c)))


def fit(template, x, z, ground, old):
    material,faces,parts=template
    local=material["POSITION"]
    lo,hi=old.min(0),old.max(0)
    origin=np.array([x,ground,z])
    ext=np.stack((origin[XZ]-lo[XZ],hi[XZ]-origin[XZ]))
    assert ext.min()>.12
    heading=math.radians((round(x*9.1+z*3.7)*37)%360)
    best=None
    half_margin=.007
    for yaw in (heading,heading+math.pi/2,heading+math.pi):
        turn=rotation(yaw)
        coordinates=(local@turn)[:,XZ]
        sides=np.stack((-coordinates.min(0),coordinates.max(0)))
        factor=np.min((ext-half_margin)/sides,axis=0)
        # Prefer broad footprint while keeping a fitted tree inside its old canopy envelope.
        score=np.prod(factor)*min(factor)/max(factor)
        if best is None or score>best[0]:
            best=score,turn,factor
    _,turn,(sx,sz)=best
    scale=np.array([sx,(hi[1]-ground)/local[:,1].max(),sz])
    points=local@turn*scale+origin
    assert np.all(points[:,XZ].min(0)>=lo[XZ]-1e-5)
    assert np.all(points[:,XZ].max(0)<=hi[XZ]+1e-5)
    assert points[:,1].min()<=ground-.035
    return turn,scale,origin


def boot_width_adjustment(points, anchor, stretch):
    """Blend the footprint correction out before the crown, with its normal derivatives."""
    offset=points[:,XZ]-anchor[XZ]
    progress=np.clip((points[:,1]-anchor[1]-.65)/.55,0,1)
    fall=1-progress**2*(3-2*progress)
    curve=-6*progress*(1-progress)/.55
    scale=1+fall[:,None]*(stretch-1)
    skew=offset*curve[:,None]*(stretch-1)
    warped=points.copy()
    warped[:,XZ]=offset*scale+anchor[XZ]
    return warped,scale,skew


def placed(template,transform,tint,stretch=None):
    attrs,faces,parts=template
    rot,scale,origin=transform
    data=dict(attrs)
    positions=attrs["POSITION"]@rot*scale+origin
    normal=attrs["NORMAL"]@rot/scale
    tangent=attrs["TANGENT"][:,:3]@rot*scale
    if stretch is not None:
        positions,factor,skew=boot_width_adjustment(positions,origin,stretch)
        normal[:,XZ]/=factor
        normal[:,1]-=(normal[:,XZ]*skew).sum(1)
        tangent[:,XZ]=tangent[:,XZ]*factor+tangent[:,1,None]*skew
    data["POSITION"]=positions.astype(np.float32)
    normal/=np.linalg.norm(normal,axis=1,keepdims=True)
    tangent-=np.sum(tangent*normal,axis=1,keepdims=True)*normal
    tangent/=np.linalg.norm(tangent,axis=1,keepdims=True)
    data["NORMAL"]=normal
    data["TANGENT"]=np.column_stack((tangent,attrs["TANGENT"][:,3]))
    data["COLOR_0"]=np.tile(np.asarray(tint,dtype=np.float32),(len(normal),1))
    components_world=[p@rot*scale+origin for p in parts]
    if stretch is not None:
        components_world=[boot_width_adjustment(p,origin,stretch)[0] for p in components_world]
    return (data,faces),components_world


def emit_part(model, part, attrs, faces, material=None):
    part["attributes"]=attribute_ids(model,attrs)
    part["indices"]=model.acc(faces.ravel(),"SCALAR",5125)
    if material is not None:
        part["material"]=material


def concatenate(chunks):
    current=0
    faces=[]
    for attrs,tri in chunks:
        faces.append(tri+current)
        current+=len(attrs["POSITION"])
    return ({key:np.concatenate([data[key] for data,_ in chunks]) for key in chunks[0][0]},np.concatenate(faces))


def trim(attrs,faces):
    keep,lookup=np.unique(faces,return_inverse=True)
    return {key:values[keep] for key,values in attrs.items()},lookup.reshape(-1,3)


def signature(attrs,faces):
    draw=np.ascontiguousarray(attrs["POSITION"][faces],dtype="<f4")
    return draw.reshape(len(draw),9).view("V36").ravel()


def contact_span(points, ground):
    point_range=(points[:,1]>=ground+.07)&(points[:,1]<=ground+.66)
    projected=points[point_range][:,XZ]
    assert len(projected)>=7
    return np.ptp(projected,axis=0)*.95


def build(output,work,baseline):
    near_library,near=read_library(work/"broadleaf-near.glb")
    low_library,low=read_library(work/"broadleaf-overview.glb")
    assert all(len(tri)<=LOD_CAP for _,tri,_ in low.values())
    paths=sorted((baseline/"quality_models").glob("trees-*.glb"))
    assert len(paths)==9
    assert not any(trunks.placed_tree_ranges(path) for path in paths), "Supply the nine pre-replacement regions as --baseline."
    all_parts=list(camera.batched(paths))
    assert len(all_parts)==49
    near_static=GLB(baseline/NEAR)
    whole=GLB(baseline/WIDE)
    near_mat=attach_material(near_static,near_library)
    far_mat=attach_material(whole,low_library)
    terrain=BankSurface(GAME)
    camera_parts=[]
    far_chunks=[]
    old_keys=[]
    placed_notes=[]
    detail_total=0
    for path in paths:
        group=path.stem
        print("Staging",group,flush=True)
        data=GLB(path)
        old=first(data)
        before,old_faces=vertices(data,old),indices(data,old)
        old_keys.append(signature(before,old_faces))
        matching=[]
        for mesh in near_static.d["meshes"]:
            for item in mesh["primitives"]:
                subset=vertices(near_static,item)
                if len(subset["POSITION"])==len(before["POSITION"]) and np.array_equal(subset["POSITION"],before["POSITION"]):
                    assert set(subset)==set(before)
                    assert all(np.array_equal(subset[k],before[k]) for k in before)
                    assert np.array_equal(indices(near_static,item),old_faces)
                    matching.append(item)
        assert len(matching)==1,(group,len(matching))
        region=[]
        meta=[]
        recorded=0
        for i,((name,old_parts),(x,z,w,d)) in enumerate(zip(
                (a for a in all_parts if a[0]==group),trunks.bounds(path),strict=True)):
            assert name==group
            footprint=np.concatenate(old_parts)
            ymin,ymax=footprint[:,1].min(),footprint[:,1].max()
            ground=terrain.height(np.array([x,z]))
            assert np.isfinite(ground) and abs(ymin-ground)<.015
            variant=2 if ymax-ground<2.55 else (1 if group in ("trees-dock","trees-survey") or i%3==1 else 0)
            tint=((1,.984,.942),(.968,1,.918),(.963,.953,1),(.94,.971,.903))[int((x+z)*10)%4]
            t=fit(near[variant],float(x),float(z),ground,footprint)
            preliminary,_=placed(near[variant],t,tint)
            width=np.array([w,d],dtype=float)
            flare=width/contact_span(preliminary[0]["POSITION"],ground)
            assert (.64<=flare).all() and (flare<=1.65).all(),(x,z,flare)
            prop,world_parts=placed(near[variant],t,tint,flare)
            far,_=placed(low[variant],t,tint,flare)
            source_positions=prop[0]["POSITION"]
            floor=float(source_positions[:,1].min())
            new_box=[round(float(x),5),.535,round(float(z),5),round(float(w),5),1.09,round(float(d),5)]
            contact=contact_span(source_positions,ground)
            assert np.max(abs(contact-width))<.01,(x,z,contact,width)
            assert np.all(source_positions[:,XZ].min(0)>=footprint[:,XZ].min(0)-1e-5)
            assert np.all(source_positions[:,XZ].max(0)<=footprint[:,XZ].max(0)+1e-5)
            region.append(prop)
            far_chunks.append(far)
            camera_parts.append((group,world_parts))
            meta.append({"first":recorded,"count":len(prop[1]),"box":new_box})
            recorded+=len(prop[1])
            placed_notes.append({"group":group,"variant":variant,"center":[float(x),ground,float(z)],
                                 "old_ground_gap":float(ymin-ground),"root_burial":float(ground-floor),
                                 "legacy_height":float(ymax),"new_height":float(source_positions[:,1].max()),
                                 "old_collision":[float(w),float(d)],"new_collision":[new_box[3],new_box[5]],
                                 "visible_contact_box":contact.tolist(),
                                 "transform":{"rotation":t[0].tolist(),"axis_scale":t[1].tolist(),"offset":t[2].tolist(),
                                              "boot_width_scale":flare.tolist()},
                                 "parts":len(world_parts)})
        detail_total+=recorded
        attrs,f=concatenate(region)
        emit_part(near_static,matching[0],attrs,f,near_mat)
        fresh=GLB()
        material=attach_material(fresh,near_library)
        emit(fresh,[(material,region)])
        fresh.d["asset"].setdefault("extras",{})["ycBroadleafTreeParts"]=meta
        dest=output/"quality_models"/path.name
        dest.parent.mkdir(parents=True,exist_ok=True)
        fresh.save(dest)

    wanted=np.unique(np.concatenate(old_keys))
    assert len(wanted)==49*519
    retained=0
    replaced=0
    overview=whole.d["meshes"][0]["primitives"]
    for part in overview:
        attrs,f=vertices(whole,part),indices(whole,part)
        matching=np.isin(signature(attrs,f),wanted)
        if matching.any():
            replaced+=int(matching.sum())
            original_values={k:v[f[~matching]] for k,v in attrs.items()}
            cleaned,renum=trim(attrs,f[~matching])
            emit_part(whole,part,cleaned,renum)
            assert all(np.array_equal(cleaned[k][renum],original_values[k]) for k in attrs)
            retained+=len(renum)
        else:
            retained+=len(f)
    assert replaced==49*519,replaced
    decimated,far_faces=concatenate(far_chunks)
    assert len(far_faces)==49*510 and len(far_faces)<=replaced
    merged={}
    emit_part(whole,merged,decimated,far_faces,far_mat)
    overview.append(merged)

    for model,relative in ((near_static,NEAR),(whole,WIDE)):
        (output/relative).parent.mkdir(parents=True,exist_ok=True)
        compact(model)
        model.save(output/relative)

    # The two extra tree actors share one template, while the riverside willow keeps its mesh.
    proto=GLB(baseline/SINGLE)
    legacy,_=vertices(proto,first(proto)),indices(proto,first(proto))
    world_local=legacy["POSITION"]
    asset=near[0]
    t=fit(asset,0,0,0,world_local)
    replacement,_=placed(asset,t,(1,.985,.940))
    single=GLB()
    idx=attach_material(single,near_library)
    emit(single,[(idx,[replacement])])
    single.save(output/SINGLE)
    extra=list(camera.extras({SINGLE.as_posix():output/SINGLE}))
    assert len(extra)==3 and extra[-1][0]=="willow-tree"
    camera.write(output,camera_parts,extra)
    shape=[x for p in placed_notes for x in p["new_collision"]]
    # Trees retain the collision volumes that govern live navigation and combat.
    shutil.copyfile(baseline/"TreeTrunkCollision.lua",output/"TreeTrunkCollision.lua")
    report={"trees":len(placed_notes),"variants":dict(Counter(row["variant"] for row in placed_notes)),
            "independent_placements":2,"original_collision_boxes_retained":True,"detail_old_triangles":len(wanted),
            "detail_new_triangles":detail_total,
            "overview_old_triangles":replaced,"overview_new_triangles":len(far_faces),
            "overview_other_triangles_preserved":retained,"direct_collision_width_range":[min(shape),max(shape)],
            "placements":placed_notes}
    (output.parent/"broadleaf-placement.json").write_text(json.dumps(report,indent=2)+"\n",encoding="utf8")
    print({k:v for k,v in report.items() if k!="placements"},flush=True)


if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("work",type=Path)
    parser.add_argument("output",type=Path)
    parser.add_argument("--baseline",type=Path,default=GAME)
    args=parser.parse_args()
    build(args.output,args.work,args.baseline)
