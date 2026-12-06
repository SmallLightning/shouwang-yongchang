"""Refinish the six compacted yards in the existing V6 terrain batch.

The repair updates only the UVs of the surveyed yard faces and three inset atlas
pages. World positions, normals, tangents, other faces and draw count stay intact.
"""
import argparse
import io
import json
from pathlib import Path
import sys

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT.parent / "scene-r04"))
from blend_horizon_ground import GAME, channels, land_color, rgb_linear, smooth, surface
from blend_perimeter_slopes import LAYOUT, replace_image, set_float_accessor
from clear_paved_verges import distance_inside
from build_layout import read

REVISION = 1
DENSITY = 64
GUARD = 24
# Each wear line follows the local route within the approved work footprint.
SITES = {
    "A1": ((154, 133, 102), .44, ((41.65, 65.03), (40.22, 65.08), (39.14, 65.42))),
    "B2": ((147, 130, 107), .42, ((49.6, 77.90), (51.48, 79.30), (54.52, 80.09), (58.4, 80.53))),
    "C1": ((166, 147, 115), .48, ((83.2, 32.78), (86.2, 32.23), (89.00, 32.50))),
    "D2": ((154, 138, 111), .42, ((138.00, 37.18), (137.87, 39.4), (137.47, 43.14))),
    "E2": ((151, 131, 103), .44, ((101.42, 94.95), (102.90, 94.31), (104.21, 93.26))),
    "F2": ((157, 140, 108), .40, ((149.03, 102.45), (150.03, 102.93), (151.26, 102.80))),
}
PAVING = {"streets", "doorways"}
UNDERLAY = PAVING | {"market-services", "granary-turn", "yard-sparse", "market-bridge-plaza"}


def image_view(model, tex):
    texture = model.d["textures"][tex["index"]]
    image = model.d["images"][texture["source"]]
    view = model.d["bufferViews"][image["bufferView"]]
    start = view.get("byteOffset", 0)
    data = Image.open(io.BytesIO(model.buf[start:start + view["byteLength"]]))
    return view, np.array(data)


def soil_noise(rng, w, h, step):
    coarse = rng.integers(0, 256, (max(2, h // step + 2), max(2, w // step + 2)), dtype=np.uint8)
    return np.asarray(Image.fromarray(coarse).resize((w, h), Image.Resampling.BICUBIC), dtype=np.float32) / 255 - .5


def srgb(linear):
    return np.where(linear <= .0031308, linear * 12.92, 1.055*np.maximum(linear, 0)**(1/2.4)-.055)


def segment_distance(points, curve):
    nearest = np.full(len(points), np.inf)
    for a, b in zip(curve, curve[1:]):
        a, b = np.asarray(a), np.asarray(b)
        d = b-a
        u = np.clip((points-a) @ d / (d @ d), 0, 1)
        nearest = np.minimum(nearest, np.linalg.norm(points-(a+u[:, None]*d), axis=1))
    return nearest


def bilinear(source, uv, wrap):
    h, w = source.shape[:2]
    xy = uv*np.array((w,h))-.5
    floor = np.floor(xy)
    x0, y0 = floor.astype(int).T
    fx, fy = (xy-floor).T

    def index(at, length, mode):
        if mode == 10497:
            return at % length
        if mode == 33648:
            cycle = at % (2*length)
            return np.minimum(cycle, 2*length-1-cycle)
        assert mode == 33071
        return np.clip(at, 0, length-1)

    x, xp = (index(a,w,wrap[0]) for a in (x0,x0+1))
    y, yp = (index(a,h,wrap[1]) for a in (y0,y0+1))
    result = ((source[y,x]*(1-fx)[:,None] + source[y,xp]*fx[:,None])*(1-fy)[:,None] +
              (source[yp,x]*(1-fx)[:,None] + source[yp,xp]*fx[:,None])*fy[:,None])
    return rgb_linear(result / 255)


def underlay_groups(batch, terrain):
    def triangles(model, part):
        a = part["attributes"]
        xyz, uv = (model.read(a[k]) for k in ("POSITION", "TEXCOORD_0"))
        ids = model.read(part["indices"]) if "indices" in part else np.arange(len(xyz))
        ids = ids.reshape(-1,3)
        return xyz[ids].astype(float), uv[ids].astype(float)

    def source(model, part, name):
        mat = model.d["materials"][part["material"]]["pbrMetallicRoughness"]
        descriptor = mat["baseColorTexture"]
        _, color = image_view(model, descriptor)
        texture = model.d["textures"][descriptor["index"]]
        sampler = model.d["samplers"][texture["sampler"]] if "sampler" in texture else {}
        wrap = (sampler.get("wrapS",10497), sampler.get("wrapT",10497))
        xyz, uv = triangles(model, part)
        flat = (np.ptp(xyz[:,:,1], axis=1)<.004)&(xyz[:,:,1].max(axis=1)<.0335)
        xyz, uv = xyz[flat], uv[flat]
        paving = np.full(len(xyz),name in PAVING)
        if name=="layout":
            centres = xyz[:,:,[0,2]].mean(1)
            for plot in read("layout-r01.json")["plots"]:
                if plot["kind"]=="paving":
                    paving |= distance_inside(centres,np.array(plot["polygon"]))>=-.025
        return xyz,uv,color[:,:,:3],paving,wrap

    yield source(batch, batch.d["meshes"][0]["primitives"][0], "layout")
    for node in terrain.d["nodes"]:
        if node.get("name") not in UNDERLAY:
            continue
        assert not any(k in node for k in ("matrix", "rotation", "translation", "scale"))
        part, = terrain.d["meshes"][node["mesh"]]["primitives"]
        yield source(terrain, part, node["name"])


def sample_underlay(xz, origin, shape, grass, groups, *, density=DENSITY):
    h, w = shape
    coords = xz.reshape(h,w,2)
    color = grass.reshape(h,w,3).copy()
    top = np.full(shape, -.048)
    stone = np.zeros(shape, dtype=bool)
    upper = origin+np.array([w,h])/density
    for xyz, uvs, raster, paving, wrap in groups:
        t = xyz[:,:,[0,2]]
        near = ((t.max(1)>=origin)&(t.min(1)<=upper)).all(1)
        for triangle, uv, heights, solid in zip(t[near],uvs[near],xyz[near,:,1],paving[near]):
            a, b, c = triangle
            v, u = b-a,c-a
            det = v[0]*u[1]-v[1]*u[0]
            if abs(det)<1.e-9:
                continue
            x0,y0 = np.maximum(0,np.floor((triangle.min(0)-origin)*density)).astype(int)
            x1,y1 = np.minimum((w,h),np.ceil((triangle.max(0)-origin)*density)).astype(int)
            sl = np.s_[y0:y1,x0:x1]
            rx,ry = (coords[sl]-a).transpose(2,0,1)
            s = (rx*u[1]-ry*u[0])/det
            t = (v[0]*ry-v[1]*rx)/det
            high = heights[0] + s*(heights[1]-heights[0]) + t*(heights[2]-heights[0])
            use = (s>=-1.e-6)&(t>=-1.e-6)&(s+t<=1+1.e-6)&(high>=top[sl]-1.e-7)
            if use.any():
                at = uv[0]+s[use,None]*(uv[1]-uv[0])+t[use,None]*(uv[2]-uv[0])
                color[sl][use] = bilinear(raster, at, wrap)
                top[sl][use] = high[use]
                stone[sl][use] = solid
    return color,stone


def paint(site, polygon, origin, w, h, seed, land, land_attrs, projections):
    tint, width, wear_path = SITES[site]
    grid = (np.indices((h,w),dtype=np.float32)[::-1].transpose(1,2,0)+.5).reshape(-1,2)
    world = origin+grid/DENSITY
    distance = distance_inside(world, polygon).reshape(h,w)
    rng = np.random.default_rng(seed)
    macro = soil_noise(rng,w,h,64)
    shape = soil_noise(rng,w,h,23)
    grit = soil_noise(rng,w,h,5)
    fine = soil_noise(rng,w,h,2)
    # Softer encroachment along sunny patches and a clearer edge at busy crossings.
    fringe = smooth(.012,width,distance+shape*.13*smooth(0,.16,distance))
    atmosphere = macro*11 + shape*5.3 + grit*4.4 + fine*1.35
    wear = np.exp(-.5*(segment_distance(world,wear_path).reshape(h,w)/(.235+macro*.08))**2)
    damp = .48*macro+.26*shape
    dry = np.stack((atmosphere+2.8*wear,atmosphere+2.2*wear,atmosphere+1.4*wear),axis=-1)
    earth = rgb_linear(np.clip((np.asarray(tint)+dry-np.maximum(0,damp)[...,None]*7)/255,0,1))
    stone_tone = np.clip((grit*.66+fine*.34-.23)*1.7,0,.3)*(1-.64*wear)
    earth = earth*(1-stone_tone[...,None]) + rgb_linear(np.array((182,166,138))/255)*stone_tone[...,None]
    pos = np.column_stack((world[:,0],np.zeros(len(world)),world[:,1]))
    grass,_,_ = land_color(land,land_attrs,pos)
    border,stone = sample_underlay(world,origin,(h,w),grass,projections)
    if stone.any():
        mask = Image.fromarray(stone.astype(np.uint8)*255)
        nearby = np.asarray(mask.filter(ImageFilter.MaxFilter(13)).filter(ImageFilter.GaussianBlur(2)),dtype=float)/255
        suppression = .76 if site=="E2" else 1
        fringe *= 1-suppression*np.maximum(stone,nearby*.82)
    albedo = border+(earth-border)*fringe[...,None]
    height = ((grit*.17+fine*.065+shape*.12)*(1-wear*.40)+stone_tone*.13)*fringe
    dz,dx = np.gradient(height)
    normal = np.stack((-dx*.71,-dz*.71,np.ones_like(dx)),axis=-1)
    normal /= np.linalg.norm(normal,axis=-1,keepdims=True)
    orm = np.zeros((h,w,3),dtype=np.uint8)
    orm[:,:,0] = 255
    base_rough = np.where(stone,215,235)
    soil_rough = 235+macro*11+grit*5-wear*6
    orm[:,:,1] = np.rint(base_rough+(soil_rough-base_rough)*fringe).astype(np.uint8)
    color = np.rint(np.clip(srgb(albedo),0,1)*255).astype(np.uint8)
    normal = np.rint((normal+1)*127.5).astype(np.uint8)
    stats = {"texture_rect_px":[int(w),int(h)],"visible_soil_px":int(np.count_nonzero(fringe>.60)),
             "paving_matched_px":int(((distance>0)&stone).sum()),
             "planar_edge_matches_underlay":bool(np.array_equal(color[distance<=0],
                  np.rint(np.clip(srgb(border[distance<=0]),0,1)*255).astype(np.uint8)))}
    assert max(stats["visible_soil_px"],stats["paving_matched_px"])>1000, site
    return (color,orm,normal),stats


def allocate(mask, width, height):
    # Work in atlas-pixel coordinates, including genuine mip gutters.
    w,h = mask.size
    data = np.asarray(mask,dtype=np.int32)
    table = np.pad(data, ((1,0),(1,0))).cumsum(0).cumsum(1)
    for y in range(32,h-height-32,16):
        for x in range(32,w-width-32,16):
            x1,y1=x+width,y+height
            if table[y1,x1]-table[y,x1]-table[y1,x]+table[y,x] == 0:
                ImageDraw.Draw(mask).rectangle((x,y,x1-1,y1-1),fill=255)
                return x,y
    raise ValueError(f"Atlas space unavailable for {width} × {height} pixels")


def patch(baseline, output):
    model = surface.GLB(baseline/LAYOUT)
    extras = model.d["asset"].setdefault("extras", {})
    if "yongchangWorkYards" in extras:
        raise ValueError("Use a pre-refinish layout batch to regenerate the yard atlas.")
    extras["yongchangWorkYards"] = REVISION
    original = surface.GLB(baseline/LAYOUT)
    land = surface.GLB(GAME/"quality_models/land.glb")
    _, land_attrs = channels(land)
    terrain = surface.GLB(GAME/"scene_new/static-terrain.glb")
    projections=list(underlay_groups(original,terrain))
    prim, props = model.d["meshes"][0]["primitives"]
    attr = prim["attributes"]
    xyz = model.read(attr["POSITION"]).reshape(-1,3,3)
    uv = model.read(attr["TEXCOORD_0"]).reshape(-1,3,2)
    unchanged = uv.copy()
    material = model.d["materials"][prim["material"]]
    mr = material["pbrMetallicRoughness"]
    images = [image_view(model,slot) for slot in
              (mr["baseColorTexture"],mr["metallicRoughnessTexture"],material["normalTexture"])]
    w,h=images[0][1].shape[1::-1]
    atlas_size=np.array((w,h))
    occupancy=Image.new("L",(w,h))
    d=ImageDraw.Draw(occupancy)
    for tri in uv:
        d.polygon([tuple(v) for v in tri*atlas_size-.5],fill=255)
    occupancy=occupancy.filter(ImageFilter.MaxFilter(2*GUARD+1))
    assigned=np.zeros(len(xyz),dtype=bool)
    stats={}
    rows={r["id"]:r for r in read("layout-r02-additions.json")["surfaces"] if r["kind"]=="work"}
    assert rows.keys()==SITES.keys()
    for i,(name,row) in enumerate(rows.items()):
        poly=np.asarray(row["polygon"])
        footprint=xyz[:,:,[0,2]]
        at_height=(np.abs(xyz[:,:,1]-.034)<1.e-6).all(1)
        vertices=(np.linalg.norm(footprint[:,:,None,:]-poly[None,None,:,:],axis=3)<1.e-5).any(2).all(1)
        chosen=at_height&vertices
        assert chosen.sum()==len(poly)-2 and not (chosen&assigned).any(), name
        assigned|=chosen
        origin=poly.min(0)-GUARD/DENSITY
        tw,th=(2*np.ceil(((poly.max(0)-origin)*DENSITY+GUARD)/2)).astype(int)
        x,y=allocate(occupancy,tw,th)
        pages,measures=paint(name,poly,origin,tw,th,319+i,land,land_attrs,projections)
        for data,(_,atlas) in zip(pages,images,strict=True):
            ah,aw=atlas.shape[:2]
            assert w%aw==h%ah==0
            dx,dy=w//aw,h//ah
            assert x%dx==y%dy==tw%dx==th%dy==0
            if (dx,dy)!=(1,1):
                data=np.asarray(Image.fromarray(data).resize((tw//dx,th//dy),Image.Resampling.BOX))
            atlas[y//dy:(y+th)//dy,x//dx:(x+tw)//dx,:3]=data
        uv[chosen]=((footprint[chosen]-origin)*DENSITY+(x,y))/atlas_size
        stats[name]={**measures,"faces":int(chosen.sum()),"atlas_origin_px":[x,y]}

    set_float_accessor(model,attr["TEXCOORD_0"],uv.reshape(-1,2))
    for view,atlas in images:
        encoded=io.BytesIO()
        Image.fromarray(atlas).save(encoded,format="PNG",compress_level=6)
        replace_image(model,view,encoded.getvalue())
    path=output/LAYOUT
    path.parent.mkdir(parents=True,exist_ok=True)
    model.save(path)
    result=surface.GLB(path)
    for channel,index in attr.items():
        if channel!="TEXCOORD_0":
            np.testing.assert_array_equal(original.read(index),result.read(index))
    np.testing.assert_array_equal(unchanged[~assigned],result.read(attr["TEXCOORD_0"]).reshape(-1,3,2)[~assigned])
    for index in props["attributes"].values():
        np.testing.assert_array_equal(original.read(index),result.read(index))
    assert result.d["meshes"]==original.d["meshes"]
    assert len(model.d["images"])==len(original.d["images"])
    return {"yards":stats,"material_primitives":2,"changed_uv_faces":int(assigned.sum()),
            "terrain_vertices":int(xyz.size//3),"file_bytes":path.stat().st_size,
            "baseline_bytes":(baseline/LAYOUT).stat().st_size,
            "unchanged_world_positions_and_tangents":True}


if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--baseline",type=Path,default=GAME)
    parser.add_argument("--output",type=Path,required=True)
    options=parser.parse_args()
    assert options.baseline.resolve()!=options.output.resolve()
    verified=patch(options.baseline,options.output)
    text=json.dumps(verified,ensure_ascii=False,indent=2)+"\n"
    (options.output.parent/"mesh-and-atlas-check.json").write_text(text,encoding="utf-8")
    print(text)
