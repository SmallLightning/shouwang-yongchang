"""Fit the four landscape treatments to the existing ground, routes and river."""
import argparse
import io
import json
from pathlib import Path
import re

import numpy as np
from PIL import Image

import bake_canopy_camera
import bake_tree_collision
from blend_horizon_ground import GAME, channels, rgb_linear, smooth, surface
from blend_land_edge import coordinate_axes
from blend_perimeter_slopes import replace_image, texture_view
from build_roof_flues import height_at, local_roof
from finish_north_orchard import (
    LAND, LAYOUT, MAP_SOURCE, STATIC_BATCHES, append_tree_group, group_tree,
    save, signed_distance, subset,
)
from install_farm_terraces import compact


DISTRICTS = ("L1", "L3", "L4", "L5")
COLOUR = {
    "L1": ([.91, .95, .85], [.270, .225, .113]),
    "L3": ([1.025, 1.009, .95], [.325, .295, .153]),
    "L4": ([1.01, .973, .884], [.341, .275, .151]),
    "L5": ([.85, .946, .909], [.199, .220, .118]),
}


def polygon(feature):
    points = np.asarray(feature["coordinates"][0])
    return points[:-1] if np.array_equal(points[0], points[-1]) else points


def remove_texture_seam_lines(pixels, axes, low, high):
    # These thin lines are baked into the original 2045 x 1340 grass atlas.
    # The surrounding texels are valid. Repair the measured one-texel repeats
    # and feather the correction before the independently baked horizon.
    assert pixels.shape[:2]==(1340,2045)
    alpha = pixels[:,:,3].copy()
    bounds = low[::-1],high[::-1]
    inventory = {}
    for axis,start,threshold in ((0,92,4.0),(1,64,.8)):
        dest = np.swapaxes(pixels,0,axis)
        absolute = axes[axis]
        along = axes[1-axis]
        edge = np.minimum(along-bounds[0][1-axis],bounds[1][1-axis]-along)
        rows = np.arange(start,dest.shape[0]-1,85)
        changed = 0
        for row in rows:
            original = dest[row,:,:3].astype(np.float32)
            neighbors = (dest[row-1,:,:3].astype(np.float32)+dest[row+1,:,:3])*0.5
            residual = (original-neighbors).mean(1)
            distance = min(absolute[row]-bounds[0][axis],bounds[1][axis]-absolute[row])
            weight = smooth(.08,.65,np.minimum(distance,edge))*smooth(threshold,threshold+1.0,residual)
            repaired = np.rint(original+(neighbors-original)*weight[:,None]).astype(np.uint8)
            dest[row,:,:3] = repaired
            changed += int((repaired!=original).any(1).sum())
        inventory["row_texels" if axis==0 else "column_texels"] = changed
    np.testing.assert_array_equal(pixels[:,:,3],alpha)
    return inventory


def district_pixels(land, image, attrs, regions, map_data, planting):
    (x,z),low,high = coordinate_axes(land, attrs, image.size)
    pixels = np.array(image)
    shoreline = polygon(map_data["map"]["riverH"])
    original = pixels.copy()
    counts = {}
    for name,ring in regions.items():
        bounds = ring.min(0)-1.9,ring.max(0)+1.9
        ix = np.flatnonzero((x>=bounds[0][0]) & (x<=bounds[1][0]))
        iz = np.flatnonzero((z>=bounds[0][1]) & (z<=bounds[1][1]))
        grid = np.ix_(iz,ix)
        a,b = np.meshgrid(x[ix],z[iz])
        border = signed_distance(a,b,ring)
        edge = np.minimum.reduce([a-low[0], high[0]-a, b-low[1], high[1]-b])
        noise = .17*np.sin(1.85*a+.94*b)+.08*np.sin(5.4*b-2.7*a)
        weight = smooth(-1.5,1.55,border+noise)*smooth(.4,3.8,edge)
        grain = .5+.5*np.sin(1.16*a+.64*b+.72*np.sin(a*1.9-1.2*b))
        soil = .062*grain
        shade = np.zeros_like(a)
        if name == "L1":
            for tree in planting:
                dx,dz = a-tree["x"],b-tree["z"]
                shade = np.maximum(shade,np.exp(-((dx+.18)/1.22)**2-((dz-.09)/.91)**2))
            soil += .15*shade
        if name == "L4":
            soil += .045*(.5+.5*np.sin(.48*a-1.06*b))
        if name == "L5":
            outside = -signed_distance(a,b,shoreline)
            weight *= smooth(.12,.75,outside)*(1-smooth(3.9,10.9,outside))
            soil += .068*(1-smooth(1.8,6.0,outside))
            assert not np.any(weight[outside<=.12])
        src = rgb_linear(pixels[grid][:,:,:3]/255.)
        multiplier,earth = map(np.asarray,COLOUR[name])
        target = src*multiplier*(1-.24*shade[:,:,None])
        target = target*(1-soil[:,:,None])+earth*soil[:,:,None]
        out = src+(target-src)*weight[:,:,None]
        gamma = np.where(out<=.0031308,12.92*out,1.055*out**(1/2.4)-.055)
        rows = np.rint(255*np.clip(gamma,0,1)).astype(np.uint8)
        counts[name] = int((rows!=pixels[grid][:,:,:3]).any(axis=2).sum())
        pixels[grid[0],grid[1],:3] = rows
        np.testing.assert_array_equal(pixels[grid][weight==0],original[grid][weight==0])
    np.testing.assert_array_equal(pixels[:,:,3],original[:,:,3])
    seams = remove_texture_seam_lines(pixels,(z,x),low,high)
    return pixels,counts,seams


def finish_ground(baseline,output,regions,map_data,planting):
    land = surface.GLB(baseline/LAND)
    extras = land.d["asset"].setdefault("extras",{})
    assert extras.get("ycNorthOrchard")=="L2" and "ycTerrainCoverage" not in extras
    mesh,attrs = channels(land)
    view = texture_view(land,mesh)
    offset = view.get("byteOffset",0)
    image = Image.open(io.BytesIO(land.buf[offset:offset+view["byteLength"]])).convert("RGBA")
    pixels,counts,seams = district_pixels(land,image,attrs,regions,map_data,planting)
    result = io.BytesIO()
    Image.fromarray(pixels).save(result,format="PNG",compress_level=5)
    replace_image(land,view,result.getvalue())
    extras["ycTerrainCoverage"] = list(regions)
    original = surface.GLB(baseline/LAND)
    old_mesh,old_attrs = channels(original)
    assert land.d["materials"]==original.d["materials"]
    for key in attrs:
        np.testing.assert_array_equal(original.read(old_attrs[key]),land.read(attrs[key]))
    np.testing.assert_array_equal(original.read(old_mesh["indices"]),land.read(mesh["indices"]))
    save(land,output,LAND)
    return counts,seams


def remove_overlays(baseline,output,regions):
    layout = surface.GLB(baseline/LAYOUT)
    ground,props = layout.d["meshes"][0]["primitives"]
    assert "indices" not in ground
    pos = layout.read(ground["attributes"]["POSITION"]).reshape(-1,3,3)
    xz = pos[:,:,[0,2]]
    covers = (np.abs(pos[:,:,1]-.012)<.0001).all(axis=1)
    keep = np.ones(len(pos),dtype=bool)
    counts = {}
    for name,ring in regions.items():
        at_corner = (np.linalg.norm(xz[:,:,None,:]-ring,axis=3).min(axis=2)<.0001).all(axis=1)
        mask = covers & at_corner
        assert mask.sum()==len(ring)-2 and np.all(keep[mask]),name
        keep[mask] = False
        counts[name] = int(mask.sum())
    prop_values = {k:layout.read(i).copy() for k,i in props["attributes"].items()}
    for key,index in ground["attributes"].items():
        values = layout.read(index)[np.repeat(keep,3)]
        ground["attributes"][key] = layout.acc(values,f"VEC{values.shape[1]}")
    compact(layout)
    for key,index in props["attributes"].items():
        np.testing.assert_array_equal(prop_values[key],layout.read(index))
    save(layout,output,LAYOUT)
    return counts


def fit_grove(baseline,output,ring,data,planting):
    orchard = json.loads((MAP_SOURCE/"north-orchard.json").read_bytes())
    asset = Path("quality_models")/(orchard["tree_pack"]+".glb")
    tree_pack = surface.GLB(baseline/asset)
    terrain = local_roof(baseline/LAND,np.zeros(3))
    templates = []
    for origin in orchard["source_trees"]:
        original,shape,faces = subset(tree_pack,origin)
        templates.append((origin,shape,faces))
    for tree in planting:
        tree["base_y"] = height_at(terrain,tree["x"],tree["z"])
    copies = group_tree(templates,planting)
    roads = [polygon(v["bandH"]) for v in data["roads"].values()]
    roofs = [polygon(v["roofH"]) for v in data["structures"]]
    wall_source = (baseline/"WallCells.lua").read_text(encoding="utf-8")
    walls = np.asarray([tuple(map(float,v)) for v in re.findall(r"\{([\d.]+),([\d.]+),(-?[\d.]+),([\d.]+),",wall_source)])
    assert len(walls)>100
    for tree,(vertices,_) in zip(planting,copies):
        crown = vertices["POSITION"][:,[0,2]]
        x,z = tree["x"],tree["z"]
        assert signed_distance(np.array([x]),np.array([z]),ring)[0]>.45
        tree["road_clearance_H"] = min(-signed_distance(crown[:,0],crown[:,1],r).max() for r in roads)
        tree["roof_clearance_H"] = min(-signed_distance(crown[:,0],crown[:,1],r).max() for r in roofs)
        offset = crown[:,None,:]-walls[None,:,:2]
        a = np.radians(walls[:,2])
        side = np.abs(offset[:,:,0]*np.cos(a)-offset[:,:,1]*np.sin(a))-1.48
        along = np.abs(offset[:,:,0]*np.sin(a)+offset[:,:,1]*np.cos(a))-walls[:,3]*.5-.23
        tree["wall_clearance_H"] = float(np.min(np.hypot(np.maximum(side,0),np.maximum(along,0))))
        assert min(tree["road_clearance_H"],tree["roof_clearance_H"],tree["wall_clearance_H"])>.4,tree
    # Prior orchard trees sit at the end of shared batches, after other packs.
    # The original housing tree prefix is contiguous in each render path.
    orchard_vertices = sum(len(templates[t["source"]][1]["POSITION"]) for t in orchard["planting"])
    housing = {key:value[:-orchard_vertices] for key,value in original.items()}
    for relative in (asset,*STATIC_BATCHES):
        model = surface.GLB(baseline/relative)
        append_tree_group(model,housing,copies)
        save(model,output,relative)
    paths = sorted((baseline/"quality_models").glob("trees-*.glb"))
    original_count = sum(len(list(bake_tree_collision.bounds(p))) for p in paths)
    paths = [output/asset if p.name==asset.name else p for p in paths]
    bake_tree_collision.build(paths,output)
    canopy = list(bake_canopy_camera.batched(paths))
    assert len(canopy)==original_count+len(planting)
    bake_canopy_camera.write(output,canopy,list(bake_canopy_camera.extras()))
    return sum(len(faces)//3 for _,faces in copies)


def build(baseline,output):
    assert baseline.resolve()!=output.resolve()
    layout = json.loads((MAP_SOURCE/"layout-r01.json").read_bytes())
    regions = {row["id"]:np.asarray(row["polygon"]) for row in layout["landscape"] if row["id"] in DISTRICTS}
    assert tuple(regions)==DISTRICTS
    map_data = json.loads((GAME.parents[2]/"YC-012A/source/MAP007.json").read_bytes())
    grove = json.loads((MAP_SOURCE/"northwest-grove.json").read_bytes())
    planting = grove["planting"]
    triangles = fit_grove(baseline,output,regions[grove["plot"]],map_data,planting)
    counts,seams = finish_ground(baseline,output,regions,map_data,planting)
    removed = remove_overlays(baseline,output,regions)
    result = {"repainted_pixels":counts,"repaired_atlas_seam_texels":seams,"removed_overlays":removed,
              "added_triangles_per_path":triangles,"trees":planting}
    (output.parent/"geometry.json").write_text(json.dumps(result,indent=2)+"\n",encoding="utf-8")
    print(counts,removed,triangles)


if __name__=="__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--baseline",type=Path,default=GAME)
    parser.add_argument("--output",type=Path,required=True)
    args = parser.parse_args()
    build(args.baseline,args.output)
