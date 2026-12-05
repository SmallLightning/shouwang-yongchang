"""Refit the commander's lower silhouette around the original upper body and foot shapes."""

import argparse
from hashlib import sha256
import json
from pathlib import Path

ANKLE_Y = 2.33
KNEE_Y = 6.60
THIGH_Y = 14.25
SKIRT_Y = 14.75
BASE_HEM_Y = 5.57
TARGET_HEM_Y = 6.95
KNEE_RISE = 1.72
HIP_RISE = 3.80

BOOTS = {"FootL", "FootR"}
SHINS = {"ShinL", "ShinR"}
THIGHS = {"ThighL", "ThighR"}
SKIRTS = {"SkirtL", "SkirtR"}
MOVED_CLOTH_FOLDS = {"sleeve side fold L", "sleeve side fold R"}


def line(y, y0, delta0, y1, delta1):
    return y + delta0 + (y - y0) * (delta1 - delta0) / (y1 - y0)


def fit_y(y, joint):
    if joint == "Root" or joint in BOOTS:
        return y
    if joint in SHINS:
        if y <= ANKLE_Y:
            return y
        return line(y, ANKLE_Y, 0, KNEE_Y, KNEE_RISE)
    if joint in THIGHS:
        return line(y, KNEE_Y, KNEE_RISE, THIGH_Y, HIP_RISE)
    if joint in SKIRTS:
        return line(y, BASE_HEM_Y, TARGET_HEM_Y - BASE_HEM_Y, SKIRT_Y, HIP_RISE)
    return y + HIP_RISE


def fit_point(point, joint):
    point[1] = round(fit_y(point[1], joint), 7)


def tune_fold(cube):
    # Reduce the hard outside shelf while retaining its sewn overlap into the sleeve.
    sign = 1 if cube["name"].endswith(" R") else -1
    outer = "to" if sign > 0 else "from"
    cube[outer][0] = round(cube[outer][0] - sign * 0.145, 7)


def refit(source, output, audit):
    original = source.read_bytes()
    model = json.loads(original)
    groups = {group["uuid"]: group for group in model["groups"]}
    cubes = {cube["uuid"]: cube for cube in model["elements"]}
    joint_owner = {}
    changed_folds = []
    for group in groups.values():
        joint = group["name"].rsplit("~", 1)[-1]
        fit_point(group["origin"], joint)
    for node in walk_outliner(model["outliner"]):
        joint = groups[node["uuid"]]["name"].rsplit("~", 1)[-1]
        for element in node["children"]:
            if not isinstance(element, str):
                continue
            assert element not in joint_owner
            joint_owner[element] = joint
            cube = cubes[element]
            for key in ("from", "to", "origin"):
                if key in cube:
                    fit_point(cube[key], joint)
            if cube["name"] in MOVED_CLOTH_FOLDS:
                tune_fold(cube)
                changed_folds.append(cube["name"])
    assert joint_owner.keys() == cubes.keys()
    assert set(changed_folds) == MOVED_CLOTH_FOLDS
    preserved = json.loads(original)
    assert model["animations"] == preserved["animations"]
    assert model["textures"] == preserved["textures"]
    assert all(before["faces"] == after["faces"] for before, after in zip(preserved["elements"], model["elements"]))
    with output.open("x", encoding="utf-8") as file:
        json.dump(model, file, ensure_ascii=False, separators=(",", ":"))
    facts = {
        "source_sha256": sha256(original).hexdigest(),
        "candidate_source_sha256": sha256(output.read_bytes()).hexdigest(),
        "knee_rise_bb": KNEE_RISE,
        "hips_rise_bb": HIP_RISE,
        "hem_source_bb": BASE_HEM_Y,
        "hem_target_bb": TARGET_HEM_Y,
        "lower_leg_refit_from_y_bb": ANKLE_Y,
        "outside_shoulder_folds_retracted_bb": 0.145,
        "changed_folds": sorted(changed_folds),
        "animation_source_unchanged_at_shape_stage": True,
        "texture_and_uv_unchanged": True,
        "total_cubes": len(cubes),
    }
    audit.write_text(json.dumps(facts, indent=2) + "\n", encoding="utf-8")
    print(facts)


def walk_outliner(entries):
    for entry in entries:
        if isinstance(entry, dict):
            yield entry
            yield from walk_outliner(entry["children"])


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    for name in ("source", "output", "audit"):
        parser.add_argument(name, type=Path)
    args = parser.parse_args()
    refit(args.source, args.output, args.audit)
