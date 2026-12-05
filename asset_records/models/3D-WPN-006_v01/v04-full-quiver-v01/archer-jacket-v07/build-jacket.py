"""Rebuild the two sleeve turns and assign scoped cloth UVs in the v06 source."""
import base64
from copy import deepcopy
from io import BytesIO
import json
from pathlib import Path
import sys

from PIL import Image, ImageDraw

source, destination, evidence = map(Path, sys.argv[1:])
doc = json.loads(source.read_text(encoding="utf-8"))
elements = {element["name"]: element for element in doc["elements"]}
texture = doc["textures"][0]
prefix, encoded = texture["source"].split(",", 1)
atlas = Image.open(BytesIO(base64.b64decode(encoded))).convert("RGBA")
assert atlas.size == (512, 512)
swatch_zone = (0, 280, 512, 512)
original = atlas.copy()
for element in elements.values():
    for face in element.get("faces", {}).values():
        if face.get("texture") != 0:
            continue
        uv = face["uv"]
        ys = [point[1] for point in uv.values()] if isinstance(uv, dict) else uv[1::2]
        assert max(ys) < swatch_zone[1] - 1, element["name"]
draw = ImageDraw.Draw(atlas)
face_names = ("north", "east", "south", "west", "up", "down")
palette = {"olive": (93, 112, 87), "linen": (196, 186, 163)}
atlas_tiles = {}

def color(base, shift):
    return tuple(max(0, min(255, value + shift)) for value in palette[base]) + (255,)

def tile(name, base, shift, style):
    if name in atlas_tiles:
        return atlas_tiles[name]
    index = len(atlas_tiles)
    x, y = 4 + index % 20 * 25, 284 + index // 20 * 24
    assert y + 20 < 512
    draw.rectangle((x - 1, y - 1, x + 17, y + 17), fill=color(base, shift))
    if style in ("body", "sleeve", "shoulder"):
        if style == "body":
            seams = ((0, 0, 5, 4, 4), (10, 0, 16, 4, -4),
                     (0, 5, 4, 12, -6), (5, 5, 12, 11, 2),
                     (13, 6, 16, 12, -5), (1, 13, 7, 16, 2), (10, 12, 16, 16, -3))
        elif style == "shoulder":
            seams = ((0, 0, 7, 4, 5), (8, 0, 16, 4, 1),
                     (0, 5, 4, 10, 2), (11, 5, 16, 16, -5))
        else:
            seams = ((0, 0, 6, 6, -5), (7, 0, 16, 5, 4),
                     (0, 7, 6, 16, -2), (11, 7, 16, 16, 3))
        for a, b, c, d, accent in seams:
            draw.rectangle((x+a, y+b, x+c, y+d), fill=color(base, shift+accent))
    elif style == "collar":
        draw.rectangle((x+2, y, x+3, y+16), fill=color(base, shift+10))
        draw.rectangle((x+14, y, x+16, y+16), fill=color(base, shift-10))
        for row in (4,9,13):
            draw.line((x+5, y+row, x+12, y+row), fill=color(base, shift-3))
    elif style == "fold":
        draw.rectangle((x, y, x+16, y+2), fill=color(base, shift+6))
        draw.rectangle((x, y+14, x+16, y+16), fill=color(base, shift-5))
        draw.rectangle((x+6, y+3, x+10, y+13), fill=color(base, shift+2))
    atlas_tiles[name] = [x, y, x+16, y+16]
    return atlas_tiles[name]

def paint(names, base, style, shifts):
    rectangles = [tile((style, shifts, face), base, shift, style)
                  for face, shift in zip(face_names, shifts)]
    for name in names:
        for face, uv in zip(face_names, rectangles):
            elements[name]["faces"][face]["uv"] = uv

paint(("chest jacket", "waist jacket"), "olive", "body", (0, -1, -2, -3, 6, -12))
paint(("upper shoulder drape", "shoulder roll L", "shoulder roll R"),
      "olive", "shoulder", (5, 5, 1, 2, 8, -8))
paint(("olive sleeve L", "olive sleeve R"), "olive", "sleeve", (0, 2, -3, 0, 6, -13))
paint(("shoulder sleeve facet L", "shoulder sleeve facet R"),
      "olive", "shoulder", (4, 4, 1, 2, 8, -9))
paint(("short linen collar",), "linen", "collar", (0, -8, -10, -4, 4, -13))
paint(("cross linen collar",), "linen", "collar", (4, -6, -10, -3, 6, -14))
paint(("inset neckline", "rear neck piping"), "linen", "collar", (-12, -13, -12, -14, -7, -17))
for garment in ("front skirt panel", "back skirt panel", "outer skirt turn"):
    paint((garment+" L", garment+" R"), "olive", "body", (-3, -6, -3, -6, 1, -14))

# Casing goes from the green folded turn through the inner linen lining and returns to the sleeve.
# Each row gives Y, right-arm outer X limits, Z limits and a corner bevel in Blockbench units.
profile = (
    (19.95, 3.38, 5.64, -1.55, 1.54, .18),
    (19.57, 3.40, 5.86, -1.69, 1.67, .19),
    (19.36, 3.45, 5.93, -1.71, 1.68, .20),
    (19.24, 3.49, 5.83, -1.60, 1.58, .19),
    (19.07, 3.51, 5.82, -1.59, 1.57, .18),
    (18.92, 3.46, 5.92, -1.69, 1.66, .18),
    (18.54, 3.45, 5.93, -1.70, 1.67, .18),
    (18.33, 3.54, 5.88, -1.58, 1.56, .18),
    (18.33, 3.92, 5.77, -1.36, 1.29, .12),
    (19.95, 3.82, 5.58, -1.29, 1.24, .12),
)
regions = (("olive", 6), ("olive", 1), ("olive", -12),
           ("linen", -14), ("linen", 4), ("linen", 0), ("linen", -6),
           ("linen", -19), ("linen", -24), ("olive", -11))
band_uv = []
for row, (base, shift) in enumerate(regions):
    band_uv.append([tile(("turn", row, style), base, shift + accent, "fold")
                    for style, accent in enumerate((0, -4, -3))])

def ring(spec, side):
    y, a, b, lo, hi, bevel = spec
    # Walk clockwise when seen from above in local right-arm coordinates.
    xz = ((a+bevel, lo), (b-bevel, lo), (b, lo+bevel), (b, hi-bevel),
          (b-bevel, hi), (a+bevel, hi), (a, hi-bevel), (a, lo+bevel))
    result = [(x*side, y, z) for x, z in xz]
    return result if side == 1 else result[::-1]

for label, side in (("L", -1), ("R", 1)):
    old = elements["folded linen hem "+label]
    origin = old["origin"]
    new = {key: deepcopy(old[key]) for key in ("name", "origin", "rotation", "uuid")}
    new.update({"type":"mesh", "color":0, "export":True, "visibility":True,
                "render_order":"default", "vertices":{}, "faces":{}})
    for row, spec in enumerate(profile):
        for col, point in enumerate(ring(spec, side)):
            new["vertices"][f"r{row:02}v{col}"] = [
                round(a-b, 6) for a,b in zip(point, origin)
            ]
    for row, uvs in enumerate(band_uv):
        lower = (row+1) % len(profile)
        for col in range(8):
            neighbor = (col+1) % 8
            seq = [f"r{r:02}v{c}" for r,c in
                   ((row,col), (row,neighbor), (lower,neighbor), (lower,col))]
            x,y,xx,yy = uvs[1 if col % 2 else (0 if col in (0,4) else 2)]
            points = [[x,y],[xx,y],[xx,yy],[x,yy]]
            new["faces"][f"f{row:02}{col}"] = {
                "vertices":seq, "uv":dict(zip(seq,points)), "texture":0
            }
    doc["elements"][doc["elements"].index(old)] = new

assert atlas.crop((0,0,512,280)).tobytes() == original.crop((0,0,512,280)).tobytes()
png = BytesIO()
atlas.save(png,format="PNG")
texture["source"] = prefix + "," + base64.b64encode(png.getvalue()).decode("ascii")
destination.write_text(json.dumps(doc,ensure_ascii=False,separators=(",",":"))+"\n",encoding="utf-8")
evidence.write_text(json.dumps({"palette":palette,"profile_bb":profile,
    "sleeve_uv_regions":[name for name,_ in regions],
    "atlas_tile_count":len(atlas_tiles),"painted_atlas_bounds":swatch_zone},
    indent=2)+"\n",encoding="utf-8")
