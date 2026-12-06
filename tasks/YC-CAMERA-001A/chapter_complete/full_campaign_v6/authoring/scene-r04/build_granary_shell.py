"""Make the fitted wall kit for the existing granary and its two scene batches."""

import argparse
from collections import Counter
import io
import json
from pathlib import Path
from uuid import NAMESPACE_URL, uuid5

import numpy as np
from PIL import Image

from build_estate_pond_walk import write_closed_white
from build_estate_villa import board
from build_props import Asset, GAME, finish, maps, surface
from build_road_props import pack_charts
from install_farm_terraces import compact
from restore_gable_panels import RoofAtlas, indices


NAME = "granary-shell"
WALLS = ("front", "left", "right", "rear")
PATHS = {wall: f"models/granary-main_{wall}.glb" for wall in WALLS}
BATCHES = ("scene_new/explore-outlying-buildings.glb", "scene_new/tactical-scene.glb")
ASSEMBLY = {NAME: "warehouse-authoring/granary-shell.glb"}
ORIGIN = np.array((107.1637, 0, 94.27104))
ROTATION = np.array(((0, 0, 1), (0, 1, 0), (-1, 0, 0)))
BASE, TOP = .35, 2.82
BAKE = (.0040, .0026, .043, .013, .025)
PACK = {NAME: (1536, (108, 96, 84, 76, 68, 60, 52, 44))}

surface.MATERIALS.update({
    "granary-lime": ((188, 170, 140), .95, "stone"),
    "granary-mortar": ((111, 106, 93), .98, "stone"),
    "granary-quarry-0": ((142, 134, 116), .93, "stone"),
    "granary-quarry-1": ((150, 141, 121), .94, "stone"),
    "granary-quarry-2": ((131, 129, 116), .94, "stone"),
    "granary-quarry-3": ((153, 147, 130), .94, "stone"),
    "granary-quarry-4": ((141, 127, 110), .95, "stone"),
    "granary-sill": ((151, 139, 117), .93, "stone"),
    "granary-stock-elm": ((113, 80, 53), .90, "wood"),
    "granary-wall-plate": ((98, 70, 49), .91, "wood"),
})


def window_bay(asset, panel, opening, inner, outer, material):
    # The window reveal and the uninterrupted plaster share welded edges.
    # No hidden caps run vertically through the visible panel.
    def ring(bounds):
        x0, x1, y0, y1 = bounds
        return [(x0,y0),(x1,y0),(x1,y1),(x0,y1)]

    band = ring(panel)+ring(opening)
    vertices = [(x, y, z) for z in (outer, inner) for x, y in band]
    faces = []
    for i in range(4):
        j = (i+1) % 4
        front = (i, j, j+4, i+4)
        faces.extend((front, tuple(v+8 for v in reversed(front)),
                      (j,i,i+8,j+8), (i+4,j+4,j+12,i+12)))
    asset.add("front::Continuous plaster bay with vent reveal", vertices, faces, material)


def wall_mesh():
    asset = Asset(NAME, (5.5, TOP, 4.65))
    for wall in WALLS:
        end_wall = wall in ("left", "right")
        sign = -1 if wall in ("rear", "left") else 1
        span = 2.165 if end_wall else 2.75
        inner, outer = (2.59, 2.75) if end_wall else (2.165, 2.325)

        def part(label, a, b, y0, y1, v0, v1, role):
            low, high = sorted((sign*v0, sign*v1))
            limits = (low, high, y0, y1, a, b) if end_wall else (a, b, y0, y1, low, high)
            board(asset, f"{wall}::{label}", limits, role)

        if wall == "front":
            window_bay(asset,(-2.75,-.82,.737,2.668),(-1.98,-1.49,2.07,2.36),
                       inner,outer-.025,"granary-lime")
            pieces = ((-.82, .82, 2.05, TOP), (.82, span, BASE, TOP))
            piers = ((-span, -.82), (.82, span))
        else:
            pieces = ((-span, span, BASE, TOP),)
            piers = ((-span, span),)

        for i, (a, b, low, high) in enumerate(pieces):
            low = max(low, .737)
            part(f"Recessed lime infill {i}", a, b, low, min(high, 2.668),
                 inner+(.032 if wall != "front" else 0), outer-.025, "granary-lime")
        part("Continuous eave wall plate", -span, span, 2.668, TOP,
             inner, outer-.014, "granary-wall-plate")
        for index, (a, b) in enumerate(piers):
            part(f"Masonry footing bed {index}", a, b, BASE, .702,
                 inner, outer-.038, "granary-mortar")
            part(f"Drip course {index}", a, b, .702, .737,
                 inner, outer, "granary-sill")
            for course in range(2):
                breaks = [a]
                at = a + (.41 if course else .66)
                while at < b-.25:
                    breaks.append(at)
                    at += (.63, .74, .58, .69)[len(breaks) % 4]
                breaks.append(b)
                for j, (l, r) in enumerate(zip(breaks, breaks[1:])):
                    low = BASE+course*.176+.004
                    inset = .006+(j%3)*.003
                    l += .005 if j > 0 else 0
                    r -= .005 if j < len(breaks)-2 else 0
                    tone = (j*3+course+WALLS.index(wall)) % 5
                    part(f"Bonded fieldstone {index}.{course}.{j}", l, r, low, low+.165,
                         outer-.041, outer-inset, f"granary-quarry-{tone}")

        if end_wall:
            # Connect the existing front and rear corner frames to the side bays.
            for i, center in enumerate((-2.092, -.77, .77, 2.092)):
                part(f"Side frame post {i}", center-.073, center+.073,
                     .737, 2.668, outer-.034, outer-.003, "granary-stock-elm")
        if wall != "front":
            # Slim internal battens stand within the original wall envelope.
            # Recess the plaster on the room side between these battens.
            part("Interior lower jamb rail", -span, span, .745, .828,
                 inner, inner+.040, "granary-wall-plate")
            for i, center in enumerate((-1.82, -.61, .61, 1.82)):
                part(f"Interior tie {i}", center-.041, center+.041, .828, 2.668,
                     inner, inner+.042, "granary-stock-elm")
    return asset


def plaster(source, base):
    for part in source["parts"]:
        if part["role"] != "granary-lime":
            continue
        for face, chart in zip(part["faces"], part["uvs"]):
            xyz = np.asarray(part["vertices"])[list(face)]
            span = np.ptp(xyz, axis=0)
            if span[1] < .18 or max(span[0], span[2]) < .26:
                continue
            uv = np.asarray(chart)*source["atlasSize"]
            axes = (0 if span[0] > span[2] else 2, 1)
            a, b = np.linalg.lstsq(np.column_stack((uv, np.ones(len(uv)))), xyz[:, axes], rcond=None)[0].T
            x0, y0 = np.maximum(np.floor(uv.min(0)).astype(int)-2, 0)
            x1, y1 = np.minimum(np.ceil(uv.max(0)).astype(int)+3, source["atlasSize"])
            py, px = np.mgrid[y0:y1, x0:x1]
            u = a[0]*px+a[1]*py+a[2]
            y = b[0]*px+b[1]*py+b[2]
            tide = .805+.036*np.sin(u*6.9)+.018*np.sin(u*15+y*5)
            damp = np.clip((tide-y)*14, 0, .94)
            eave = np.exp(-np.maximum(2.67-y, 0)*15)
            plaster_cloud = (np.sin(u*7+y*6)*np.sin(y*12-u*14) +
                             .5*np.sin(u*18+y*23) + .22*np.sin(u*124+y*111))
            tone = damp[..., None]*(-22, -20, -12) + eave[..., None]*(-12, -11, -8)
            tone = tone+2.8*plaster_cloud[..., None]
            patch = base[y0:y1, x0:x1]
            patch[:] = np.rint(np.clip(np.array((188, 170, 140))+tone, 0, 255)).astype(np.uint8)


def parts_in(source, wall):
    return {"parts": [p for p in source["parts"] if p["name"].startswith(wall+"::")]}


def images_from(model):
    pictures = []
    for image in model.d["images"]:
        view = model.d["bufferViews"][image["bufferView"]]
        start = view.get("byteOffset", 0)
        with Image.open(io.BytesIO(model.buf[start:start+view["byteLength"]])) as source:
            pictures.append(source.convert("RGB"))
    return pictures


def split_export(work, stage, source, pictures, paths=PATHS):
    for wall, relative in paths.items():
        target = work.parent/stage/relative
        target.parent.mkdir(parents=True, exist_ok=True)
        attrs = surface.attributes(surface.prop_faces(parts_in(source, wall)))
        surface.export(target, [(attrs, tuple(np.asarray(p) for p in pictures))])


def wall_white(work, asset, combined, bake):
    write_closed_white(asset, work, combined, bake)
    file = work/asset.name/"white.bbmodel"
    model = json.loads(file.read_bytes())
    model["groups"], model["outliner"] = [], []
    for wall in WALLS:
        group = str(uuid5(NAMESPACE_URL, asset.name+"/"+wall))
        model["groups"].append({"name": wall.title(), "uuid": group, "origin": [0, 0, 0],
                                "rotation": [0, 0, 0], "export": True, "visibility": True})
        model["outliner"].append({"uuid": group, "children": [
            element["uuid"] for element in model["elements"] if element["name"].startswith(wall+"::")
        ]})
    file.write_text(json.dumps(model), encoding="utf-8")


def white(work):
    wall_white(work, wall_mesh(), ASSEMBLY[NAME], BAKE)


def wall_maps(work, key, combined, paths, pack, details):
    maps(work, (key,), combined, pack, details=details, packer=pack_charts)
    folder = work/key
    source = json.loads((folder/"mesh.json").read_bytes())
    white_atlas = tuple(np.full((16, 16, 3), rgb, dtype=np.uint8)
                        for rgb in ((188, 178, 160), (255, 237, 0), (128, 128, 255)))
    split_export(work, "white-assets", source, white_atlas, paths)
    orm = Image.open(folder/"orm.png").convert("RGB")
    checker = Image.open(folder/"checker.png").convert("RGB")
    normal = Image.new("RGB", orm.size, (128, 128, 255))
    split_export(work, "checker-assets", source, (checker, orm, normal), paths)


def unwrap(work):
    wall_maps(work, NAME, ASSEMBLY, PATHS, PACK, plaster)


def face_keys(triangles, offset=0):
    return [tuple(sorted(map(tuple, tri))) for tri in np.rint(triangles*1000+offset).astype(np.int32)]


def overhead_faces(source):
    visible = []
    for part in source["parts"]:
        if "Interior " in part["name"]:
            continue
        wall = part["name"].split("::", 1)[0]
        axis = 0 if wall in ("left", "right") else 2
        sign = -1 if wall in ("left", "rear") else 1
        position = np.asarray(part["vertices"])
        depth = sign*position[:, axis]
        keep = [i for i, face in enumerate(part["faces"])
                if np.max(depth[list(face)]) > depth.min()
                and np.max(position[list(face), 1]) > position[:, 1].min()]
        visible.append(dict(part, faces=[part["faces"][i] for i in keep],
                            uvs=[part["uvs"][i] for i in keep]))
    return surface.attributes(surface.prop_faces({"parts": visible}))


def append_in_batch(path, baseline, candidate, attrs, pictures, *,
                    paths=PATHS, origin=ORIGIN, rotation=ROTATION,
                    marker="ycGranaryShell", asset_name=NAME, remove_trim=()):
    model = surface.GLB(baseline/path)
    prim = model.d["meshes"][0]["primitives"][1]
    original = {k: model.read(i) for k, i in prim["attributes"].items()}
    xyz = original["POSITION"]
    ids = indices(model, prim, len(xyz)).reshape(-1, 3)
    expected = Counter()
    for filename in paths.values():
        src = surface.GLB(baseline/filename)
        p = src.d["meshes"][0]["primitives"][0]
        points = src.read(p["attributes"]["POSITION"])
        tris = points[indices(src, p, len(points)).reshape(-1, 3)]
        expected.update(face_keys(tris@rotation+origin))
    found = Counter()
    keep = []
    for face, key in zip(ids, face_keys(xyz[ids])):
        if key in expected:
            found[key] += 1
        else:
            keep.append(face)
    assert found == expected, path
    kept = np.asarray(keep, dtype=np.uint32)
    prim["indices"] = model.acc(kept.ravel(), "SCALAR", 5125 if len(xyz)>65535 else 5123)
    masks = {1: kept.ravel()}
    if len(remove_trim):
        trim = model.d["meshes"][0]["primitives"][0]
        points = model.read(trim["attributes"]["POSITION"])
        faces = indices(model,trim,len(points)).reshape(-1,3)
        trims = Counter(face_keys(np.asarray(remove_trim)@rotation+origin,.176))
        present = Counter()
        rest = []
        for face, key in zip(faces,face_keys(points[faces],.176)):
            if key in trims:
                present[key] += 1
            else:
                rest.append(face)
        assert present==trims,(path,sum(present.values()),sum(trims.values()))
        masks[0]=np.asarray(rest,dtype=np.uint32).ravel()
        trim["indices"]=model.acc(masks[0],"SCALAR",5125 if len(points)>65535 else 5123)
    destination = model.d["meshes"][0]["primitives"][-1]
    current = {k: model.read(i) for k, i in destination["attributes"].items()}
    count = len(current["POSITION"])
    old = indices(model, destination, count)
    atlas = RoofAtlas(model, destination)
    for tile in (384, 256, 192, 160, 128, 112, 96, 80):
        try:
            offset, scale = atlas.add(pictures, tile)
            break
        except AssertionError:
            if tile == 80:
                raise
    extra = {k: np.asarray(v, dtype=np.float32).copy() for k, v in attrs.items()}
    extra["POSITION"] = extra["POSITION"]@rotation+origin
    extra["NORMAL"] = extra["NORMAL"]@rotation
    extra["TANGENT"][:, :3] = extra["TANGENT"][:, :3]@rotation
    extra["TEXCOORD_0"] = extra["TEXCOORD_0"]*scale+offset
    if "COLOR_0" in current:
        extra["COLOR_0"] = np.ones((len(extra["POSITION"]), current["COLOR_0"].shape[1]))
    destination["attributes"] = {
        k: model.acc(np.concatenate((v, extra[k])), f"VEC{v.shape[1]}") for k, v in current.items()
    }
    end = count+len(extra["POSITION"])
    destination["indices"] = model.acc(np.concatenate((old, np.arange(count, end))), "SCALAR",
                                       5125 if end>65535 else 5123)
    atlas.embed()
    compact(model)
    model.d["asset"].setdefault("extras", {})[marker] = asset_name
    out = candidate/path
    out.parent.mkdir(parents=True, exist_ok=True)
    model.save(out)
    # Reopen the packed GLB and verify that each legacy draw kept its untouched
    # triangle attributes in the same order after compaction.
    old_model = surface.GLB(baseline/path)
    new_model = surface.GLB(out)
    for slot, (old_draw, new_draw) in enumerate(zip(old_model.d["meshes"][0]["primitives"],
                                                   new_model.d["meshes"][0]["primitives"], strict=True)):
        for field, accessor in old_draw["attributes"].items():
            data = old_model.read(accessor)
            old_order = indices(old_model, old_draw, len(data))
            old_order = masks.get(slot,old_order)
            new_data = new_model.read(new_draw["attributes"][field])
            new_order = indices(new_model, new_draw, len(new_data))[:len(old_order)]
            np.testing.assert_array_equal(data[old_order], new_data[new_order])
    return {"removed_triangles": sum(found.values()), "inserted_triangles": (end-count)//3,
            "removed_trim_triangles": len(remove_trim),
            "atlas_tile_pixels": round(float(scale[0])*atlas.w), "preserved_other_triangles": True}


def vent_clearance(source, sections=((-.82, .82, BASE, 2.05), (-1.98, -1.49, 2.07, 2.36))):
    front = parts_in(source, "front")
    positions = np.asarray(surface.attributes(surface.prop_faces(front))["POSITION"]).reshape(-1, 3, 3)
    # Project the exterior wall onto the opening plane. A triangle belonging
    # to the drilled reveals has zero area in this plane.
    for section, count in zip(sections,(29,17),strict=True):
        x0, x1, y0, y1 = section
        px, py = np.meshgrid(np.linspace(x0+.003, x1-.003, count), np.linspace(y0+.003, y1-.003, count))
        samples = np.column_stack((px.ravel(), py.ravel()))
        for tri in positions[:, :, :2]:
            e, f = tri[1]-tri[0], tri[2]-tri[0]
            area = e[0]*f[1]-e[1]*f[0]
            if abs(area) < 1e-8:
                continue
            delta = samples-tri[0]
            u = (delta[:, 0]*f[1]-delta[:, 1]*f[0])/area
            v = (e[0]*delta[:, 1]-e[1]*delta[:, 0])/area
            assert not np.any((u>=0) & (v>=0) & (u+v<=1)), "Wall geometry in an opening"
    return {"door": [sections[0][1]-sections[0][0],sections[0][3]-sections[0][2]],
            "vent": [sections[1][1]-sections[1][0],sections[1][3]-sections[1][2]],
            "open_section_samples": 29**2+17**2}


def measure_walls(source,baseline,paths):
    measurements = {}
    for wall, name in paths.items():
        old = surface.GLB(baseline/name)
        prim = old.d["meshes"][0]["primitives"][0]
        points = old.read(prim["attributes"]["POSITION"])
        attrs = surface.attributes(surface.prop_faces(parts_in(source, wall)))
        xyz = np.asarray(attrs["POSITION"])
        error = np.r_[xyz.min(0)-points.min(0), xyz.max(0)-points.max(0)]
        assert np.max(np.abs(error)) < .00002, (wall, error)
        measurements[wall] = {"triangle_count": len(xyz)//3, "bounds_delta_H": error.tolist()}
    return measurements


def finalize(work, baseline):
    root = work.parent
    finish(work, (NAME,), ASSEMBLY, (768, 384, 512))
    candidate = root/"candidate-assets"
    source = json.loads((work/NAME/"mesh.json").read_bytes())
    openings = vent_clearance(source)
    pictures = images_from(surface.GLB(candidate/ASSEMBLY[NAME]))
    split_export(work, "candidate-assets", source, pictures)
    attrs = overhead_faces(source)
    patched = {name: append_in_batch(name, baseline, candidate, attrs, pictures) for name in BATCHES}
    assembled = {"walls": measure_walls(source,baseline,PATHS), "openings_H": openings, "batches": patched}
    (root/"assembly.json").write_text(json.dumps(assembled, indent=2)+"\n")


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("stage", choices=("white", "maps", "finish"))
    cli.add_argument("--work", required=True, type=Path)
    cli.add_argument("--baseline", type=Path, default=GAME)
    args = cli.parse_args()
    if args.stage == "finish":
        finalize(args.work, args.baseline)
    else:
        {"white": white, "maps": unwrap}[args.stage](args.work)
