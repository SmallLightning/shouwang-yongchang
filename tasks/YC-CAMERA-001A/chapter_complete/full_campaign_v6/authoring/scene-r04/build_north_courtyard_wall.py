"""Rebuild the north courtyard fence on its frozen wall axes and entrance."""
import argparse
from collections import Counter
import json
from pathlib import Path

import numpy as np
from PIL import Image

from build_props import Asset, finish, maps, surface, write_bbmodel
from build_road_props import pack_charts


KEY = "north-court-home-boundary"
PATHS = {KEY: f"scene_new/props_r04/{KEY}.glb"}
CENTER = (47.07254, 31.30388)
RAD = .079
X, Z = 4.38, 4.18
SIZE = (2 * (X + RAD), .731, 2 * (Z + RAD))

surface.MATERIALS.update({
    "courtyard-lime": ((201, 195, 175), .95, "stone"),
    "courtyard-lime-patch": ((196, 190, 170), .95, "stone"),
    "courtyard-mortar": ((127, 126, 113), .97, "stone"),
    "courtyard-stone": ((139, 142, 129), .92, "stone"),
    "courtyard-damp-stone": ((119, 125, 111), .94, "stone"),
    "courtyard-tile": ((78, 86, 90), .84, "tile"),
    "courtyard-tile-light": ((90, 99, 101), .87, "tile"),
})
stock_paint = surface.paint


def wall_paint(role, w, h, density, seed):
    rgb, orm, relief = stock_paint(role, w, h, density, seed)
    y, x = np.indices((h, w), dtype=np.float32)
    along, down = x / density, y / density
    clouds = np.sin(along * 8.2 + np.cos(down * 17 + seed)) * np.cos(down * 15.7 - seed * .31)
    if role.startswith("courtyard-lime"):
        rain = np.maximum(np.sin(along * 21 + .55 * np.sin(along * 31 + down * 2)), 0) ** 5
        rain *= np.exp(-down * 4.5) * (.50 + .50 * np.sin(along * 5 + seed) ** 2)
        bottom = np.maximum((y / max(h - 1, 1) - .70) / .30, 0) ** 1.4
        tone = 5 * clouds - 10 * rain - 16 * bottom
        tint = np.stack((tone, tone + bottom * 2, tone - bottom * 3), axis=2)
        rgb = np.clip(rgb.astype(np.float32) + tint, 0, 255).astype(np.uint8)
        relief = relief * .56 + (.11 * clouds - .04 * rain).astype(np.float32)
        if role.endswith("patch") and w > 2.4 * h:
            # A small band of worn plaster reveals the masonry over the footing.
            edge = h * (.84 + .035 * np.sin(along * 21) + .018 * np.cos(along * 47 + .2))
            fade = (np.sin(along * 4.8 + seed) > .55) & (y > edge)
            joints = (np.mod(along + ((y > h * .93) * .097), .207) < .012) | (abs(y - h * .93) < 1.15)
            tint = np.where(joints[..., None], (149, 147, 132), (143, 145, 133))
            rgb[fade] = np.clip(tint + (clouds * 9)[..., None], 0, 255).astype(np.uint8)[fade]
    elif role.endswith("stone"):
        # Shallow mineral seams read as keyed stone without multiplying triangles.
        j = (along + .021 * np.sin(along * 9 + seed) + seed * .014) % .271
        seam = np.exp(-j * 118) + np.exp((j - .271) * 118)
        tone = 5 * clouds - 24 * seam + 4 * np.sin(np.floor((along + seed * .014) / .271) * 4.1)
        rgb = np.clip(rgb.astype(np.float32) + tone[..., None], 0, 255).astype(np.uint8)
        relief += .14 * clouds - .46 * seam
    return rgb, orm, relief


surface.paint = wall_paint


def add_run(asset, name, start, stop, offset, side, patched):
    section = Asset(name, ())
    length = stop - start
    mid = (stop + start) / 2
    section.box("Masonry core", (mid, .3185, 0), (length, .621, .122), "courtyard-mortar")
    section.box("Lower damp granite course", (mid, .046, 0), (length, .076, .149), "courtyard-damp-stone")
    section.box("Upper dressed granite course", (mid, .127, 0), (length, .078, .146), "courtyard-stone")
    section.box("Limewash face and backing", (mid, .399, 0), (length, .470, .136),
                "courtyard-lime-patch" if patched else "courtyard-lime")
    section.box("Stone bedding for coping", (mid, .635, 0), (length, .032, .146), "courtyard-stone")
    section.strip("Continuous clay pan bedding", start, stop,
                  [(-.071, .648), (-.048, .671), (0, .694), (.048, .671), (.071, .648)],
                  .020, "courtyard-tile")
    count = max(1, round(length / .24))
    span = length / count
    tile_profile = [(-RAD,.654),(-.025,.718),(-.012,.731),
                    (.012,.731),(.025,.718),(RAD,.654),(RAD,.639),(-RAD,.639)]
    n = len(tile_profile)
    sleeve_faces = [tuple(reversed(range(n))), tuple(range(n,2*n))]
    sleeve_faces.extend((j,(j+1)%n,(j+1)%n+n,j+n) for j in range(n))
    for i in range(count):
        l, r = start + i * span, start + (i + 1) * span
        role = "courtyard-tile-light" if (i * 7 + len(name)) % 13 in (2, 3, 8) else "courtyard-tile"
        sleeve = [(x,y,z) for x in (l+.003,r-.003) for z,y in tile_profile]
        section.add(f"Clay cap sleeve {i + 1}", sleeve, sleeve_faces, role)
    for part in section.parts:
        if side:
            vertices = [(offset-z, y, x) for x, y, z in part["vertices"]]
        else:
            vertices = [(x, y, z+offset) for x, y, z in part["vertices"]]
        asset.add(f"{name} · {part['name']}", vertices, part["faces"], part["role"])


def corner(asset, x, z):
    name = f"Corner return {x:.2f}/{z:.2f}"
    for height, y, role in (
        (.076, .046, "courtyard-damp-stone"),
        (.078, .127, "courtyard-stone"),
        (.470, .399, "courtyard-lime"),
        (.032, .635, "courtyard-stone"),
    ):
        asset.box(f"{name} lower assembly {y}", (x, y, z), (2 * RAD, height, 2 * RAD), role)
    # Mitered ceramic saddle joins the perpendicular cap surfaces.
    points = [(x+u, y, z+v) for y,r in ((.631,RAD),(.653,RAD),(.719,.038),(.731,.022))
              for u,v in ((-r,-r),(r,-r),(r,r),(-r,r))]
    faces = [(0,1,2,3),(12,15,14,13)]
    for ring in (0,4,8):
        for i in range(4):
            j=(i+1)%4
            faces.append((ring+i,ring+4+i,ring+4+j,ring+j))
    asset.add(name+" mitered tile cap", points, faces, "courtyard-tile")


def make():
    asset = Asset(KEY, SIZE)
    add_run(asset, "South", -X+RAD, X-RAD, -Z, False, True)
    add_run(asset, "Entrance west return", -X+RAD, .10, Z, False, False)
    add_run(asset, "Entrance east return", 1.80, X-RAD, Z, False, True)
    for x, name in ((-X, "West"), (X, "East")):
        add_run(asset, name, -Z+RAD, Z-RAD, x, True, name=="West")
    for x in (-X, X):
        for z in (-Z, Z):
            corner(asset, x, z)
    return asset


def white(work):
    folder = work / KEY
    folder.mkdir(parents=True, exist_ok=True)
    (work.parent/"white-assets"/PATHS[KEY]).parent.mkdir(parents=True, exist_ok=True)
    asset = make()
    for part in asset.parts:
        edges = Counter(tuple(sorted((face[i-1], val)))
                        for face in part["faces"] for i,val in enumerate(face))
        assert all(value==2 for value in edges.values()), part["name"]
    write_bbmodel(asset, folder/"white.bbmodel")
    source = {"id":KEY,"size":asset.size,"parts":asset.parts,
              "bakeProfile":(.006,.0016,.029,.014,.033)}
    (folder/"white-mesh.json").write_text(json.dumps(source), encoding="utf-8")


def fixed_export(work, final):
    folder = work / KEY
    data = json.loads((folder/"mesh.json").read_text(encoding="utf-8"))
    read = lambda name: np.asarray(Image.open(folder/(name+".png")).convert("RGB"))
    if final:
        orm = Image.fromarray(read("orm")).resize((1024,1024), Image.Resampling.BOX)
        normal = Image.fromarray(read("normal")).resize((1024,1024), Image.Resampling.LANCZOS)
        vectors = np.asarray(normal).astype(np.float32) * (2 / 255) - 1
        vectors /= np.maximum(np.linalg.norm(vectors, axis=2, keepdims=True), 1e-6)
        encoded = np.rint(np.clip(vectors * .5 + .5, 0, 1) * 255).astype(np.uint8)
        maps = (read("basecolor"), np.asarray(orm), encoded)
    else:
        checker = read("checker")
        maps = (checker, read("orm"), np.full_like(checker, (128,128,255)))
    path = work.parent/("candidate-assets" if final else "white-assets")/PATHS[KEY]
    geometry = surface.attributes(surface.prop_faces(data, {"center":CENTER,"yaw":0}))
    surface.export(path, [(geometry, maps)])


if __name__ == "__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("stage", choices=("white","maps","finish"))
    parser.add_argument("--work", required=True, type=Path)
    args=parser.parse_args()
    if args.stage=="white":
        white(args.work)
    elif args.stage=="maps":
        maps(args.work, (KEY,), PATHS, {KEY:(1536,(145,132,120,108,96,84,72,64,52,44,36,30,24))},
             lambda source, pixels: None, pack_charts)
        fixed_export(args.work, False)
    else:
        finish(args.work, (KEY,), PATHS)
        fixed_export(args.work, True)
