import argparse
import base64
from copy import deepcopy
import io
import json
import zlib
from pathlib import Path
from uuid import NAMESPACE_URL, uuid5

from PIL import Image


FACES = ("north", "east", "south", "west", "up", "down")
LIGHT = {"north": 1.0, "east": .93, "south": .94, "west": .93, "up": 1.08, "down": .79}
BASE = {
    "pants": (69, 62, 58),
    "gather": (61, 55, 52),
    "wrap": (169, 153, 139),
    "wrap-edge": (157, 141, 128),
    "ankle": (55, 50, 47),
    "heel": (65, 57, 54),
    "vamp": (72, 63, 58),
    "toe": (79, 69, 62),
}


class LowerLeg:
    def __init__(self, model):
        self.model = model
        self.by_name = {part["name"]: part for part in model["elements"]}
        self.owner = {}
        self.index_owners(model["outliner"])
        skin, = model["textures"]
        self.skin = skin
        raw = base64.b64decode(skin["source"].split(",", 1)[1])
        self.atlas = Image.open(io.BytesIO(raw)).convert("RGBA")
        self.original_uv = [face["uv"] for part in model["elements"] for face in part["faces"].values()]
        self.rects = []
        occupied = self.original_uv
        self.free_cells = [
            (x, y)
            for y in range(424, self.atlas.height - 7, 8)
            for x in range(0, self.atlas.width - 7, 8)
            if all(max(l, r) <= x or min(l, r) >= x+8 or max(t, b) <= y or min(t, b) >= y+8
                   for l, t, r, b in occupied)
        ]

    def index_owners(self, nodes, parent=None):
        for node in nodes:
            if isinstance(node, str):
                self.owner[node] = parent
            else:
                self.index_owners(node["children"], node)

    def paint(self, cube, role, corner):
        for face in FACES:
            x, y = self.free_cells[len(self.rects)]
            self.rects.append([x, y, x+8, y+8])
            for row in range(8):
                for col in range(8):
                    accent = corner
                    if face not in ("up", "down"):
                        if role.startswith("wrap"):
                            accent += (3 if row == 1 else -4 if row >= 6 else 0)
                        elif role in ("toe", "heel", "vamp"):
                            accent += (5 if row in (1, 2) and 1 <= col <= 5 else -5 if row == 6 else 0)
                        elif role == "pants" and face in ("north", "south"):
                            accent += 4 if 2 <= col <= 4 and 1 <= row <= 4 else 0
                    factor = 1.0 if face == "up" and role.startswith("wrap") else LIGHT[face]
                    rgb = [round(channel * factor) + accent for channel in BASE[role]]
                    self.atlas.putpixel((x+col, y+row), (*rgb, 255))
            cube["faces"][face]["uv"] = [x+1, y+1, x+7, y+7]

    def place(self, cube, limits, side, role, corner=0):
        x0, x1, y0, y1, z0, z1 = limits
        a, b = sorted((side*x0, side*x1))
        assert a < b and y0 < y1 and z0 < z1
        cube.update({
            "from": [round(value, 6) for value in (a, y0, z0)],
            "to": [round(value, 6) for value in (b, y1, z1)],
            "origin": [round(value, 6) for value in ((a+b)/2, (y0+y1)/2, (z0+z1)/2)],
        })
        cube.pop("rotation", None)
        self.paint(cube, role, corner)

    def remove(self, names, suffix):
        entries = [self.by_name[f"{name} {suffix}"] for name in names]
        parent = self.owner[entries[0]["uuid"]]
        assert all(self.owner[entry["uuid"]] is parent for entry in entries)
        for entry in entries:
            parent["children"].remove(entry["uuid"])
            self.model["elements"].remove(entry)
        return entries[0], parent

    def section(self, seed, parent, name, side, suffix, width, height, depth, cuts, role):
        # A stepped cross-section. Neighbors share one inner wall with opposite normals.
        left, right = width
        near, far = depth
        offsets, insets = zip(*cuts)
        positions = [left, *(left+d for d in offsets), *(right-d for d in reversed(offsets)), right]
        depths = [*insets, (0, 0), *reversed(insets)]
        assert all(b > a for a, b in zip(positions, positions[1:]))
        for i, (a, b, (front_in, rear_in)) in enumerate(zip(positions, positions[1:], depths)):
            label = f"{name} section {i+1} {suffix}"
            cube = deepcopy(seed)
            cube.update(name=label, uuid=str(uuid5(NAMESPACE_URL, f"yongchang/enm004/v16/{label}")))
            self.place(cube, (a, b, *height, near+front_in, far-rear_in), side, role,
                       -3 if front_in else 0)
            self.model["elements"].append(cube)
            parent["children"].append(cube["uuid"])

    def revise(self, side, suffix):
        cuff_seed, cuff_group = self.remove((
            "two tone trouser end", "folded gray top welt", "outer cuff flank",
            "front inner cuff bevel", "front outer cuff bevel", "back inner cuff bevel",
            "back outer cuff bevel",
        ), suffix)
        pant_seed, pant_group = self.remove((
            "shin front rolled cloth", "rounded lower trouser flare", "gathered trouser fold",
            "outer tapered trouser pleat", "inner tapered trouser pleat",
        ), suffix)
        shoe_seed, shoe_group = self.remove((
            "boot vamp", "toe expansion", "toe band", "stepped block heel", "rounded toe centre",
            "angled inner toe shoulder", "angled outer toe shoulder",
        ), suffix)
        self.place(self.by_name[f"ankle band {suffix}"], (.977,3.097,2.78,4.01,-1.33,1.24), side, "gather")
        self.place(self.by_name[f"dark binding at boot {suffix}"], (.918,3.132,2.24,2.65,-1.35,1.31), side, "gather")

        for name, width, heights, depth, role in (
            ("gathered hem", (1.017,3.106), (3.53,3.79), (-1.391,1.197), "gather"),
            ("lower trouser fold", (.864,3.32), (3.79,4.12), (-1.618,1.324), "pants"),
            ("rounded trouser body", (.697,3.54), (4.12,4.57), (-1.749,1.424), "pants"),
            ("upper trouser body", (.663,3.565), (4.57,5.74), (-1.705,1.371), "pants"),
        ):
            self.section(pant_seed, pant_group, name, side, suffix, width, heights, depth,
                         ((.23,(.166,.152)),), role)
        for name, width, heights, depth, role in (
            ("wrap lower bevel", (.868,3.193), (2.49,2.635), (-1.49,1.376), "wrap-edge"),
            ("continuous wrap band", (.755,3.307), (2.635,3.452), (-1.572,1.486), "wrap"),
            ("wrap upper bevel", (.855,3.201), (3.452,3.62), (-1.495,1.388), "wrap-edge"),
        ):
            steps = ((.139,(.221,.184)), (.283,(.093,.085)))
            self.section(cuff_seed, cuff_group, name, side, suffix, width, heights, depth, steps, role)
        for name, width, heights, depth, steps, role in (
            ("heel cup", (.816,3.173), (.447,1.266), (.173,1.452), ((.239,(.015,.239)),), "heel"),
            ("boot ankle", (.921,3.076), (1.207,2.399), (-1.255,1.262), ((.192,(.197,.178)),), "ankle"),
            ("full toe", (.826,3.178), (.426,.984), (-2.922,-.402), ((.224,(.424,.05)),(.448,(.18,.017))), "toe"),
            ("rising vamp", (.954,3.037), (.443,1.407), (-2.485,.517), ((.255,(.289,.112)),), "vamp"),
            ("vamp throat", (1.082,2.916), (1.348,1.649), (-1.86,-.781), ((.244,(.31,.078)),), "vamp"),
        ):
            self.section(shoe_seed, shoe_group, name, side, suffix, width, heights, depth, steps, role)

    def finish(self):
        buffer = io.BytesIO()
        self.atlas.save(buffer, format="PNG", optimize=True)
        self.skin["source"] = "data:image/png;base64," + base64.b64encode(buffer.getvalue()).decode("ascii")
        assert len({tuple(rect) for rect in self.rects}) == len(self.rects)
        return json.dumps(self.model, ensure_ascii=False, separators=(",", ":")).encode("utf-8")


def main():
    cli = argparse.ArgumentParser()
    cli.add_argument("source", type=Path)
    cli.add_argument("output", type=Path, nargs="?")
    args = cli.parse_args()
    before = json.loads(args.source.read_bytes())
    work = LowerLeg(deepcopy(before))
    for side, suffix in ((-1,"L"), (1,"R")):
        work.revise(side, suffix)
    assert work.model["animations"] == before["animations"]
    assert work.model["groups"] == before["groups"]
    deep_bend, = (clip for clip in work.model["animations"] if clip["name"] == "DeepBend")
    left_skirt, = (track for track in deep_bend["animators"].values() if track["name"] == "SkirtL")
    midpoint, = (key for key in left_skirt["keyframes"] if key["channel"] == "position" and key["time"] == .5)
    move, = midpoint["data_points"]
    assert move["z"] == "0.16"
    move["z"] = "0.48"
    current = {part["name"]: part for part in work.model["elements"]}
    for old in before["elements"]:
        if old["name"].startswith(("forefoot tread ", "low heel tread ", "thick rough sole ")):
            assert current[old["name"]] == old
    raw = work.finish()
    print(f"Source bytes {len(raw)}; estimated compressed bytes {len(zlib.compress(raw,1))}; {len(work.model['elements'])} cubes; {len(work.rects)} face regions")
    if args.output:
        with args.output.open("xb") as file:
            file.write(raw)


if __name__ == "__main__":
    main()
