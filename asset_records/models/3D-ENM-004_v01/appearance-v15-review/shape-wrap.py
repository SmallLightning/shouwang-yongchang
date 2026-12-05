import base64
from copy import deepcopy
import io
import json
import math
from pathlib import Path
import sys
from uuid import NAMESPACE_URL, uuid5

from PIL import Image


source, output = map(Path, sys.argv[1:])
model = json.loads(source.read_text(encoding="utf-8"))
parts = {cube["name"]: cube for cube in model["elements"]}
owners = {}


def visit(nodes, parent=None):
    for node in nodes:
        if isinstance(node, str):
            owners[node] = parent
        else:
            visit(node["children"], node)


visit(model["outliner"])
texture, = model["textures"]
original_png = base64.b64decode(texture["source"].split(",", 1)[1])
atlas = Image.open(io.BytesIO(original_png)).convert("RGBA")
used_uvs = [face["uv"] for cube in model["elements"] for face in cube["faces"].values()]
claimed = set()
faces = ("north", "east", "south", "west", "up", "down")
base_colors = {
    "trouser": (66, 59, 55),
    "trouser-fold": (75, 67, 62),
    "wrap": (164, 149, 135),
    "wrap-corner": (160, 144, 130),
    "leather": (62, 55, 51),
    "leather-toe": (75, 66, 60),
    "welt": (56, 49, 45),
}
value_by_side = {"north": 1., "east": .94, "south": .94, "west": .94, "up": 1.07, "down": .79}


def paint(cube, material):
    for side in faces:
        x = 8 * (len(claimed) % 32)
        y = 328 + 8 * (len(claimed) // 32)
        assert y + 8 <= atlas.height
        assert not any(max(u[0], u[2]) > x and min(u[0], u[2]) < x + 8
                       and max(u[1], u[3]) > y and min(u[1], u[3]) < y + 8 for u in used_uvs)
        claimed.add((x, y))
        value = value_by_side[side]
        for row in range(8):
            for col in range(8):
                # Compose one reflected lip and one recessed fold row on broad vertical faces.
                accent = 0
                if side in ("north", "east", "south", "west"):
                    if material.startswith("wrap"):
                        accent = 7 if row <= 1 else -11 if row >= 6 else (2 if col >= 3 else 0)
                    elif material == "trouser-fold":
                        accent = 5 if 2 <= col <= 4 and 1 <= row <= 4 else -5 if col >= 6 else 0
                    elif material in ("welt", "leather-toe"):
                        accent = 6 if row <= 2 else -7 if row >= 6 else 0
                rgb = tuple(round(component * value) + accent for component in base_colors[material])
                atlas.putpixel((x + col, y + row), (*rgb, 255))
        cube["faces"][side]["uv"] = [x + 1, y + 1, x + 7, y + 7]


def add(seed, name):
    cube = deepcopy(seed)
    cube.update(name=name, uuid=str(uuid5(NAMESPACE_URL, "yongchang/enm004/v15/" + name)))
    model["elements"].append(cube)
    owners[seed["uuid"]]["children"].append(cube["uuid"])
    return cube


def geometry(cube, side, limits, angle=0):
    x0, x1, y0, y1, z0, z1 = limits
    lo, hi = sorted((side * x0, side * x1))
    assert lo < hi and y0 < y1 and z0 < z1
    cube.update({"from": [lo, y0, z0], "to": [hi, y1, z1],
                 "origin": [(lo + hi)/2, (y0 + y1)/2, (z0 + z1)/2],
                 "rotation": [0, side * angle, 0]})


def corner(cube, side, start, end, inward, height, depth):
    # A strip's exterior face is the diagonal between start and end.
    dx, dz = end[0] - start[0], end[1] - start[1]
    length = math.hypot(dx, dz)
    nx, nz = -dz/length * inward, dx/length * inward
    cx, cz = (start[0] + end[0])/2 + nx*depth/2, (start[1] + end[1])/2 + nz*depth/2
    # Extend both ends slightly so the bevel meets the neighboring faces.
    span = length/2 + .039
    geometry(cube, side, (cx-span, cx+span, *height, cz-depth/2, cz+depth/2),
             -math.degrees(math.atan2(dz, dx)))


for side, suffix in ((-1, "L"), (1, "R")):
    def get(name):
        return parts[f"{name} {suffix}"]

    def extra(seed, name):
        return add(get(seed), f"{name} {suffix}")

    main = get("shin front rolled cloth")
    geometry(main, side, (.704, 3.525, 4.59, 5.76, -1.585, 1.123))
    paint(main, "trouser")
    shoulder = get("rounded lower trouser flare")
    geometry(shoulder, side, (.797, 3.416, 4.106, 4.845, -1.536, 1.078))
    paint(shoulder, "trouser")
    gather = get("gathered trouser fold")
    geometry(gather, side, (.937, 3.212, 3.545, 4.386, -1.469, 1.136))
    paint(gather, "trouser-fold")
    for name, limits, angle in (
        ("outer tapered trouser pleat", (2.941, 3.303, 3.949, 4.75, -1.643, -.999), -12),
        ("inner tapered trouser pleat", (.825, 1.125, 4.0, 4.78, -1.62, -.973), 14),
    ):
        pleat = extra("rounded lower trouser flare", name)
        geometry(pleat, side, limits, angle)
        paint(pleat, "trouser-fold")

    wrap = get("two tone trouser end")
    geometry(wrap, side, (1.047, 2.990, 2.49, 3.65, -1.825, 1.668))
    paint(wrap, "wrap")
    for part, x0, x1 in (
        (get("folded gray top welt"), .75, 1.214),
        (extra("folded gray top welt", "outer cuff flank"), 2.825, 3.31),
    ):
        geometry(part, side, (x0, x1, 2.60, 3.54, -1.47, 1.396))
        paint(part, "wrap")
    for name, a, b, inward in (
        ("front inner", (.75, -1.47), (1.047, -1.825), 1),
        ("front outer", (2.99, -1.825), (3.31, -1.47), 1),
        ("back inner", (.75, 1.396), (1.047, 1.668), -1),
        ("back outer", (2.99, 1.668), (3.31, 1.396), -1),
    ):
        panel = extra("folded gray top welt", f"{name} cuff bevel")
        corner(panel, side, a, b, inward, (2.71, 3.43), .27)
        paint(panel, "wrap-corner")

    # Re-shade existing footwear surfaces. Keeping their geometry preserves the sole contact track.
    for name, material in (
        ("boot vamp", "leather"), ("toe expansion", "leather-toe"),
        ("rounded toe centre", "leather-toe"), ("thick rough sole", "welt"),
        ("stepped block heel", "leather"),
    ):
        paint(get(name), material)

buf = io.BytesIO()
atlas.save(buf, format="PNG", optimize=True)
texture["source"] = "data:image/png;base64," + base64.b64encode(buf.getvalue()).decode("ascii")
with output.open("x", encoding="utf-8") as file:
    json.dump(model, file, ensure_ascii=False, separators=(",", ":"))
print(f"{len(model['elements'])} cubes, {len(claimed)} unique painted face regions")
