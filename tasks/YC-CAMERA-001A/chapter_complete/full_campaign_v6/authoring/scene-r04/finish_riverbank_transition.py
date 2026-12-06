"""Blend the surveyed river edges into the distant valley without touching gameplay geometry."""
import argparse
import io
import json
from pathlib import Path
import sys

import numpy as np
from PIL import Image

from blend_horizon_ground import GAME, rgb_linear, smooth, surface
from blend_land_edge import coordinate_axes
from blend_perimeter_slopes import replace_image, set_float_accessor, texture_view

sys.path.insert(0, str(GAME))
from build_river_finish import banks


LAND = Path("quality_models/land.glb")
HORIZON = Path("landscape.glb")
RIVER = Path("quality_models/river.glb")
XZ = [0, 2]
WEST, EAST = 0., 170.3552


class RiverProfile:
    def __init__(self, path):
        water = surface.GLB(path)
        primitive, = water.d["meshes"][0]["primitives"]
        positions = water.read(primitive["attributes"]["POSITION"])
        faces = water.read(primitive["indices"]).ravel()
        a, b = positions[:, 0].min(), positions[:, 0].max()
        # Use fine profiles for the near atlas and interpolation through the visual bends.
        self.x = np.linspace(a+1.e-5, b-1.e-5, 4097)
        self.left, self.right = banks(positions, faces, self.x)

    def edge(self, x, z):
        lower = np.interp(x, self.x, self.left)
        upper = np.interp(x, self.x, self.right)
        return np.maximum(lower-z, z-upper)


def png(pixels):
    stream = io.BytesIO()
    Image.fromarray(pixels).save(stream, format="PNG", compress_level=6)
    return stream.getvalue()


def encode_linear(value):
    value = np.clip(value, 0, 1)
    return (np.where(value <= .0031308, value*12.92,
                     1.055*value**(1/2.4)-.055)*255).round().astype("u1")


def tint_river_wall(model, primitive, profile):
    attrs = primitive["attributes"]
    xyz = model.read(attrs["POSITION"])
    normals = model.read(attrs["NORMAL"])
    x, y, z = xyz.T
    ends = np.maximum(1-smooth(13, 31, x), smooth(142, 163, x))
    edge = np.abs(profile.edge(x,z))
    scope = ends*(1-smooth(.014,.15,edge))
    scope *= (np.abs(normals[:,1])<.15)&(y<=.005)
    colors = model.read(attrs["COLOR_0"])
    original = colors.copy()
    damp = 1-smooth(-.113,-.024,y)
    # Vertical cut faces carry a separate normal and sampled the edge of the grass atlas.
    # Use their vertex colors for a dry clay crown and darker wet foot without another draw.
    tint = np.array([.70,.58,.72])-damp[:,None]*np.array([.13,.13,.075])
    colors *= 1+scope[:,None]*(tint-1)
    assert np.array_equal(colors[normals[:,1]>.8], original[normals[:,1]>.8])
    set_float_accessor(model,attrs["COLOR_0"],colors)
    return int(np.any(colors!=original,axis=1).sum())


def wet_belt(source, target, profile):
    model = surface.GLB(source)
    primitive, = model.d["meshes"][0]["primitives"]
    attrs = primitive["attributes"]
    view = texture_view(model, primitive)
    offset = view.get("byteOffset", 0)
    image = Image.open(io.BytesIO(model.buf[offset:offset+view["byteLength"]])).convert("RGBA")
    (x, z), _, _ = coordinate_axes(model, attrs, image.size)
    along, across = np.meshgrid(x, z)
    toward_ends = np.maximum(1-smooth(12, 33, along), smooth(142, 162, along))
    distance = profile.edge(along, across)
    local_width = 1.42 + .23*np.sin(.73*along+.5*across) + .17*np.cos(1.53*along)
    exposure = toward_ends*(1-smooth(.23, local_width, distance))*smooth(-1.05, -.37, distance)
    pixels = np.asarray(image).copy()
    region = exposure > .000001
    a, b = along[region], across[region]
    original = rgb_linear(pixels[region][:, :3]/255.)
    damp = rgb_linear(np.array([109,103,83])/255.)
    dry = rgb_linear(np.array([120,117,93])/255.)
    clumps = (.45 + .22*np.sin(.43*a+b*.35) + .15*np.cos(.31*a-1.1*b)
              + .13*np.sin(2.7*a+.7*b)).clip(0, 1)
    tint = damp + (dry-damp)*clumps[:, None]
    # Retain local aggregate detail and progressively neutralize the wet edge.
    color = original + (tint-original)*(.73*exposure[region, None])
    pixels[region, :3] = encode_linear(color)
    original_pixels = np.asarray(image)
    assert np.array_equal(pixels[:, :, 3], original_pixels[:, :, 3])
    assert np.array_equal(pixels[~region], original_pixels[~region])
    replace_image(model, view, png(pixels))
    wall_vertices = tint_river_wall(model, primitive, profile)
    target.parent.mkdir(parents=True, exist_ok=True)
    model.save(target)
    packed = surface.GLB(target)
    before = surface.GLB(source)
    for idx in (attrs["POSITION"], attrs["NORMAL"], attrs["TEXCOORD_0"], primitive["indices"]):
        assert np.array_equal(packed.read(idx), before.read(idx))
    differences = np.any(original_pixels[:, :, :3] != pixels[:, :, :3], axis=2)
    return {"changed_texels":int(differences.sum()),"unchanged_mesh":True,
            "unchanged_alpha":True,"river_wall_color_vertices":wall_vertices,"atlas":image.size,"maximum_blend_width_H":float(local_width.max())}


def landward_mask(x, z, profile):
    outside = np.maximum(WEST-x, x-EAST)
    edge = profile.edge(x, z)
    return (smooth(3, 11, outside)*(1-smooth(78, 120, outside))
            *smooth(1.2, 7.2, edge)*(1-smooth(54, 78, edge)))


def field_support(terrain, faces, field):
    points = terrain[faces][:, :, XZ]
    lo, hi = points.min(1), points.max(1)
    mask = np.zeros(len(faces), dtype=bool)
    for triangle in field:
        first, last = triangle[:, XZ].min(0)-.45, triangle[:, XZ].max(0)+.45
        mask |= ((hi > first)&(lo < last)).all(1)
    return np.unique(faces[mask])


def seam_weights(vertices, faces):
    _, weld = np.unique(np.rint(vertices*1.e4).astype(np.int64), axis=0, return_inverse=True)
    stitched = weld[faces]
    edges = np.stack((stitched[:,[0,1]],stitched[:,[1,2]],stitched[:,[2,0]]),axis=1).reshape(-1,2)
    unique, count = np.unique(np.sort(edges,axis=1),axis=0,return_counts=True)
    # Existing high/low subdivision boundaries can contain T-junctions. Pin both sides.
    boundary = np.unique(unique[count!=2])
    adjacent = np.unique(unique[np.isin(unique,boundary).any(1)])
    weights = np.ones(weld.max()+1)
    weights[adjacent] = .56
    weights[boundary] = 0
    return weights[weld]


def hill_forms(xyz, faces, field, profile):
    x, y, z = xyz.T
    reach = landward_mask(x, z, profile)*smooth(.26,1.8,y)
    edge = profile.edge(x,z)
    along = np.where(x<WEST,-x,x-EAST)
    bend = z + 5.5*np.sin(.079*along)+2.2*np.sin(.16*along+.061*z)
    # Low foothill spurs alternate with wide swales, then fade out into the backdrop.
    spurs = .75*np.sin(.29*bend+.068*along)+.42*np.sin(.55*bend-.12*along)
    swales = np.exp(-((np.sin(.187*bend-.095*along+.1)*5.6)**2))
    change = reach*(spurs*(.55+.45*smooth(4,21,edge))-.66*swales)
    seams = seam_weights(xyz, faces)
    change *= seams
    protected = field_support(xyz, faces, field)
    change[protected] = 0
    out = xyz.copy()
    out[:,1] = y+change
    assert np.array_equal(out[:,XZ], xyz[:,XZ])
    core = (x>=WEST)&(x<=EAST)
    assert np.array_equal(out[core],xyz[core])
    assert len(protected) and np.array_equal(out[protected],xyz[protected])
    assert np.all(out[y<.25,1]==y[y<.25])
    assert np.array_equal(out[seams==0],xyz[seams==0])
    return out, protected, seams==0


def align_normals(before, after, faces, origin):
    active = np.any(before!=after, axis=1)
    moved = np.flatnonzero(active[faces].any(1))
    neighbors = np.unique(faces[moved])
    target = origin.copy()
    old, new = before[faces], after[faces]
    first = np.cross(old[:,1]-old[:,0],old[:,2]-old[:,0])
    second = np.cross(new[:,1]-new[:,0],new[:,2]-new[:,0])
    first = np.where(first[:,1,None]<0,-first,first)
    second = np.where(second[:,1,None]<0,-second,second)
    first[old[:,:,1].min(1)<-5.8] = 0
    second[new[:,:,1].min(1)<-5.8] = 0
    # Split terrain faces that met at the same survey vertex share the lighting correction.
    _, keys = np.unique(np.rint(before*1e5).astype(np.int64), axis=0, return_inverse=True)
    fixed = np.zeros((keys.max()+1,3))
    original = fixed.copy()
    for i in range(3):
        np.add.at(fixed, keys[faces[:,i]], second)
        np.add.at(original, keys[faces[:,i]], first)
    groups = np.unique(keys[neighbors])
    selected = np.flatnonzero(np.isin(keys, groups))
    ref = original[keys[selected]]
    shaped = fixed[keys[selected]]
    reference_length = np.maximum(1.e-10,np.linalg.norm(ref,axis=1))
    new_length = np.maximum(1.e-10,np.linalg.norm(shaped,axis=1))
    result = origin[selected]+.64*(shaped/new_length[:,None]-ref/reference_length[:,None])
    target[selected] = result/np.linalg.norm(result,axis=1)[:,None]
    return target


def seeded_noise(size, cells, seed):
    rng = np.random.default_rng(seed)
    source = Image.fromarray(rng.uniform(0,1,cells).astype("f4"))
    return np.asarray(source.resize(size, Image.Resampling.BICUBIC)).clip(0,1)


def valley_tints(xyz, profile):
    low, high = xyz[:,XZ].min(0), xyz[:,XZ].max(0)
    uv = (xyz[:,XZ]-low)/(high-low)
    size = 1024, 896
    u, v = [(np.arange(n)+.5)/n for n in size]
    x, z = np.meshgrid(low[0]+u*(high[0]-low[0]), low[1]+v*(high[1]-low[1]))
    influence = landward_mask(x,z,profile)
    broad = seeded_noise(size, (45,40), 1556)
    grass = seeded_noise(size, (119,144), 1618)
    detail = seeded_noise(size, (383,444), 1521)
    clumps = smooth(.29,.72,.70*broad+.21*grass+.09*detail)
    soil = (1-clumps)*(.32+.34*grass)
    edge = profile.edge(x,z)
    terrace = .5+.5*np.sin(1.31*edge+.82*broad+.055*x)
    shade = influence*(.028+.22*clumps+.13*grass+.07*detail+.045*terrace)
    base = np.ones((*shade.shape,3)) - shade[:,:,None]*np.array([.78,.68,.87])
    base += (influence*soil)[:,:,None]*np.array([.12,.057,.025])
    return uv, encode_linear(base)


def add_tints(model, primitive, uv, pixels):
    model.d["samplers"].append({"magFilter":9729,"minFilter":9987,"wrapS":33071,"wrapT":33071})
    model.d["images"].append({"mimeType":"image/png","name":"Valley vegetation and exposed soil",
                              "bufferView":model.view(png(pixels))})
    model.d["textures"].append({"source":len(model.d["images"])-1,"sampler":len(model.d["samplers"])-1})
    material = model.d["materials"][primitive["material"]]["pbrMetallicRoughness"]
    assert "baseColorTexture" not in material and "TEXCOORD_0" not in primitive["attributes"]
    material["baseColorTexture"] = {"index":len(model.d["textures"])-1}
    primitive["attributes"]["TEXCOORD_0"] = model.acc(uv,"VEC2")


def distant_slopes(source, target, profile):
    model = surface.GLB(source)
    ground, plots = model.d["meshes"][0]["primitives"]
    attrs = ground["attributes"]
    xyz = model.read(attrs["POSITION"])
    faces = model.read(ground["indices"]).reshape(-1,3)
    fields = model.read(plots["attributes"]["POSITION"])[model.read(plots["indices"]).reshape(-1,3)]
    updated, protected, seams = hill_forms(xyz, faces, fields, profile)
    original_normals = model.read(attrs["NORMAL"])
    normals = align_normals(xyz, updated, faces, original_normals)
    core = (xyz[:,0]>=WEST)&(xyz[:,0]<=EAST)
    normals[core|seams] = original_normals[core|seams]
    normals[protected] = original_normals[protected]
    set_float_accessor(model, attrs["POSITION"], updated)
    set_float_accessor(model, attrs["NORMAL"], normals)
    uv, texels = valley_tints(xyz, profile)
    add_tints(model, ground, uv, texels)
    model.save(target)
    before = surface.GLB(source)
    after = surface.GLB(target)
    assert np.array_equal(before.read(ground["indices"]), after.read(ground["indices"]))
    assert np.array_equal(before.read(plots["indices"]), after.read(plots["indices"]))
    for attribute in plots["attributes"].values():
        assert np.array_equal(before.read(attribute), after.read(attribute))
    actual = after.read(attrs["POSITION"])
    assert np.array_equal(actual, updated)
    delta = actual[:,1]-xyz[:,1]
    assert int(np.count_nonzero(delta))>750 and abs(delta).max()<1.8
    return {"changed_heights":int(np.count_nonzero(delta)),"maximum_delta_H":float(abs(delta).max()),
            "unchanged_seam_vertices":int(seams.sum()),"unchanged_field_support_vertices":len(protected),"mesh_triangles":len(faces),
            "landscape_draws":len(model.d["meshes"][0]["primitives"]),"slope_atlas":[texels.shape[1],texels.shape[0]]}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--source", type=Path, default=GAME)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    assert args.source.resolve()!=args.output.resolve()
    profile = RiverProfile(args.source/RIVER)
    checks = {"land":wet_belt(args.source/LAND,args.output/LAND,profile),
              "horizon":distant_slopes(args.source/HORIZON,args.output/HORIZON,profile)}
    (args.output.parent/"river-edge-check.json").write_text(json.dumps(checks, indent=2)+"\n",encoding="utf8")
    print(checks)


if __name__=="__main__":
    main()
