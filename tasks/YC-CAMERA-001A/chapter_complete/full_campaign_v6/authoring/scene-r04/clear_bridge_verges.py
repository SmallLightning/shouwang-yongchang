"""Remove superseded road curb pieces where they cross the two live bridge shells."""
import argparse
import json
from pathlib import Path

import numpy as np

from clear_paved_verges import BATCHES, VERGES, components, distance_inside, geometry_keys, group_triangles
from pack_shore_stones import GLB, attribute_ids, compact, indices, same_render_data, vertices

BRIDGES = ("main_bridge", "second_bridge")


def find_curbs(game, source):
    maps = json.loads((game / "../../../YC-012A/source/MAP007.json").read_bytes())
    outlines = maps["map"]["bridgeDecksH"]
    model = GLB(source / VERGES)
    (_, coordinates, faces), = group_triangles(model)
    groups = components(coordinates, faces)
    records = {name: [] for name in BRIDGES}
    removal = np.zeros(len(faces), dtype=bool)

    for name in BRIDGES:
        polygon = np.asarray(outlines[name]["coordinates"][0][:-1])
        low, high = polygon.min(0) - .75, polygon.max(0) + .75
        for group in np.unique(groups):
            selected = groups == group
            piece = coordinates[faces[selected]].reshape(-1, 3)
            plan = piece[:, [0, 2]]
            if not ((plan.max(0) > low) & (plan.min(0) < high)).all():
                continue
            distance = distance_inside(plan, polygon)
            # A curb actually straddles the old outline and is not just close
            # to it. The decorative roadway beyond the bridge must remain.
            if distance.max() <= .008 or distance.min() >= -.008:
                continue
            assert piece[:, 1].max() < .075 and selected.sum() == 16, name
            assert not np.any(removal & selected), name
            removal |= selected
            records[name].append({
                "centre_XZ_H": ((plan.min(0) + plan.max(0)) * .5).tolist(),
                "old_inset_H": float(distance.max()),
                "old_overhang_H": float(-distance.min()),
                "triangles": int(selected.sum()),
            })
    keys = geometry_keys(coordinates[faces[removal]])
    assert len(keys) == len(np.unique(keys))
    assert all(len(records[name]) == 16 for name in BRIDGES)
    return keys, records


def buffer_image(model, index):
    image = model.d["images"][index]
    view = model.d["bufferViews"][image["bufferView"]]
    start = view.get("byteOffset", 0)
    return model.buf[start:start + view["byteLength"]]


def update_model(original, output, path, keys):
    previous, modified = GLB(original), GLB(original)
    edits = {}
    removed = []
    for m, mesh in enumerate(modified.d["meshes"]):
        for p, part in enumerate(mesh["primitives"]):
            if "indices" not in part:
                continue
            data = vertices(modified, part)
            faces = indices(modified, part)
            face_keys = geometry_keys(data["POSITION"][faces])
            drop = np.isin(face_keys, keys)
            if not drop.any():
                continue
            keep = faces[~drop]
            points, remapped = np.unique(keep, return_inverse=True)
            assert keep.size and len(points)
            used = {k: a[points] for k, a in data.items()}
            component_type = 5123 if len(points) < 65536 else 5125
            part["attributes"] = attribute_ids(modified, used)
            part["indices"] = modified.acc(remapped.ravel(), "SCALAR", component_type)
            edits[m, p] = (data, keep)
            removed.append(face_keys[drop])
    assert np.array_equal(np.sort(np.concatenate(removed)), np.sort(keys)), path
    compact(modified)
    output.parent.mkdir(parents=True, exist_ok=True)
    modified.save(output)

    restored = GLB(output)
    assert previous.d["materials"] == restored.d["materials"] and previous.d["nodes"] == restored.d["nodes"]
    assert len(previous.d["images"]) == len(restored.d["images"])
    for i in range(len(previous.d["images"])):
        assert buffer_image(previous, i) == buffer_image(restored, i), (path, i)
    for m, (a, b) in enumerate(zip(previous.d["meshes"], restored.d["meshes"], strict=True)):
        for p, (left, right) in enumerate(zip(a["primitives"], b["primitives"], strict=True)):
            if (m, p) not in edits:
                assert same_render_data(previous, restored, left, right), (path, m, p)
                continue
            data, keep = edits[m, p]
            actual = vertices(restored, right)
            new_faces = indices(restored, right)
            assert left.get("material") == right.get("material") and left.get("mode") == right.get("mode")
            for key, attr in data.items():
                assert np.array_equal(attr[keep], actual[key][new_faces]), (path, m, p, key)
    return {"before_bytes": original.stat().st_size, "after_bytes": output.stat().st_size,
            "removed_triangles": len(keys), "unrelated_geometry_and_textures_exact": True}


def build(game, baseline, candidate):
    keys, bridges = find_curbs(game, baseline)
    files = {}
    for path in (VERGES, *BATCHES):
        actual = candidate / path
        assert actual.resolve() != (baseline / path).resolve(strict=True)
        files[path.as_posix()] = update_model(baseline / path, actual, path, keys)
    return {"bridges": bridges, "files": files}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("review", type=Path)
    parser.add_argument("--baseline", type=Path, default=Path.cwd())
    args = parser.parse_args()
    stats = build(Path.cwd(), args.baseline, args.review / "candidate-assets")
    (args.review / "verge-fit.json").write_text(json.dumps(stats, indent=2) + "\n", encoding="utf8")
    print({name: len(rows) for name, rows in stats["bridges"].items()})
    print(stats["files"])
