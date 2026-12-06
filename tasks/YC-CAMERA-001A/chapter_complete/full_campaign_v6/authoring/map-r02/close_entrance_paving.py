"""Fit the existing V6 paving meshes to their stairs and open the curb crossings."""
import argparse
import json
from pathlib import Path

import numpy as np

from align_market_shelf import GAME, GLB, HERE, replace_values


PAVING = Path("scene_new/layout_r02/map-batch.glb")
DOORWAYS = Path("quality_models/doorways.glb")
TERRAIN = Path("scene_new/static-terrain.glb")
VERGES = Path("quality_models/road-verges.glb")
DECOR = Path("scene_new/static-decor.glb")
OVERVIEW = Path("scene_new/overview-static-decor.glb")
ENTRANCES = ("smith-main", "south-house-01")


def matches(rows, point):
    return np.isclose(rows, point, rtol=0, atol=3e-5).all(axis=1)


def pair_coordinates(array, old, new):
    changed = 0
    for pos, target in zip(old, new, strict=True):
        affected = matches(array, pos)
        if affected.any():
            array[affected] = target
            changed += affected.sum()
        else:
            assert matches(array, target).any(), f"Missing paving corner at {pos} or {target}"
    return int(changed)


def save(model, output, relative):
    path = output / relative
    path.parent.mkdir(parents=True, exist_ok=True)
    model.save(path)


def courtyard(baseline, output, polygon):
    batch = GLB(baseline / PAVING)
    part = batch.d["meshes"][0]["primitives"][0]
    index = part["attributes"]["POSITION"]
    points = batch.read(index)
    original = ((111.6, .018, 33.45), (119.5, .018, 33.50))
    fitted = [(x, .018, z) for x, z in polygon[:2]]
    changed = pair_coordinates(points, original, fitted)
    # Keep the existing texture coordinates. The front course is stretched by
    # less than 4%, and the old edge color reaches the stair skirt immediately.
    replace_values(batch, index, points)
    save(batch, output, PAVING)
    return changed


def doorway_bands(baseline, output, approved):
    model = GLB(baseline / DOORWAYS)
    primitive, = model.d["meshes"][0]["primitives"]
    index = primitive["attributes"]["POSITION"]
    original = model.read(index)
    adjusted = original.copy()
    footprints = {}
    report = {}
    for key in ENTRANCES:
        building = next(row for row in approved["structures"] if row["id"] == key)
        profile = building["profileH"]
        cx, cz = building["centerH"]
        assert building["facing"] == "south"
        tread_end = cz + profile["depth"] / 2 + profile["tread"] * profile["stepCount"]
        half = profile["doorWidth"] / 2 + .10
        stop = tread_end - .027
        ring = np.array(approved["entranceAccess"][key]["bandH"]["coordinates"][0][:-1])
        near = ring[ring[:, 1] < ring[:, 1].mean()]
        far = ring[ring[:, 1] > ring[:, 1].mean()]
        fitted = np.array(((cx-half, stop), (cx+half, stop)))
        near = near[np.argsort(near[:, 0])]
        old3 = [(x, .014, z) for x, z in near]
        new3 = [(x, .014, z) for x, z in fitted]
        count = pair_coordinates(adjusted, old3, new3)
        far = far[np.argsort(far[:, 0])]
        footprints[key] = np.array([fitted[0], fitted[1], far[1], far[0]])
        report[key] = {"first_riser_z": tread_end, "gaps_before": (near[:, 1]-tread_end).tolist(),
                       "overlap": tread_end-stop, "new_width_at_step": 2*half, "moved_vertices": count}
    replace_values(model, index, adjusted)
    save(model, output, DOORWAYS)

    batch = GLB(baseline / TERRAIN)
    door, = [node["mesh"] for node in batch.d["nodes"] if node.get("name") == "doorways"]
    index = batch.d["meshes"][door]["primitives"][0]["attributes"]["POSITION"]
    np.testing.assert_array_equal(batch.read(index), original)
    replace_values(batch, index, adjusted)
    save(batch, output, TERRAIN)
    return footprints, report


def inside(points, polygon, padding=0):
    edges = np.roll(polygon, -1, axis=0) - polygon
    diff = points[:, None, :] - polygon
    signed = edges[:, 0]*diff[:, :, 1] - edges[:, 1]*diff[:, :, 0]
    distance = signed / np.linalg.norm(edges, axis=1)
    return (distance.min(axis=1) >= -padding) | (distance.max(axis=1) <= padding)


def components(xyz, triangles):
    unique, inverse = np.unique(xyz, axis=0, return_inverse=True)
    parent = list(range(len(unique)))

    def root(vertex):
        while parent[vertex] != vertex:
            parent[vertex] = parent[parent[vertex]]
            vertex = parent[vertex]
        return vertex

    for a, b, c in inverse[triangles]:
        origin = root(a)
        parent[root(b)] = origin
        parent[root(c)] = origin
    return np.array([root(i) for i in inverse[triangles[:, 0]]])


def rows_key(array):
    return np.ascontiguousarray(array.astype("<f4", copy=False)).view("V12").ravel()


def shorten_indices(model, index, indices):
    accessor = model.d["accessors"][index]
    view = model.d["bufferViews"][accessor["bufferView"]]
    data = np.ascontiguousarray(indices).ravel()
    start = view.get("byteOffset", 0)
    assert not accessor.get("byteOffset") and "byteStride" not in view and data.size > 0
    assert view["byteLength"] == accessor["count"]*data.dtype.itemsize
    model.buf[start:start + data.nbytes] = data.tobytes()
    view["byteLength"] = data.nbytes
    accessor.update(count=int(data.size), min=[int(data.min())], max=[int(data.max())])


def curb_openings(baseline, output, footprints):
    source = GLB(baseline / VERGES)
    part, = source.d["meshes"][0]["primitives"]
    xyz = source.read(part["attributes"]["POSITION"])
    faces = source.read(part["indices"]).reshape(-1, 3)
    groups = components(xyz, faces)
    vertices = xyz[faces]
    selected = {}
    for key, polygon in footprints.items():
        low, high = polygon.min(0), polygon.max(0)
        centroids = vertices.mean(axis=1)[:, [0, 2]]
        near = ((centroids >= low-.15) & (centroids <= high+.15)).all(axis=1)
        ids = np.unique(groups[near][inside(centroids[near], polygon, .018)])
        selected[key] = ids.tolist()
    affected = np.isin(groups, [i for ids in selected.values() for i in ids])
    keys = np.unique(rows_key(vertices[affected].reshape(-1, 3)))

    for path in (VERGES, DECOR, OVERVIEW):
        model = GLB(baseline / path)
        removed = 0
        for mesh in model.d["meshes"]:
            for primitive in mesh["primitives"]:
                if "indices" not in primitive:
                    continue
                pos = model.read(primitive["attributes"]["POSITION"])
                hit = np.isin(rows_key(pos), keys)
                if not hit.any():
                    continue
                i = primitive["indices"]
                indices = model.read(i).reshape(-1, 3)
                remove = hit[indices].all(axis=1)
                assert np.array_equal(remove, hit[indices].any(axis=1)), "Curb shares retained faces"
                shorten_indices(model, i, indices[~remove])
                removed += int(remove.sum())
        assert removed == int(affected.sum()), (path, removed, int(affected.sum()))
        save(model, output, path)
    return {"units": {key: len(ids) for key, ids in selected.items()},
            "removed_triangles_in_each_render_path": int(affected.sum())}


def main(baseline, output):
    approved = json.loads((GAME.parents[2] / "YC-012A/source/MAP007.json").read_bytes())
    layout = json.loads((HERE / "layout-r01.json").read_bytes())
    forecourt = np.array(next(row["polygon"] for row in layout["plots"] if row["id"] == "04-1"))
    hall = courtyard(baseline, output, forecourt)
    bands, geometry = doorway_bands(baseline, output, approved)
    bands["ancestral-main"] = forecourt
    openings = curb_openings(baseline, output, bands)
    report = {"hall_vertices": hall, "doorways": geometry, "curbs": openings}
    (output.parent / "geometry.json").write_text(json.dumps(report, indent=2)+"\n", encoding="utf-8")
    print(report)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--baseline", type=Path, default=GAME)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    main(args.baseline, args.output)
