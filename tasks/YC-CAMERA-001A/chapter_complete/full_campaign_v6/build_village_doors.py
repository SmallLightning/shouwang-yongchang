"""Build the V6 door leaves and fixed doorway trim from MAP007 openings."""
import argparse
import json
from pathlib import Path

from build_future_fort import ScenicMesh


ROOT = Path(__file__).resolve().parent
SOURCE = ROOT.parents[2] / "YC-012A" / "source" / "MAP007.json"
HALF_DEPTH = .036
HINGE_INSET = .047


def leaf(mesh, width, height, family):
    wood, edge = (42, 41) if family in {"hall", "grain", "smith"} else (43, 42)
    mesh.box(.007, width - .007, .008, height - .009, -.021, .021, edge)
    boards = max(4, round(width / .19))
    span = (width - .014) / boards
    for index in range(boards):
        left = .007 + index * span + .002
        right = left + span - .004
        color = (wood, 43, wood, 41)[index % 4]
        for side in (-1, 1):
            low, high = sorted((side * .020, side * .025))
            mesh.box(left, right, .012, height - .013, low, high, color)
    for side in (-1, 1):
        low, high = sorted((side * .024, side * .031))
        for y in (.23 * height, .77 * height):
            mesh.box(.017, width - .017, y - .031, y + .031, low, high, edge)
        if family == "hall":
            for x in (.038, width - .038):
                mesh.box(x - .019, x + .019, .025, height - .025, low, high, edge)
        low, high = sorted((side * .030, side * HALF_DEPTH))
        x, y = width - .136, .52 * height
        mesh.box(x - .022, x + .022, y - .055, y + .055, low, high, 46)
        for y in (.23 * height, .77 * height):
            mesh.box(.009, .105, y - .021, y + .021, low, high, 46)


def frame(mesh, width, height, family, operable):
    trim = .092 if family in {"hall", "smith", "grain"} else .065
    for left, right in ((-trim, -.004), (width + .004, width + trim)):
        mesh.box(left, right, 0, height + trim, .020, .112, 44)
        mesh.box(left + .009, right - .009, .045, height + .015, .111, .125, 43)
    mesh.box(-trim, width + trim, height + .006, height + trim, .022, .115, 42)
    mesh.box(-trim, width + trim, -.055, 0, -.106, .135, 8)
    if operable:
        mesh.box(-.005, .042, 0, height, .016, .064, 42, "Hinge stile")
        # The leaf swings inward, towards negative local Z. Leave a physical
        # reveal behind these fixed stops so the wood does not cross its arc.
        mesh.box(.041, .068, 0, height - .010, .039, .063, 42, "Hinge rebate")
        mesh.box(width - .020, width + .011, 0, height - .010, .039, .080, 42, "Latch rebate")
        mesh.box(-.014, width + .014, height - .024, height + .016,
                 .039, .079, 42, "Head rebate")


def build(output):
    map_data = json.loads(SOURCE.read_bytes())
    active, ambient = 0, 0
    for structure in map_data["structures"]:
        family = structure["family"]
        if family in {"landing", "stall"}:
            continue
        key = structure["id"]
        profile = structure["profileH"]
        width, height = profile["doorWidth"], profile["doorHeight"]
        fixed = ScenicMesh()
        operable = structure["accessClass"] != "ambient"
        frame(fixed, width, height, family, operable)
        if not operable:
            ambient += 1
        else:
            swinging = ScenicMesh()
            leaf(swinging, width - HINGE_INSET, height, family)
            swinging.write(output / f"{key}-leaf.glb", generator="YC V6 village doors", node_name=f"{key}-leaf")
            active += 1
        fixed.write(output / f"{key}-frame.glb", generator="YC V6 village doors", node_name=f"{key}-frame")
    return active, ambient


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, default=ROOT / "v6models" / "village-doors")
    args = parser.parse_args()
    active, ambient = build(args.output)
    print(f"Built {active} swinging doors and {ambient} background doorways.")
