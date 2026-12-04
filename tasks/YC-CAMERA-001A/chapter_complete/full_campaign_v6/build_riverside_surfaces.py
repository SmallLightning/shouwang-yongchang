"""Bake localized 1556 waterfront finishes and low, opaque verge plants."""
import argparse
import csv
import re
from pathlib import Path
from random import Random

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

from build_dock_structure import Structure, linear, read_positions, river_edge
from build_map_surface_details import (
    GLB, ROOT, TERRAIN, albedo, atlas_placements, primitive, replace_rgb,
    save_albedo, source, triangle_mask,
)


def model(name, baseline=None):
    return GLB(source(TERRAIN / f"{name}.glb", baseline))


def smooth(value):
    value = np.clip(value, 0, 1)
    return value * value * (3 - 2 * value)


def area(x, z, cx, cz, rx, rz):
    return smooth(1 - ((x - cx) / rx) ** 2 - ((z - cz) / rz) ** 2)


def corridor(x, z):
    return np.maximum.reduce([
        area(x, z, 51.5, 58, 15, 12),
        area(x, z, 63, 72, 17, 16),
        area(x, z, 78, 69, 13, 10),
        area(x, z, 91, 51.5, 9, 8),
    ])


def positions(mesh):
    return mesh.read(primitive(mesh)["attributes"]["POSITION"])


def fade_out(image, radius):
    base = np.asarray(image, dtype=np.float32) / 255
    blurred = np.asarray(image.filter(ImageFilter.GaussianBlur(radius)), dtype=np.float32) / 255
    return smooth(blurred * 2.55) * (1 - base)


def market_floors():
    # Use the authoring placements and the actual textured floor footprint.
    objects = source(Path("QualityObjects.lua")).read_text(encoding="utf8")
    pattern = r'id="(market-(?:row|stall)-0[1-3])-tiles",pos=\{([^}]+)\}.*?yaw=([-.\d]+)'
    placements = list(re.findall(pattern, objects))
    assert len(placements) == 6
    for name, values, yaw in placements:
        x, _, z = map(float, values.split(","))
        points = positions(model(f"{name}_floor"))[:, [0, 2]]
        lo, hi = points.min(axis=0), points.max(axis=0)
        corners = np.array([[lo[0], lo[1]], [hi[0], lo[1]], [hi[0], hi[1]], [lo[0], hi[1]]])
        radians = np.radians(float(yaw))
        c, s = np.cos(radians), np.sin(radians)
        yield corners @ [[c, -s], [s, c]] + [x, z]


def eave_mask(size, transform):
    image = Image.new("L", size)
    draw = ImageDraw.Draw(image)
    for corners in market_floors():
        pixels = np.column_stack((corners, np.ones(4))) @ transform * size
        draw.polygon([tuple(point) for point in pixels], fill=255)
    return image


def finish_ground(output, baseline):
    land = model("land", baseline)
    base = albedo(land)
    w, h = base.size
    attributes = primitive(land)["attributes"]
    top = land.read(attributes["NORMAL"])[:, 1] > .9
    points = np.column_stack((positions(land)[top][:, [0, 2]], np.ones(top.sum())))
    uv = land.read(attributes["TEXCOORD_0"])[top]
    transform = np.linalg.lstsq(points, uv, rcond=None)[0]
    assert np.max(np.abs(points @ transform - uv)) < 1e-5
    inverse = np.linalg.inv(np.column_stack((transform, [0, 0, 1])))
    u, v = np.meshgrid((np.arange(w, dtype=np.float32) + .5) / w,
                       (np.arange(h, dtype=np.float32) + .5) / h)
    x = u * inverse[0, 0] + v * inverse[1, 0] + inverse[2, 0]
    z = u * inverse[0, 1] + v * inverse[1, 1] + inverse[2, 1]
    roads = Image.fromarray(np.maximum.reduce([
        np.asarray(triangle_mask(model(name), base.size, transform))
        for name in ("streets", "market-bridge-plaza", "doorways")
    ]))
    water = triangle_mask(model("river"), base.size, transform)
    bank = triangle_mask(model("bank", baseline), base.size, transform)
    bridge = triangle_mask(model("main-stone-arch-b2", baseline), base.size, transform)
    eaves = eave_mask(base.size, transform)
    air = 1 - np.asarray(water, dtype=np.float32) / 255

    # Broad, smooth variation; the noise only modulates the edges of real features.
    ripples = .61 + .20*np.sin(.68*x + .79*z) + .13*np.sin(.34*x - 1.36*z)
    scope = corridor(x, z) * air
    shore = np.maximum(fade_out(bank, 12), .74 * fade_out(water, 12)) * ripples * scope
    road = fade_out(roads, 11) * (.62 + .6 * ripples) * scope * (1 - shore)
    wall = (fade_out(eaves, 7) + .40 * fade_out(eaves, 15)) * scope
    landing = fade_out(bridge, 9) * scope
    wear = np.maximum.reduce([
        area(x, z, 50.30, 57.90, 2.8, 4.2),
        area(x, z, 52.55, 62.92, 3.1, 2.0),
        area(x, z, 60.45, 72.00, 6.9, 2.6),
        area(x, z, 77.48, 69.99, 3.5, 2.9),
        area(x, z, 91.23, 52.14, 4.0, 2.8),
    ]) * air * (.81 + ripples*.19)
    meadow = (np.sin(.53*x - .35*z) + .65*np.sin(.88*z + .21*x)) * scope
    rgb = np.asarray(base, dtype=np.float32)[:, :, :3].copy()
    for strength, tint in (
        (shore, (-23, -19, -12)), (road, (18, 11, 1)), (wall, (-24, -24, -20)),
        (landing, (-13, -12, -9)), (wear, (18, 11, 2)), (meadow, (2.4, 2.9, 1.5))
    ):
        rgb += strength[:, :, None] * np.array(tint, dtype=np.float32)
    save_albedo(land, replace_rgb(base, rgb), output / TERRAIN / "land.glb")


def tint_mesh(mesh, color, output):
    attributes = primitive(mesh)["attributes"]
    if "COLOR_0" in attributes:
        color *= mesh.read(attributes["COLOR_0"])
    attributes["COLOR_0"] = mesh.acc(color, "VEC3")
    mesh.save(output)


def bank_tint(points):
    x, _, z = points.T
    strength = corridor(x, z) * (.86 + .14 * np.sin(1.17*x + .59*z))
    return 1 - strength[:, None] * np.array([.29, .24, .17])


def finish_bank(output, baseline):
    # Both draw paths sample identical vertex tones at the same world positions.
    bank = model("bank", baseline)
    tint_mesh(bank, bank_tint(positions(bank)), output / TERRAIN / "bank.glb")

    with (ROOT / "static_sources.csv").open(encoding="utf8", newline="") as handle:
        rows = [row for row in csv.DictReader(handle) if row["group"] == "terrain"]
    _, _, _, (left, top, right, bottom) = next(
        item for item in atlas_placements(rows, ROOT.parent) if item[0]["id"] == "bank"
    )
    atlas = model("static-terrain", baseline)
    attributes = primitive(atlas)["attributes"]
    uv = atlas.read(attributes["TEXCOORD_0"]) * albedo(atlas).size
    select = ((left < uv[:, 0]) & (uv[:, 0] < right) &
              (top < uv[:, 1]) & (uv[:, 1] < bottom))
    assert np.any(select) and positions(atlas)[select, 1].max() < 0
    colors = np.ones((len(uv), 3), dtype=np.float32)
    colors[select] = bank_tint(positions(atlas)[select])
    tint_mesh(atlas, colors, output / TERRAIN / "static-terrain.glb")


def finish_stone_and_timber(output, baseline, dock_plants):
    quay = model("dock-bank-realism", baseline)
    x, y, z = positions(quay).T
    wet = smooth((.021 - y) / .132)
    variation = .85 + .15 * np.sin(x * 3.5 + z * 1.4)
    tone = 1 - (wet * variation)[:, None] * np.array([.28, .23, .18])
    # The dock plants are part of the existing distance-gated opaque draw.
    mesh = primitive(quay)
    qattrs = mesh["attributes"]
    joined = GLB()
    joined.d["asset"] = quay.d["asset"]
    joined.d["materials"] = quay.d["materials"]
    joined.d["nodes"] = quay.d["nodes"]
    attrs = {}
    for key, extra in (("POSITION", dock_plants.positions), ("NORMAL", dock_plants.normals),
                       ("COLOR_0", dock_plants.colors)):
        existing = quay.read(qattrs[key])
        if key == "COLOR_0":
            existing = existing * tone
        attrs[key] = joined.acc(np.concatenate((existing, extra)), "VEC3")
    indices = np.concatenate((quay.read(mesh["indices"]).ravel(), np.asarray(dock_plants.indices) + len(x)))
    joined.d["meshes"] = [{"primitives": [{
        "attributes": attrs, "indices": joined.acc(indices, "SCALAR", 5123), "material": 0,
    }]}]
    joined.save(output / TERRAIN / "dock-bank-realism.glb")

    name = "main-stone-arch-b2"
    bridge = model(name, baseline)
    x, y, z = positions(bridge).T
    arch_source = (ROOT / "StoneArch.lua").read_text(encoding="utf8").split("A.half")[0]
    arch = {key: float(value) for key, value in re.findall(r"(\w+)=(-?\d+(?:\.\d+)?)", arch_source)}
    half = np.hypot(arch["dx"], arch["dz"])
    ux, uz = arch["dx"] / half, arch["dz"] / half
    along = (x - arch["x"]) * ux + (z - arch["z"]) * uz
    across = -(x - arch["x"]) * uz + (z - arch["z"]) * ux
    deck_height = arch["deckRise"] * np.maximum(0, 1 - (along / half) ** 2)
    attributes = primitive(bridge)["attributes"]
    upward = np.clip(bridge.read(attributes["NORMAL"])[:, 1], 0, 1)
    paving = (np.abs(y - (deck_height + .008)) < 1e-4) & (upward > .7)
    palette_image = albedo(bridge)
    palette = np.asarray(palette_image)[0, :, :3].astype(np.float32)
    uv = bridge.read(attributes["TEXCOORD_0"])
    slot = (uv[:, 0] * palette_image.width).astype(int)
    assert palette_image.height == 1 and np.all((0 <= slot) & (slot < len(palette)))
    stone = palette[slot].copy()
    # Recolor the deck stones only. Keep the darker mortar, abutment and parapet swatches.
    edge = smooth((np.abs(across) - .7) / 1.55)
    weather = 3.5 * np.sin(along*.47 + across*.38) - 3 * edge
    stone[paving] = .26 * stone[paving] + .74 * np.array([179, 176, 161]) + weather[paving, None]
    toe = smooth((np.abs(along) - 8.8) / 2.4)
    damp = smooth((.48 - y) / .68) * (.7 + .3 * toe)
    shade = damp * (1 - upward * .64)
    colors = linear(stone) * (1 - shade[:, None] * np.array([.27, .23, .16]))
    colors *= 1 - (toe * upward * .10)[:, None]
    target = output / TERRAIN / f"{name}.glb"
    attributes["COLOR_0"] = bridge.acc(colors, "VEC3")
    save_albedo(bridge, Image.new("RGBA", palette_image.size, "white"), target)


def leaf(mesh, root, heading, height, width, bend, color):
    forward = np.array([np.cos(heading), 0, np.sin(heading)])
    across = np.array([-forward[2], 0, forward[0]])
    middle = root + [0, height * .57, 0] + forward * bend * .20
    tip = root + [0, height, 0] + forward * bend
    # Center ridge, different warm/cool faces, and a tapered tip. Both sides are real faces.
    ridge = middle - forward * width * .36
    sides = [root - across*width*.12, root + across*width*.12,
             middle - across*width, middle + across*width]
    for indices, tint in (((0, 2), .82), ((1, 3), 1.06)):
        a, b = (sides[index] for index in indices)
        for points in ((a, b, ridge), (ridge, b, tip)):
            center = np.asarray(points).mean(axis=0)
            normal = np.cross(points[1] - points[0], points[2] - points[0])
            mesh.face(points, center - normal, np.array(color) * tint)
            mesh.face(points, center + normal, np.array(color) * tint * .84)


def planting_mask(baseline):
    # Project the actual hard surfaces in world space, leaving a small verge clearance.
    resolution = 32
    mask = Image.new("L", (resolution * 172, resolution * 113))
    draw = ImageDraw.Draw(mask)
    for name in ("streets", "market-bridge-plaza", "doorways", "river", "main-stone-arch-b2"):
        for triangle in read_positions(model(name, baseline)).reshape(-1, 3, 3):
            draw.polygon([tuple(point) for point in triangle[:, [0, 2]] * resolution], fill=255)
    for corners in market_floors():
        draw.polygon([tuple(point) for point in corners * resolution], fill=255)
    return np.asarray(mask.filter(ImageFilter.MaxFilter(7))), resolution


def vegetation(output, baseline):
    river = river_edge(read_positions(model("river")))
    paved, resolution = planting_mask(baseline)
    rng = Random(1556)
    color = [(111, 116, 65), (121, 129, 77), (91, 106, 66), (134, 132, 78)]
    groups = {
        "dock": [(46.15, river(46.15)+.25, .40), (46.61, river(46.61)+.28, .32),
                 (55.52, river(55.52)+.22, .30), (58.1, river(58.1)+.38, .42),
                 (57.50, 61.90, .17), (53.90, 60.92, .18), (49.25, 57.35, .19)],
        "market": [(56.34, 71.68, .17), (58.10, 71.53, .14), (62.45, 71.81, .18),
                   (66.83, 71.05, .18), (65.04, 72.14, .15), (68.70, 73.06, .17),
                   (64.1, river(64.1)+.34, .36), (65.22, river(65.22)+.34, .38)],
        "bridge": [(73.81, 66.02, .20), (74.9, 65.17, .18), (77.52, 71.05, .18),
                   (78.94, 71.52, .21), (76.87, river(76.87)+.39, .38),
                   (77.40, river(77.40)+.31, .31), (91.75, 53.37, .22)],
    }
    dock_plants = Structure()
    for zone, clumps in groups.items():
        mesh = dock_plants if zone == "dock" else Structure()
        for x, z, height in clumps:
            planted = 0
            for _ in range(18):
                dx, dz = rng.uniform(-.26, .26), rng.uniform(-.25, .25)
                root = np.array([x + dx, -.028, z + dz])
                if paved[int(root[2] * resolution), int(root[0] * resolution)]:
                    continue
                leaf(mesh, root, rng.random()*np.pi*2, height*rng.uniform(.50, 1.12),
                     rng.uniform(.024, .045), rng.uniform(.08, .19), color[planted % len(color)])
                planted += 1
                if planted == 6:
                    break
        if zone != "dock":
            mesh.save(output / TERRAIN / f"riverside-detail-{zone}.glb")
        print(zone, len(mesh.indices)//3, "triangles")
    return dock_plants


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", required=True, type=Path)
    parser.add_argument("--baseline", required=True, type=Path, help="V6 directory from the unmodified PR #15 checkout")
    args = parser.parse_args()
    assert args.output.resolve() not in (ROOT.resolve(), args.baseline.resolve()), "Bake into an isolated output directory"
    for name in ("land", "bank", "static-terrain", "dock-bank-realism", "main-stone-arch-b2"):
        assert (args.baseline / TERRAIN / f"{name}.glb").is_file(), f"Missing baseline: {name}"
    (args.output / TERRAIN).mkdir(parents=True, exist_ok=True)
    finish_ground(args.output, args.baseline)
    finish_bank(args.output, args.baseline)
    dock_plants = vegetation(args.output, args.baseline)
    finish_stone_and_timber(args.output, args.baseline, dock_plants)
