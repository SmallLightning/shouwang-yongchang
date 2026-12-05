"""Round cloth sections in the existing rigid rig and consolidate skirt folds."""

import argparse
from copy import deepcopy
from hashlib import sha256
import json
from pathlib import Path
import runpy
from uuid import NAMESPACE_URL, uuid5


PALETTE = {
    "robe_main": (104, 79, 73), "robe_ridge": (106, 80, 74),
    "robe_side": (100, 75, 69), "sleeve": (105, 79, 73),
    "sleeve_turn": (102, 77, 71), "sleeve_fold": (107, 80, 73),
    "cuff": (111, 83, 75), "cuff_turn": (107, 80, 73),
}


def inset(cube, axis, low=0.0, high=0.0):
    cube["from"][axis] = round(cube["from"][axis] + low, 6)
    cube["to"][axis] = round(cube["to"][axis] - high, 6)
    assert cube["from"][axis] < cube["to"][axis]


def tuck_outside(cube, side, amount):
    inset(cube, 0, low=amount if side == "L" else 0, high=amount if side == "R" else 0)


def repaint(work, cube, material, folds=False):
    start = len(work.rects)
    work.paint(cube, material, 0)
    if not folds:
        return
    sides = work.paint.__globals__["FACES"]
    light = work.paint.__globals__["LIGHT"]
    base = PALETTE[material]
    for i, face in enumerate(sides):
        if face in ("up", "down"):
            continue
        x, y, _, _ = work.rects[start+i]
        for row in range(8):
            for col in range(8):
                shift = (0, -3, -2, 2, 4, 3, 0, -2)[col]
                shift += -2 if row >= 6 else 1 if 2 <= row <= 4 else 0
                rgb = tuple(round(v * light[face]) + shift for v in base)
                work.atlas.putpixel((x+col,y+row),(*rgb,255))


def remove(work, name):
    cube = work.by_name[name]
    work.owner[cube["uuid"]]["children"].remove(cube["uuid"])
    work.model["elements"].remove(cube)


def form_round_section(work, name, role, turn, offset, depth, outer_shoulder=""):
    original = work.by_name[name]
    donor = deepcopy(original)
    parent = work.owner[original["uuid"]]
    x_min, x_max = original["from"][0], original["to"][0]
    # These slices share internal side walls. Their visible cap faces have disjoint X ranges.
    positions = (x_min, x_min+offset*.5, x_min+offset, x_max-offset, x_max-offset*.5, x_max)
    for index, (left, right, z_cut) in enumerate(zip(positions, positions[1:], (depth,depth*.45,0,depth*.45,depth))):
        cube = original if index == 2 else deepcopy(donor)
        if index != 2:
            label = f"{name} rounded section {index+1}"
            cube.update(name=label,uuid=str(uuid5(NAMESPACE_URL, f"yongchang/enm004/v26/{label}")))
            work.model["elements"].append(cube)
            parent["children"].append(cube["uuid"])
        cube["from"][0], cube["to"][0] = round(left,6), round(right,6)
        # Keep the donor pivot and rotation so each slice remains inside its former envelope.
        inset(cube,2,low=z_cut,high=z_cut)
        if outer_shoulder:
            depth_index = index if outer_shoulder == "R" else 4-index
            inset(cube,1,high=(0,0,0,.16,.46)[depth_index])
        repaint(work,cube,role if index == 2 else turn)


def refit_sleeve(work, side):
    known = work.by_name
    bridge = known[f"bridging shoulder cloth {side}"]
    tuck_outside(bridge,side,.10)
    inset(bridge,2,low=.07,high=.07)
    repaint(work,bridge,"sleeve")
    for name, z_min, z_max in (("sloped ochre top",.08,0),("rear sleeve crown bevel",0,.08)):
        cube = known[f"{name} {side}"]
        tuck_outside(cube,side,.12)
        inset(cube,2,low=z_min,high=z_max)
        repaint(work,cube,"sleeve_turn")
    form_round_section(work,f"upper short sleeve {side}","sleeve","sleeve_turn",.46,.38,outer_shoulder=side)
    remove(work,f"sleeve side fold {side}")
    fold = known[f"sleeve folded edge {side}"]
    tuck_outside(fold,side,.18)
    inset(fold,1,high=.30)
    inset(fold,2,low=.12,high=.10)
    repaint(work,fold,"sleeve_fold")
    form_round_section(work,f"deep overlapping cuff {side}","cuff","cuff_turn",.40,.40)
    repaint(work,known[f"wide folded front {side}"],"sleeve_fold")
    repaint(work,known[f"outer cuff cloth return {side}"],"cuff_turn")


def refit_skirt(work, side):
    for panel in ("front","rear"):
        repaint(work,work.by_name[f"{panel} {side} main panel"],"robe_main",folds=True)
        remove(work,f"{panel} {side} fold 1")
        remove(work,f"{panel} {side} fold 3")
        repaint(work,work.by_name[f"{panel} {side} fold 2"],"robe_ridge",folds=True)
        repaint(work,work.by_name[f"{panel} tapered robe side {side}"],"robe_main",folds=True)
    for label in ("side long cloth","front half continuous side flare"):
        cube = work.by_name[f"{label} {side}"]
        tuck_outside(cube,side,.105)
        repaint(work,cube,"robe_side",folds=True)


def main():
    parser = argparse.ArgumentParser()
    for field in ("source","existing_builder","output","audit"):
        parser.add_argument(field,type=Path)
    args = parser.parse_args()
    original = args.source.read_bytes()
    model = json.loads(original)
    old = deepcopy(model)
    work = runpy.run_path(str(args.existing_builder))["LowerLeg"](model)
    work.paint.__globals__["BASE"].update(PALETTE)
    for side in ("L","R"):
        refit_sleeve(work,side)
        refit_skirt(work,side)
    assert model["groups"] == old["groups"] and model["animations"] == old["animations"]
    assert len({cube["uuid"] for cube in model["elements"]}) == len(model["elements"])
    result = work.finish()
    with args.output.open("xb") as output:
        output.write(result)
    audit = {
        "source_sha256":sha256(original).hexdigest(),"candidate_bbmodel_sha256":sha256(result).hexdigest(),
        "old_cube_count":len(old["elements"]),"new_cube_count":len(model["elements"]),
        "removed_long_vertical_folds":8,"removed_horizontal_sleeve_ridges":2,
        "sole_group_origins_and_all_source_animation_tracks_preserved":True,
        "new_dedicated_texture_tiles":len(work.rects),
    }
    args.audit.write_text(json.dumps(audit,indent=2)+"\n",encoding="utf-8")
    print(audit)


if __name__ == "__main__":
    main()
