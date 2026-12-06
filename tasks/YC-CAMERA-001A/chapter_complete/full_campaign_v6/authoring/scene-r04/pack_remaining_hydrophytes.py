"""Assemble the wharf lotus and field reed belt from the approved baked plant parts."""
import argparse
import json
import math
from pathlib import Path
import re

import numpy as np

from build_overview_batches import emit
from pack_river_lotus import RiverProfile, VESSEL, hull_box, library_parts, load_poses, swept_clearance
from pack_river_reeds import BankSurface, parts, transform
from pack_shore_stones import GLB, attach_material, first, indices, vertices

XZ = [0, 2]
LOTUS = Path("scene_new/100-lotus-color.glb")
REEDS = Path("scene_new/98-reed-color.glb")
LANDING = Path("scene_new/props_r04/landing-reed-clump.glb")
LANDING_ANCHOR = np.array([44.68, -.010, 57.22])
LOTUS_ORIGIN = np.array([46.82, -.10, 52.22])
LOTUS_SCALE = .79
LOTUS_YAW = math.radians(25)
FIELD_CENTER = np.array([157.5, -.063, 96.45])
FIELD_YAW = math.radians(-8)
FIELD_FIT = np.array([2.6, .65, .55])

# Group positions in the existing wharf planter frame. Alternate leaf sizes and
# reserve open water between the low blades and the upright flowers.
PADS = (
    (-.377, -.339, .74, -35, ()),
    (.07, -.313, .89, 20, ("stem_flower", "petals", "pod")),
    (.51, -.14, .79, -55, ()),
    (-.312, .13, .83, 145, ("stem_bud", "bud")),
    (.22, .22, .94, 84, ("stem_bud", "bud")),
    (.30, .70, .73, 28, ()),
)
STALKS = (
    (-.98, -.05, 0, .87, -25),
    (-.86, .075, 1, .74, 134),
    (-.73, .015, 0, .66, 74),
    (-.63, -.05, 2, .65, 43),
    (-.22, -.045, 1, .90, 175),
    (-.12, .075, 0, .65, 231),
    (-.04, .095, 0, .83, 31),
    (.16, -.055, 2, .63, 213),
    (.60, .065, 1, .89, 15),
    (.69, -.06, 0, .95, 170),
    (.90, .01, 2, .64, -18),
)


def place(part, yaw, scale, offset, tint):
    attrs, faces = part
    basis = transform(yaw)
    data = {
        "POSITION": (attrs["POSITION"] * scale) @ basis.T + offset,
        "NORMAL": attrs["NORMAL"] @ basis.T,
        "TANGENT": np.column_stack((attrs["TANGENT"][:, :3] @ basis.T, attrs["TANGENT"][:, 3])),
        "TEXCOORD_0": attrs["TEXCOORD_0"],
        "COLOR_0": np.full((len(attrs["POSITION"]), 3), tint),
    }
    return data, faces


def area_points(chunks):
    return np.concatenate([attrs["POSITION"] for attrs, _ in chunks])


def bounds(points):
    return [points.min(0).tolist(), points.max(0).tolist()]


def deploy_model(game, library, chunks, relative, candidate):
    output = GLB()
    emit(output, [(attach_material(output, library), chunks)])
    path = candidate / relative
    path.parent.mkdir(parents=True, exist_ok=True)
    output.save(path)
    reloaded = GLB(path)
    primitive = first(reloaded)
    count = len(indices(reloaded, primitive))
    assert len(reloaded.d["textures"]) == 2 and "TANGENT" in primitive["attributes"]
    assert sum(len(m["primitives"]) for m in reloaded.d["meshes"]) == 1
    assert count == sum(len(faces) for _, faces in chunks)
    old = GLB(game / relative)
    old_tri = sum(len(indices(old, part)) if "indices" in part else len(vertices(old, part)["POSITION"]) // 3
                  for mesh in old.d["meshes"] for part in mesh["primitives"])
    return {"old_triangles": old_tri, "triangles": count, "old_bytes": (game / relative).stat().st_size,
            "bytes": path.stat().st_size, "primitives": 1}


def wharf(game, library, poses, candidate):
    water_model = GLB(game / "quality_models/river.glb")
    water_levels = vertices(water_model, first(water_model))["POSITION"][:, 1]
    assert np.ptp(water_levels) < 1e-7
    water = float(water_levels[0])
    water_y = (water + .0014 - LOTUS_ORIGIN[1]) / LOTUS_SCALE
    profile = RiverProfile(game / "quality_models/river.glb")
    model_parts = library_parts(library)
    enemy_lo, enemy_hi = hull_box(game / VESSEL)
    skiff_lo, skiff_hi = hull_box(game / "quality_models/moored-skiff.glb")
    # Gangboard fixture envelope from DockBerth.gangplankFixtures.
    ramp = np.array([[50.515, 51.10, 0.]])
    skiff = np.array([[49.8, 51.18, 0.]])
    rotation = transform(LOTUS_YAW)

    def world(local):
        return local @ rotation.T * LOTUS_SCALE + LOTUS_ORIGIN

    chunks = []
    samples = []
    for i, (x, z, scale, yaw, extra) in enumerate(PADS):
        offset = np.array([x, water_y, z])
        group = []
        for name in ("leaf_main", *extra):
            piece = place(model_parts[name], math.radians(yaw), scale, offset, .92 + i % 3 * .025)
            group.append(piece)
            ys = world(piece[0]["POSITION"])[:, 1]
            if name == "leaf_main":
                assert ys.min() < water < ys.max(), (i, name)
                blade = [float(ys.min() - water), float(ys.max() - water)]
            if name.startswith("stem"):
                assert ys.min() < water and ys.max() > water + (.10 if name == "stem_flower" else .06), (i, name)
        points = world(area_points(group))
        xy = points[:, XZ]
        ferry = swept_clearance(xy, poses[:1081], enemy_lo - [.37, .07], enemy_hi + [.37, .07])
        siege = swept_clearance(xy, poses[1081:], enemy_lo - [.37, .07], enemy_hi + [.37, .07])
        berthed = swept_clearance(xy, skiff, skiff_lo - .10, skiff_hi + .10)
        board = swept_clearance(xy, ramp, [-.30, 0], [.30, 1.57])
        margin = -float(max(profile.edge(points[:, 0], points[:, 2])))
        assert min(ferry, siege, berthed, board) > .20 and margin > .15, (i, ferry, siege, berthed, board, margin)
        samples.append({"pad": i + 1, "blade_relative_water_H": blade, "ferry_H": ferry, "siege_H": siege,
                        "moored_skiff_H": berthed, "gangboard_H": board, "water_edge_H": margin})
        chunks.extend(group)
    old = GLB(game / LOTUS)
    old_pos = np.concatenate([vertices(old, p)["POSITION"] for m in old.d["meshes"] for p in m["primitives"]])
    local = area_points(chunks)
    assert (local.min(0)[XZ] >= old_pos.min(0)[XZ] - .01).all(), (bounds(local), bounds(old_pos))
    assert (local.max(0)[XZ] <= old_pos.max(0)[XZ] + .01).all(), (bounds(local), bounds(old_pos))
    stats = deploy_model(game, library, chunks, LOTUS, candidate)
    return stats | {"water_Y_H": water, "world_bounds": bounds(world(local)), "groups": samples,
                    "ferry_samples": 1081, "siege_samples": len(poses) - 1081}


def field(game, library, candidate):
    groups = parts(library)
    plants = []
    root_points = []
    for i, (x, z, variant, scale, yaw) in enumerate(STALKS):
        for name, attrs, faces in groups[variant]:
            chunk = place((attrs, faces), math.radians(yaw), scale, [x, 0, z], .88 + i % 4 * .035)
            plants.append(chunk)
            if name == "stem":
                pts = chunk[0]["POSITION"]
                root_points.append(pts[pts[:, 1] < pts[:, 1].min() + .008])
    local = area_points(plants)
    lo, hi = local.min(0), local.max(0)
    scale = float(min(FIELD_FIT / (hi - lo)))
    rotation = transform(FIELD_YAW)
    center = np.array([(hi[0] + lo[0]) * .5, lo[1], (hi[2] + lo[2]) * .5])
    origin = FIELD_CENTER - (center @ rotation.T) * scale
    world = local @ rotation.T * scale + origin
    bank = BankSurface(game)
    root_depths = []
    surface_clearance = []
    for points in root_points:
        roots = points @ rotation.T * scale + origin
        gap = [bank.height(point[XZ]) - point[1] for point in roots]
        assert min(gap) >= .020 and max(gap) <= .08, gap
        root_depths.append([min(gap), max(gap)])
    for point in world:
        assert math.isfinite(bank.height(point[XZ]))
        surface_clearance.append(float(point[1] - bank.height(point[XZ])))
    # The two adjacent dry strips are checked separately by the native player.
    assert world[:, 2].min() > 96.02 and world[:, 2].max() < 96.88
    old = GLB(game / REEDS)
    old_pos = np.concatenate([vertices(old, p)["POSITION"] for m in old.d["meshes"] for p in m["primitives"]])
    old_scale = float(min(FIELD_FIT / np.ptp(old_pos, axis=0)))
    stats = deploy_model(game, library, plants, REEDS, candidate)
    return stats | {"root_depths_H": root_depths, "runtime_scale": scale, "runtime_origin": origin.tolist(),
                    "world_bounds": bounds(world), "old_fitted_width_H": float(np.ptp(old_pos[:, 0]) * old_scale),
                    "old_root_gap_H": -bank.height(FIELD_CENTER[XZ]),
                    "height_above_ground_H": max(surface_clearance)}


def landing_reeds(game, library, poses, candidate):
    groups = parts(library)
    plants = []
    burial = []
    bank = BankSurface(game)
    profile = RiverProfile(game / "quality_models/river.glb")
    for i, (x, z, variant, scale, yaw) in enumerate((
        (-.38,.14,1,.72,87), (-.23,.12,0,.61,181), (-.1,.055,2,.73,240),
        (.05,-.025,1,.69,6), (.14,-.037,0,.59,112), (.24,-.08,2,.63,139),
        (.36,-.16,1,.65,288),
    )):
        for name, attrs, faces in groups[variant]:
            piece = place((attrs,faces), math.radians(yaw), scale, [x,0,z], .90 + i % 3 * .035)
            plants.append(piece)
            if name == "stem":
                local = piece[0]["POSITION"]
                roots = local[local[:, 1] < local[:, 1].min() + .008] + LANDING_ANCHOR
                depths = [bank.height(point[XZ]) - point[1] for point in roots]
                assert .025 < min(depths) <= max(depths) < .085, (i, depths)
                burial.extend(depths)
    world = area_points(plants) + LANDING_ANCHOR
    xy = world[:, XZ]
    hull_lo, hull_hi = hull_box(game / VESSEL)
    boat = swept_clearance(xy, poses, hull_lo - [.37,.07], hull_hi + [.37,.07])
    stairs = float(45.975 - world[:, 0].max())
    edge = profile.edge(world[:, 0], world[:, 2])
    assert float(min(edge)) > .07 and max(edge) < .82 and boat > 1.0 and stairs > .65, (min(edge), max(edge), boat, stairs)
    willow = GLB(game / "scene_new/95-willow-tree-color.glb")
    triangles = []
    for mesh in willow.d["meshes"]:
        for part in mesh["primitives"]:
            coordinates = vertices(willow, part)["POSITION"]
            faces = coordinates[indices(willow, part)] if "indices" in part else coordinates.reshape(-1, 3, 3)
            triangles.append(faces * .98 + [45.03, 0, 57.55])
    trunk = np.concatenate(triangles)
    trunk = trunk[trunk[:, :, 1].min(1) <= world[:, 1].max()]
    reed = np.concatenate([data["POSITION"][face] + LANDING_ANCHOR for data, face in plants])
    reed_lo, reed_hi = reed[:, :, XZ].min(1), reed[:, :, XZ].max(1)
    trunk_lo, trunk_hi = trunk[:, :, XZ].min(1), trunk[:, :, XZ].max(1)
    gaps = np.maximum(reed_lo[:, None] - trunk_hi[None], trunk_lo[None] - reed_hi[:, None])
    trunk_margin = float(np.linalg.norm(np.maximum(gaps, 0), axis=2).min())
    assert trunk_margin > .08, trunk_margin
    stats = deploy_model(game, library, plants, LANDING, candidate)
    return stats | {"world_bounds": bounds(world), "ferry_and_siege_margin_H": boat,
                    "willow_surface_projected_clearance_lower_bound_H": trunk_margin,
                    "quay_step_margin_H": stairs, "minimum_root_burial_H": min(burial),
                    "bank_edge_range_H": [float(min(edge)), float(max(edge))]}


def edit_placement(game, candidate):
    props = Path("ChapterProps.lua")
    source = (game / props).read_bytes().decode("utf8")
    old = 'place(root,"scene_new/props_r04/landing-reed-clump.glb",45.63,-.095,52.165)'
    x, y, z = LANDING_ANCHOR
    revised = f'place(root,"{LANDING.as_posix()}",{x},{y},{z})'
    assert source.count(old) + source.count(revised) == 1
    (candidate / props).write_bytes(source.replace(old, revised).encode("utf8"))

    path = Path("LayoutR02Data.lua")
    source = (game / path).read_bytes().decode("utf8")
    old, new = '["id"]="F-REEDS",["pos"]={157.5,0,96.45}', '["id"]="F-REEDS",["pos"]={157.5,-0.063,96.45}'
    assert source.count(old) + source.count(new) == 1
    (candidate / path).write_bytes(source.replace(old, new).encode("utf8"))
    path = Path("authoring/map-r02/layout-r02-additions.json")
    source = (game / path).read_bytes().decode("utf8")
    pattern = r'(\{"id":"F-REEDS",[^\r\n}]+?)(?:"base_y":-0.063,)?"mode":'
    revised, changes = re.subn(pattern, r'\g<1>"base_y":-0.063,"mode":', source)
    assert changes == 1
    json.loads(revised)
    (candidate / path).parent.mkdir(parents=True, exist_ok=True)
    (candidate / path).write_bytes(revised.encode("utf8"))


def main(game, review, pose_file):
    candidate = review / "candidate-assets"
    evidence = game / "evidence"
    lotus = GLB(evidence / "quality-r104-lotus/work/lotus-library.glb")
    reeds = GLB(evidence / "quality-r105-reeds/work/reed-library.glb")
    poses = load_poses(pose_file)
    assert poses.shape == (1766, 3)
    result = {"wharf": wharf(game, lotus, poses, candidate), "field": field(game, reeds, candidate),
              "landing": landing_reeds(game, reeds, poses, candidate)}
    edit_placement(game, candidate)
    (review / "plant-fit.json").write_text(json.dumps(result, indent=2) + "\n", encoding="utf8")
    for name, stats in result.items():
        print(name, stats["old_triangles"], "->", stats["triangles"], "triangles;",
              stats["old_bytes"], "->", stats["bytes"], "bytes")


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("review", type=Path)
    cli.add_argument("poses", type=Path)
    args = cli.parse_args()
    main(Path.cwd(), args.review, args.poses)
