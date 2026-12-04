"""Bake the V6 environment finish using existing geometry and map placements."""
import argparse
import csv
import json
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

from build_map_surface_details import (
    GLB, ROOT, TASKS, TERRAIN, albedo, atlas_placements, primitive, replace_rgb,
    save_albedo, source, triangle_mask,
)
from build_surface_details import CELL, atlas as material_atlas, encoded, palette_image, projected_uv
from build_dock_structure import Structure

STRUCTURES = json.loads((TASKS / "YC-012A/source/MAP007.json").read_bytes())["structures"]
METAL = np.array([7, 6, 0], dtype=np.float32)


def smooth(value):
    value = np.clip(value, 0, 1)
    return value * value * (3 - 2 * value)


def coat(image, family):
    """Finish repeatable floor tiles and the corresponding source pixels in the batch."""
    rgb = np.asarray(image, dtype=np.float32)[:, :, :3]
    low = np.asarray(image.convert("RGB").filter(ImageFilter.GaussianBlur(2.6)), dtype=np.float32)
    y, x = np.mgrid[:image.height, :image.width]
    u, v = x / image.width, y / image.height
    broad = np.sin(2*np.pi*(u+v)) * .59 + np.sin(2*np.pi*(u-2*v)) * .41
    fine = np.sin(2*np.pi*(19*u+8*v))*np.sin(2*np.pi*(7*u-13*v))
    if family == "bank":
        result = .67 * rgb + .33 * low - [5, 4, 1] + broad[:, :, None] * [4, 3, 3]
    elif family == "farm":
        ridge = np.sin(2*np.pi*(3*u+v)) * .6 + broad * .4
        result = .64 * rgb + .36 * low + [4, -2, -7] + ridge[:, :, None] * [10, 8, 5]
    elif family == "stone":
        result = .57 * rgb + .43 * low + [-1, -3, -4] + broad[:, :, None] * [7, 6, 5]
    else:
        result = .63 * rgb + .37 * low + [-3, -6, -8] + broad[:, :, None] * [8, 7, 6]
    return replace_rgb(image, result + fine[:, :, None] * [2, 2, 1])


def ground(load, write):
    terrain = load(TERRAIN / "land.glb")
    image = albedo(terrain)
    attr = primitive(terrain)["attributes"]
    up = terrain.read(attr["NORMAL"])[:, 1] > .9
    xz = terrain.read(attr["POSITION"])[up][:, [0, 2]]
    world = np.column_stack((xz, np.ones(len(xz))))
    uv = terrain.read(attr["TEXCOORD_0"])[up]
    transform = np.linalg.lstsq(world, uv, rcond=None)[0]
    assert np.max(np.abs(world @ transform - uv)) < 1e-5
    inverse = np.linalg.inv(np.column_stack((transform, [0, 0, 1])))
    u, v = np.meshgrid((np.arange(image.width, dtype=np.float32)+.5) / image.width,
                       (np.arange(image.height, dtype=np.float32)+.5) / image.height)
    x = u * inverse[0, 0] + v * inverse[1, 0] + inverse[2, 0]
    z = u * inverse[0, 1] + v * inverse[1, 1] + inverse[2, 1]
    size = image.size
    eaves = Image.new("L", size)
    bottoms = Image.new("L", size)
    approach = Image.new("L", size)
    def mark(canvas, structure, field):
        for ring in structure[field]["coordinates"][:1]:
            points = np.array(ring)
            pixels = np.column_stack((points, np.ones(len(points)))) @ transform * size
            ImageDraw.Draw(canvas).polygon([tuple(p) for p in pixels], fill=255)

    for building in STRUCTURES:
        mark(eaves, building, "roofH")
        mark(bottoms, building, "wallH")
        mark(approach, building, "envelopeH")

    def spread(mask, radius):
        return np.asarray(mask.filter(ImageFilter.GaussianBlur(radius)), dtype=np.float32)/255

    road = triangle_mask(load(TERRAIN / "streets.glb"), size, transform)
    water = triangle_mask(load(TERRAIN / "river.glb"), size, transform)
    island = 1 - np.asarray(water, dtype=np.float32)/255
    travel = spread(road, 12) * (1 - np.asarray(road, dtype=np.float32)/255)
    damp = spread(water, 11) * island
    under = (.67*spread(eaves, 4) + .33*spread(eaves, 10)) * (1-spread(bottoms, .8))
    doorstep = spread(approach, 10) * (1-spread(eaves, 2))
    meadow = np.sin(x*.124+z*.13+.8*np.sin(z*.34))*.6 + np.cos(x*.23-z*.15)*.4
    grain = np.sin(1.63*x+1.23*z)*np.sin(1.07*z-.60*x)
    field = np.exp(-(((x-154)/19)**2+((z-101)/11)**2))
    upland = np.clip(1 - .59 * field - 1.15*damp, 0, 1)
    rgb = np.asarray(image, dtype=np.float32)[:, :, :3].copy()
    for strength, tint in (
        (upland, (-10, -5, -6)), (meadow*upland, (9, 11, 7)),
        (grain*upland, (1.7, 2.1, 1.4)), (damp, (-22, -17, -9)),
        (travel, (15, 11, 2)), (under, (-49, -45, -33)),
        (doorstep, (18, 11, 2)), (field, (12, 0, -5)),
    ):
        rgb += (strength*island)[:, :, None] * tint
    write(terrain, TERRAIN / "land.glb", replace_rgb(image, rgb))


def floor_group(load, write, rows, group):
    path = TERRAIN / f"static-{group}.glb"
    batch = load(path)
    atlas = albedo(batch)
    original = ROOT.parent
    placements = atlas_placements([row for row in rows if row["group"] == group], original)
    for row, _, _, (x0, y0, x1, y1) in placements:
        name = row["id"]
        path = Path(row["path"])
        model = load(path)
        if name == "bank":
            family = "bank"
        elif name.startswith("farm-fields"):
            family = "farm"
        elif group == "floor" or name in {"streets", "doorways", "market-bridge-plaza", "ancestral-assembly"}:
            family = "stone"
        else:
            family = "soil"
        image = coat(albedo(model), family)
        write(model, path, image)
        tile = np.asarray(image)
        # Same 128-pixel wrap gutters as the audited source batch.
        patch = tile[(np.arange(y1-y0)[:, None]-128) % image.height,
                     (np.arange(x1-x0)-128) % image.width]
        atlas.paste(Image.fromarray(patch), (x0, y0))
    write(batch, TERRAIN / f"static-{group}.glb", atlas)


def colors(mesh):
    pbr = mesh.d["materials"][0]["pbrMetallicRoughness"]
    texture = mesh.d["textures"][pbr["baseColorTexture"]["index"]]
    return texture, palette_image(mesh, texture)


def shade(mesh, role, eave=2.42, origin=(0, 0)):
    """Embed contact and material tones in existing vertices, without extra draws."""
    attributes = primitive(mesh)["attributes"]
    xyz = mesh.read(attributes["POSITION"])
    x, y, z = xyz.T
    x, z = x+origin[0], z+origin[1]
    normal = mesh.read(attributes["NORMAL"])
    up = np.clip(normal[:, 1], 0, 1)
    side = 1 - np.abs(normal[:, 1])
    variation = .55*np.sin(.53*x+.36*z) + .30*np.sin(.73*z-.27*x) + .15*np.cos(4.1*x+2.3*z)
    foot = np.exp(-np.maximum(0, y)/.48)
    eaves = smooth((y - (eave-.65)) / .65)
    tint = np.ones((len(x), 3), dtype=np.float32)
    if role == "arch":
        seam = ((np.abs(x-84.14959)*.47+np.abs(z-61.0929)*.24))
        relief = (.970+.030*variation-.068*foot*side-.035*up*smooth((seam-2.4)/2.8))
        tint *= relief[:, None]
    elif role == "quay":
        relief = .983+.031*variation-.12*smooth((.04-y)/.19)
        tint *= relief[:, None]
    elif role in {"walls", "joinery", "tactical", "fort"}:
        relief = .99+.048*variation-.19*foot*side-.14*eaves*side
        if role == "tactical":
            # Match every building's eave height in this world-space batch.
            roofs = np.full(len(x), 2.42, dtype=np.float32)
            for house in STRUCTURES:
                x0, z0 = house["centerH"]
                profile = house["profileH"]
                extent = np.hypot(profile["width"], profile["depth"])*.55
                inside = ((x-x0)**2+(z-z0)**2)<extent**2
                roofs[inside] = profile["eave"]
            relief = .99+.048*variation-.19*foot*side-.14*smooth((y-roofs+.65)/.65)*side
        if role == "fort":
            relief = .98+.088*variation-.29*foot*side-.04*up
        tint *= relief[:, None]
        texture, palette = colors(mesh)
        if palette.height == 1:
            uv = mesh.read(attributes["TEXCOORD_0"])
            slots = np.clip((uv[:, 0]*palette.width).astype(int), 0, palette.width-1)
            rgb = np.asarray(palette)[0, slots].astype(np.float32)
            r,g,b = rgb.T
            plaster = (r>141) & (r-g<35) & (g-b<38)
            wood = (r>g+10) & (g>b+6) & (r<176)
            if role != "fort":
                tint[plaster] *= [1.00, .963, .90]
                tint[wood] *= [1.10, 1.038, .975]
    else:
        texture, palette = colors(mesh)
        uv = mesh.read(attributes["TEXCOORD_0"])
        swatch = np.clip((uv[:, 0]*palette.width).astype(int), 0, palette.width-1)
        rgb = np.asarray(palette)[0, swatch]
        r,g,b = rgb.astype(np.int16).T
        leaf = (g>r-11) & (g>b+9)
        earth = (r>g+8) & (g>b+5)
        if role == "hills":
            tint *= (.88+.10*smooth(y/10)+.045*variation)[:, None]
            tint *= [.92, .99, 1.06]
        else:
            tint *= (.98+.081*variation-.09*foot*side)[:, None]
            tint[leaf] *= [.87, .98, .83]
            tint[earth] *= [1.00, .92, .85]
    if "COLOR_0" in attributes:
        tint *= mesh.read(attributes["COLOR_0"])
    attributes["COLOR_0"] = mesh.acc(np.clip(tint, 0, 1), "VEC3")


def face_finish(mesh, name):
    """Project grain onto the original face islands and retain the same material."""
    texture, palette = colors(mesh)
    if palette.height != 1:
        return
    p = primitive(mesh)
    attr = p["attributes"]
    uv = mesh.read(attr["TEXCOORD_0"])
    slots = np.clip((uv[:, 0]*palette.width).astype(int), 0, palette.width-1)
    selected = np.unique(slots)
    roles = {}
    for index in selected:
        r,g,b = palette.getpixel((int(index),0))
        if g>r and b>r:
            role = "tile"
        elif 73<r<174 and r>g+12 and g>b+7:
            role = "wood"
        elif r>150 and g>135 and b>99:
            role = "plaster"
        else:
            role = "plain"
        roles[index] = role
    # Keep broad plaster quiet under grazing light. Timber carries the directional texture.
    seed = 1556+sum((i+1)*ord(c) for i,c in enumerate(name))
    color, _, starts = material_atlas(palette, roles, seed, selected)
    for index, role in roles.items():
        if role == "plaster":
            x, y = starts[index]
            patch = color[y:y+CELL, x:x+CELL]
            swatch = np.array(palette.getpixel((int(index),0)), dtype=np.float32)
            patch[:] = np.rint(swatch + (patch.astype(np.float32)-swatch)*.65).astype(np.uint8)
    size = np.array([color.shape[1],color.shape[0]])
    coords = projected_uv(mesh, p, slots, roles, name, starts, size)
    attr["TEXCOORD_0"] = mesh.acc(coords, "VEC2")
    mesh.d["images"][texture["source"]] = encoded(color, mesh)
    mesh.d["samplers"][texture["sampler"]].update(magFilter=9729,minFilter=9987,wrapS=33071,wrapT=33071)


def door(mesh):
    """Use the existing panels as individual boards, with vertical wood grain."""
    tex, image = colors(mesh)
    palette = np.asarray(image)[0].astype(np.float32)
    palette[40:45] += np.array([[14, 8, 2], [10, 5, 2], [16, 9, 4], [13, 5, 2], [16, 10, 5]])
    palette[46] += METAL
    # One texture row per existing palette slot. Leave room for bilinear filtering.
    atlas = np.empty((8*len(palette), 128, 3), dtype=np.uint8)
    u = (np.arange(128)+.5)/128
    for i, swatch in enumerate(palette):
        modulation = (np.sin(36*u+1.8*np.sin(7*u+i)) + .68*np.cos(72*u+i)) * (3.2 if 40<=i<=44 else .8)
        atlas[i*8:(i+1)*8] = np.clip(swatch + modulation[:, None], 0, 255)
    attr = primitive(mesh)["attributes"]
    uv = mesh.read(attr["TEXCOORD_0"])
    slot = np.clip((uv[:, 0]*len(palette)).astype(int), 0, len(palette)-1)
    position = mesh.read(attr["POSITION"])
    low, high = np.min(position[:,0]), np.max(position[:,0])
    u = (position[:,0]-low)/max(high-low,.001)
    attr["TEXCOORD_0"] = mesh.acc(np.column_stack(((u*124+2)/128, (slot*8+4)/len(atlas))), "VEC2")
    mesh.d["images"][tex["source"]] = encoded(atlas, mesh)
    tex_sampler = mesh.d["samplers"][tex["sampler"]]
    tex_sampler.update(magFilter=9729, minFilter=9729, wrapS=33071, wrapT=33071)
    pbr = mesh.d["materials"][0]["pbrMetallicRoughness"]
    pbr["roughnessFactor"] = .78


def site_details(output):
    """Small scenery on existing service edges, kept out of all door approaches."""
    def upright(mesh, x, z, y, width, height, depth, color):
        mesh.timber((x,y,z), (x,y+height,z), depth, width, color)

    def rings(mesh, x, z, profiles, color):
        bearing = (np.arange(10)+.25)*2*np.pi/10
        for (y, radius), (top, wide) in zip(profiles, profiles[1:]):
            lower = np.column_stack((x+np.cos(bearing)*radius, np.full(10, y), z+np.sin(bearing)*radius))
            upper = np.column_stack((x+np.cos(bearing)*wide, np.full(10, top), z+np.sin(bearing)*wide))
            interior = (lower.mean(0)+upper.mean(0))/2
            for i in range(10):
                j = (i+1) % 10
                mesh.face([lower[i],lower[j],upper[j],upper[i]], interior, color)

    def jar(mesh, x, z, scale):
        profiles = [(0,.105),(.06,.156),(.21,.174),(.32,.120),(.35,.101),(.38,.105)]
        rings(mesh,x,z,[(y*scale,r*scale) for y,r in profiles],(134,104,77))
        rings(mesh,x,z,[(.36*scale,.104*scale),(.39*scale,.106*scale),(.384*scale,.073*scale)],(86,69,56))
        upright(mesh,x,z,.357*scale,.13*scale,.014,.13*scale,(67,54,47))

    def stack(mesh,x,z,count):
        for i in range(count):
            offset=(i%2)*.055
            mesh.timber((x-.39,.055+i*.077,z+offset),(x+.39-i*.055,.055+i*.077,z+offset),
                        .25,.068,(130+i*7,94+i*6,58+i*5))

    market=Structure()
    for x, z, width, color in (
        (62.02,71.72,.58,(140,68,48)),
        (58.48,71.77,.54,(93,109,76)),
    ):
        market.timber((x-width*.55,1.70,z),(x+width*.55,1.70,z),.043,.048,(125,91,58))
        for end in (-1, 1):
            support = x+end*width*.47
            market.timber((support,1.70,z),(support,1.79,72.21),.038,.042,(110,80,53))
        for i in range(3):
            left=x-width/2+i*width/3
            market.timber((left,1.59,z),(left+width/3-.013,1.59,z),.025,.177-i*.013,color)
    jar(market,64.55,72.01,.86)
    jar(market,61.18,72.07,.62)

    housing=Structure()
    jar(housing,49.84,31.22,1)
    jar(housing,49.47,31.27,.73)
    jar(housing,45.93,32.08,.83)

    smith=Structure()
    stack(smith,124.68,51.57,4)
    upright(smith,124.37,51.51,.0,.093,.35,.13,(99,82,64))
    jar(smith,121.17,51.54,1.03)

    farm=Structure()
    stack(farm,146.59,104.05,3)
    for i in range(3):
        x,z=146.66+i*.104,102.26
        farm.timber((x-.22,.02,z),(x,.90,z-.15),.032,.029,(137,105,64))
        upright(farm,x-.22,z,.004,.092,.029,.093,(94,87,72))
    jar(farm,146.27,104.04,.77)

    for name, mesh in (("shops", market), ("housing", housing), ("smith", smith), ("farm", farm)):
        mesh.save(output / TERRAIN / f"site-detail-{name}.glb")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--baseline", type=Path, required=True, help="Folder with V6 runtime input overrides")
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    assert args.output.resolve() not in {args.baseline.resolve(), ROOT.resolve()}

    def load(path):
        return GLB(source(path, args.baseline))

    def write(mesh, path, image=None):
        target = args.output / path
        target.parent.mkdir(parents=True, exist_ok=True)
        if image is None:
            mesh.save(target)
        else:
            save_albedo(mesh, image, target)

    def paint(path, role, eave=2.42, origin=(0, 0)):
        m = load(path)
        shade(m, role, eave, origin)
        if path.stem.endswith(("_front", "_rear", "-front-joinery", "-rear-joinery")):
            face_finish(m, path.name)
        write(m, path)

    ground(load, write)
    site_details(args.output)
    with (ROOT / "static_sources.csv").open(encoding="utf8", newline="") as stream:
        rows = list(csv.DictReader(stream))
    for group in ("terrain", "floor"):
        floor_group(load, write, rows, group)
    for row in rows:
        if row["group"] == "decor":
            paint(Path(row["path"]), "decor")
    paint(TERRAIN / "static-decor.glb", "decor")
    for house in STRUCTURES:
        key = house["id"]
        profile = house["profileH"]
        center = house["centerH"]
        for part in ("front", "rear", "left", "right", "roof"):
            paint(Path("models") / f"{key}_{part}.glb", "walls", profile["eave"], center)
        for role in ("front-joinery", "rear-joinery", "tiles", "wares"):
            path = TERRAIN / f"{key}-{role}.glb"
            try:
                source(path, args.baseline)
            except StopIteration:
                continue
            paint(path, "joinery", profile["eave"], center)
    for name, role in {
        "main-stone-arch-b2": "arch", "dock-bank-realism": "quay", "dock-stairs-net-lines": "quay",
        "smith-chimney-bellows": "decor", "distant-hills": "hills", "tactical-rigid": "tactical",
    }.items():
        paint(TERRAIN / f"{name}.glb", role)
    for name in ("works", "raised", "fort"):
        paint(Path("stages") / f"{name}.glb", "fort")
    for name in ("future-backstreets", "future-horizon"):
        paint(Path("motion") / f"{name}.glb", "hills")
    doors = sorted({p.name for directory in (ROOT, args.baseline)
                    for p in (directory / "v6models/village-doors").glob("*.glb")})
    for name in doors:
        relative = Path("v6models/village-doors") / name
        model = load(relative)
        door(model)
        write(model, relative)


if __name__ == "__main__":
    main()