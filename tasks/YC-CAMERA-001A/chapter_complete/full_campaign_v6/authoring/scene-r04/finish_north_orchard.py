"""Finish the existing north orchard with integrated ground and six reused trees."""
import argparse
import io
import json
from pathlib import Path

import numpy as np
from PIL import Image

import bake_canopy_camera
import bake_tree_collision
from blend_horizon_ground import GAME, channels, rgb_linear, smooth, surface
from blend_land_edge import coordinate_axes
from blend_perimeter_slopes import replace_image, texture_view
from build_roof_flues import height_at, local_roof
from install_farm_terraces import compact


MAP_SOURCE = GAME / "authoring/map-r02"
LAND = Path("quality_models/land.glb")
LAYOUT = Path("scene_new/layout_r02/map-batch.glb")
STATIC_BATCHES = (Path("scene_new/static-decor.glb"),Path("scene_new/overview-static-decor.glb"))


def save(glb, output, asset):
    path=output/asset
    path.parent.mkdir(parents=True,exist_ok=True)
    glb.save(path)


def signed_distance(x,z,ring):
    inside=np.zeros_like(x,dtype=bool)
    gap=np.full_like(x,np.inf)
    for p,q in zip(ring,np.roll(ring,-1,axis=0)):
        dx,dz=q-p
        t=np.clip(((x-p[0])*dx+(z-p[1])*dz)/(dx*dx+dz*dz),0,1)
        gap=np.minimum(gap,np.hypot(x-p[0]-t*dx,z-p[1]-t*dz))
        if dz!=0:
            crossing=(z>p[1])!=(z>q[1])
            inside^=crossing & (x<p[0]+(z-p[1])*dx/dz)
    return np.where(inside,gap,-gap)


def ground_pass(baseline,output,ring,planting):
    land=surface.GLB(baseline/LAND)
    marker=land.d["asset"].setdefault("extras",{})
    assert "ycNorthOrchard" not in marker, "Pass the unpainted land geometry as --baseline"
    mesh,attrs=channels(land)
    view=texture_view(land,mesh)
    offset=view.get("byteOffset",0)
    image=Image.open(io.BytesIO(land.buf[offset:offset+view["byteLength"]])).convert("RGBA")
    pixels=np.array(image)
    old=pixels.copy()
    (x,z),_,_=coordinate_axes(land,attrs,image.size)
    low,high=ring.min(0)-1.05,ring.max(0)+1.05
    ix=np.flatnonzero((x>=low[0]) & (x<=high[0]))
    iz=np.flatnonzero((z>=low[1]) & (z<=high[1]))
    grid=np.ix_(iz,ix)
    a,b=np.meshgrid(x[ix],z[iz])
    border=signed_distance(a,b,ring)
    # Preserve grass detail from the same material used on both sides of the
    # plot. Use a broad, irregular shift rather than a second flat polygon.
    rough_edge=.14*np.sin(3.5*a+1.6*b)+.08*np.sin(7.8*b-1.4*a)
    coverage=smooth(-.73,.86,border+rough_edge)
    canopy=np.zeros_like(a)
    for tree in planting:
        dx,dz=a-tree["x"],b-tree["z"]
        canopy=np.maximum(canopy,np.exp(-((dx+.14)/1.23)**2-((dz+.12)/.88)**2))
    grain=.5+.5*np.sin(1.5*a-1.7*b+.31*np.sin(b*2.4))
    aisle=np.exp(-((b-(25.30+.10*np.sin(a*.45)))/.36)**2)
    bared=coverage*aisle*(.55+.45*np.sin(a*1.18)**2)
    source=rgb_linear(pixels[grid][:,:,:3]/255.)
    foliage=source*(1-coverage[:,:,None]*np.array([.00,.036,.085]))
    foliage*=1-(.235*canopy*coverage*(.86+.14*grain))[:,:,None]
    soil=np.array([.31,.257,.144])
    colour=foliage*(1-.19*bared[:,:,None])+soil*.19*bared[:,:,None]
    gamma=np.where(colour<=.0031308,12.92*colour,1.055*colour**(1/2.4)-.055)
    pixels[grid[0],grid[1],:3]=np.rint(255*np.clip(gamma,0,1)).astype(np.uint8)
    assert np.array_equal(pixels[:,:,3],old[:,:,3])
    assert np.array_equal(pixels[grid][coverage==0],old[grid][coverage==0])
    changed=int(np.count_nonzero((pixels!=old).any(axis=2)))
    result=io.BytesIO()
    Image.fromarray(pixels).save(result,format="PNG",compress_level=5)
    replace_image(land,view,result.getvalue())
    marker["ycNorthOrchard"]="L2"
    _,readback=channels(land)
    base=surface.GLB(baseline/LAND)
    for key in attrs:
        np.testing.assert_array_equal(base.read(attrs[key]),land.read(readback[key]))
    save(land,output,LAND)
    return {"painted_pixels":changed,"alpha_untouched":True,"edge_transition_H":1.59}


def remove_raised_patch(baseline,output,ring):
    layout=surface.GLB(baseline/LAYOUT)
    ground,props=layout.d["meshes"][0]["primitives"]
    assert "indices" not in ground
    p=layout.read(ground["attributes"]["POSITION"]).reshape(-1,3,3)
    xy=p[:,:,[0,2]]
    matches=((np.linalg.norm(xy[:,:,None,:]-ring,axis=3).min(axis=2)<.0001).all(axis=1)
             & (np.abs(p[:,:,1]-.012)<.0001).all(axis=1))
    if not matches.any():
        save(layout,output,LAYOUT)
        return 0
    assert matches.sum()==len(ring)-2
    keep=np.repeat(~matches,3)
    for key,index in ground["attributes"].items():
        values=layout.read(index)[keep]
        ground["attributes"][key]=layout.acc(values,f"VEC{values.shape[1]}")
    compact(layout)
    base=surface.GLB(baseline/LAYOUT).d["meshes"][0]["primitives"][1]
    original=surface.GLB(baseline/LAYOUT)
    for key,index in props["attributes"].items():
        np.testing.assert_array_equal(original.read(base["attributes"][key]),layout.read(index))
    save(layout,output,LAYOUT)
    return int(matches.sum())


def subset(source,center):
    mesh,=source.d["meshes"][0]["primitives"]
    all_attrs={key:source.read(index) for key,index in mesh["attributes"].items()}
    xyz=all_attrs["POSITION"]
    nearby=(np.abs(xyz[:,[0,2]]-center)<2.5).all(axis=1)
    faces=source.read(mesh["indices"]).reshape(-1,3)
    keep=nearby[faces].all(axis=1)
    assert np.array_equal(keep,nearby[faces].any(axis=1)) and keep.any()
    vertices,indices=np.unique(faces[keep],return_inverse=True)
    return all_attrs,{key:value[vertices] for key,value in all_attrs.items()},indices.ravel()


def group_tree(templates,planting):
    copies=[]
    for i,tree in enumerate(planting):
        origin,shape,triangles=templates[tree["source"]]
        xyz=shape["POSITION"]
        local=xyz-np.array([origin[0],xyz[:,1].min(),origin[1]])
        offset=np.array([tree["x"],tree["base_y"],tree["z"]])
        angle=np.radians(tree["yaw"])
        c,s=np.cos(angle),np.sin(angle)
        rotation=np.array(((c,0,-s),(0,1,0),(s,0,c)))
        placed={key:value.copy() for key,value in shape.items()}
        placed["POSITION"]=local@rotation*tree["scale"]+offset
        placed["NORMAL"]=shape["NORMAL"]@rotation
        leaves=local[:,1]>1.75
        tint=((.96,.99,.92),(1.,.96,.90),(.94,.99,.95))[i%3]
        placed["COLOR_0"][leaves,:3]*=np.array(tint,dtype=np.float32)
        bounds=placed["POSITION"][:,[0,2]]
        tree["bounds_xz"]=[bounds.min(0).tolist(),bounds.max(0).tolist()]
        copies.append((placed,triangles))
    return copies


def tree_primitive(model,original):
    reference=original["POSITION"]
    for mesh in model.d["meshes"]:
        for part in mesh["primitives"]:
            attrs={key:model.read(index) for key,index in part["attributes"].items()}
            xyz=attrs["POSITION"]
            for i in np.flatnonzero((xyz==reference[0]).all(1)):
                if np.array_equal(xyz[i:i+len(reference)],reference):
                    for key in original:
                        np.testing.assert_array_equal(attrs[key][i:i+len(reference)],original[key])
                    return part,attrs
    raise ValueError("Cannot find the housing tree block in this draw batch")


def append_tree_group(model,original,copies):
    part,attrs=tree_primitive(model,original)
    old_count=len(attrs["POSITION"])
    old_indices=model.read(part["indices"]).ravel()
    triangle_blocks=[old_indices]
    for leaf,tree_indices in copies:
        triangle_blocks.append(tree_indices+old_count)
        old_count+=len(leaf["POSITION"])
    part["attributes"]={key:model.acc(np.concatenate((value,*[leaf[key] for leaf,_ in copies])),
                                      f"VEC{value.shape[1]}") for key,value in attrs.items()}
    component=5125 if old_count>65535 else 5123
    part["indices"]=model.acc(np.concatenate(triangle_blocks),"SCALAR",component)
    compact(model)


def clearances(plan):
    file=GAME.parents[2]/"YC-012A/source/MAP007.json"
    data=json.loads(file.read_bytes())
    roof_edges=[np.array(row["roofH"]["coordinates"][0]) for row in data["structures"]
                if row["id"].startswith(("north-house-","north-court-"))]
    houses=[(poly.min(0),poly.max(0)) for poly in roof_edges]
    for tree in plan:
        lower,upper=np.asarray(tree["bounds_xz"])
        gaps=[np.linalg.norm(np.maximum(np.maximum(lower-hi,lo-upper),0)) for lo,hi in houses]
        assert min(gaps)>.20,(tree,gaps)
        tree["nearest_roof_plan_clearance_H"]=float(min(gaps))


def build(baseline,output):
    config=json.loads((MAP_SOURCE/"north-orchard.json").read_bytes())
    layout=json.loads((MAP_SOURCE/"layout-r01.json").read_bytes())
    region=next(row for row in layout["landscape"] if row["id"]==config["plot"])
    ring=np.array(region["polygon"])
    planting=config["planting"]
    source=Path("quality_models")/(config["tree_pack"]+".glb")
    terrain=local_roof(baseline/LAND,np.zeros(3))
    for row in planting:
        row["base_y"]=height_at(terrain,row["x"],row["z"])
    tree_pack=surface.GLB(baseline/source)
    templates=[]
    for origin in config["source_trees"]:
        original,shape,triangles=subset(tree_pack,origin)
        templates.append((origin,shape,triangles))
    copies=group_tree(templates,planting)
    clearances(planting)
    paint=ground_pass(baseline,output,ring,planting)
    removed=remove_raised_patch(baseline,output,ring)
    for relative in (source,*STATIC_BATCHES):
        model=surface.GLB(baseline/relative)
        append_tree_group(model,original,copies)
        save(model,output,relative)
    paths=sorted((baseline/"quality_models").glob("trees-*.glb"))
    paths=[output/source if a.name==source.name else a for a in paths]
    bake_tree_collision.build(paths,output)
    old_count=sum(len(list(bake_tree_collision.bounds(path))) for path in sorted((baseline/"quality_models").glob("trees-*.glb")))
    canopy=list(bake_canopy_camera.batched(paths))
    assert len(canopy)==old_count+len(planting)
    bake_canopy_camera.write(output,canopy,list(bake_canopy_camera.extras()))
    details={"land":paint,"raised_overlay_triangles_removed":removed,"new_triangles_per_draw_path":
             sum(len(triangles)//3 for _,triangles in copies),"planting":planting,"trunks_and_canopies":len(canopy)}
    (output.parent/"orchard-geometry.json").write_text(json.dumps(details,indent=2)+"\n",encoding="utf-8")
    print({key:value for key,value in details.items() if key!="planting"})


if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--baseline",type=Path,default=GAME)
    parser.add_argument("--output",type=Path,required=True)
    args=parser.parse_args()
    build(args.baseline,args.output)
