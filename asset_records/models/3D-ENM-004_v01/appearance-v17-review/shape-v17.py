import argparse
from copy import deepcopy
import json
import math
from pathlib import Path
import runpy
from uuid import NAMESPACE_URL, uuid5


parts_to_replace = [
    f"{name} section {index}"
    for name, count in (("heel cup", 3), ("full toe", 5), ("rising vamp", 3), ("vamp throat", 3))
    for index in range(1, count+1)
]


def put(work, seed, parent, name, suffix, side, limits, role, pitch=0, shade=0):
    label = f"{name} {suffix}"
    cube = deepcopy(seed)
    cube.update(name=label, uuid=str(uuid5(NAMESPACE_URL, f"yongchang/enm004/v17/{label}")))
    work.place(cube, limits, side, role, shade)
    if pitch:
        cube["rotation"] = [round(pitch, 6), 0, 0]
    work.model["elements"].append(cube)
    parent["children"].append(cube["uuid"])


def ramp_section(work, seed, parent, name, suffix, side, x_span, front, back, thickness, shade):
    front_z, front_y = front
    back_z, back_y = back
    length = math.hypot(back_z-front_z, back_y-front_y)
    angle = -math.atan2(back_y-front_y, back_z-front_z)
    center_y = (front_y+back_y)/2 - math.cos(angle)*thickness/2
    center_z = (front_z+back_z)/2 - math.sin(angle)*thickness/2
    limits = (*x_span,
              center_y-thickness/2, center_y+thickness/2,
              center_z-length/2, center_z+length/2)
    put(work, seed, parent, name, suffix, side, limits, "vamp", math.degrees(angle), shade)


def revise_boot(work, side, suffix):
    seed, group = work.remove(parts_to_replace, suffix)

    # Preserve the tread and join the forefoot volume to the unchanged ankle.
    first_toe = len(work.model["elements"])
    work.section(seed, group, "low rounded toe", side, suffix, (.835,3.151),
                 (.425,1.28), (-2.877,-1.937), ((.163,(.235,.0)),(.331,(.085,.0))), "toe")
    for piece in work.model["elements"][first_toe:]:
        piece["rotation"] = [7, 0, 0]
    work.section(seed, group, "midfoot leather base", side, suffix, (.877,3.125),
                 (.441,1.278), (-2.073,.779), ((.221,(.118,.116)),), "vamp")
    put(work,seed,group,"vamp backing",suffix,side,(1.074,2.949,.925,1.449,-1.622,-.376),"vamp")

    # The middle takes the design slope. The shoulders start and finish inside it.
    for title, width, front, back, thickness, shade in (
        ("sloping vamp center", (1.187,2.813), (-2.168,1.243), (-1.105,1.818), .432, 2),
        ("sloping vamp inner shoulder", (.981,1.187), (-2.053,1.187), (-1.166,1.69), .449, -1),
        ("sloping vamp outer shoulder", (2.813,3.019), (-2.053,1.187), (-1.166,1.69), .449, -2),
    ):
        ramp_section(work, seed, group, title, suffix, side, width, front, back, thickness, shade)

    # Seat the pitched upper on the two tread assemblies.
    put(work,seed,group,"rounded toe welt seat",suffix,side,(.953,3.052,.314,.654,-2.931,-2.105),"toe",0,-10)
    put(work,seed,group,"heel welt seat",suffix,side,(.944,3.084,.343,.676,.667,1.44),"heel",0,-4)
    put(work,seed,group,"heel center bevel",suffix,side,(1.054,2.945,.495,1.343,.378,1.428),"heel",-13)
    put(work,seed,group,"heel inner side",suffix,side,(.856,1.054,.462,1.215,.427,1.339),"heel",-11,-1)
    put(work,seed,group,"heel outer side",suffix,side,(2.945,3.143,.462,1.215,.427,1.339),"heel",-11,-2)


def main():
    cli = argparse.ArgumentParser()
    cli.add_argument("source", type=Path)
    cli.add_argument("shape_v16", type=Path)
    cli.add_argument("output", type=Path)
    args = cli.parse_args()
    before = json.loads(args.source.read_bytes())
    lower_leg = runpy.run_path(str(args.shape_v16))["LowerLeg"]
    work = lower_leg(deepcopy(before))
    for side, suffix in ((-1,"L"), (1,"R")):
        revise_boot(work, side, suffix)
    assert all(work.model[key] == before[key] for key in ("animations","groups"))
    feet = ("forefoot tread ", "low heel tread ", "thick rough sole ", "boot ankle section ")
    saved = {part["name"]: part for part in work.model["elements"]}
    assert all(saved[part["name"]] == part for part in before["elements"] if part["name"].startswith(feet))
    raw = work.finish()
    with args.output.open("xb") as f:
        f.write(raw)
    print(f"{len(work.model['elements'])} cubes and {len(work.rects)} newly allocated UV regions")


if __name__ == "__main__":
    main()
