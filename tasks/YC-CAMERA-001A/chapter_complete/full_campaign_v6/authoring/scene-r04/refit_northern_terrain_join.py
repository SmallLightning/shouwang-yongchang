"""Join the north berm across the playable terrain and horizon meshes."""
import argparse
import json
from pathlib import Path

import numpy as np

from blend_horizon_ground import channels, smooth, surface
from build_roof_flues import height_at
from install_farm_terraces import compact
from refit_perimeter_ground import area, partition


OUTER = Path("landscape.glb")
INNER = Path("quality_models/land.glb")
ATTRIBUTES = ("POSITION", "NORMAL", "COLOR_0")
XZ = [0, 2]
EPS = 1.e-7
LEFT, RIGHT = 0., 149.
RIDGE = 3.6
OUTSIDE = 7.0
INNER_OVERLAP = 1.5


def load_rows(model, primitive, names):
    return np.column_stack([model.read(primitive["attributes"][key]) for key in names])


def edge_profile(points, normals):
    edge = points[(np.abs(points[:, 2]) < EPS) & (normals[:, 1] > .80)]
    assert len(edge) > 200, "Northern playable edge has changed"
    x = np.unique(edge[:, 0])
    y = np.array([edge[edge[:, 0] == t, 1].max() for t in x])
    return x, y


def clip_collar(polygon, limits):
    outside = []
    for axis, at, sign in limits:
        polygon, rest = partition(polygon, axis, at, sign)
        if len(rest) > 2 and area(rest[:, XZ]) > EPS:
            outside.append(rest)
        if len(polygon) < 3 or area(polygon[:, XZ]) <= EPS:
            return None, []
    return polygon, outside


def reindex(rows, triangles):
    changed = np.asarray(triangles).astype(np.float32).reshape(-1, rows.shape[1])
    unique, inverse = np.unique(changed, axis=0, return_inverse=True)
    original = {row.tobytes(): i for i, row in enumerate(rows)}
    appended = []
    indices = []
    for row in unique:
        i = original.get(row.tobytes())
        if i is None:
            i = len(rows) + len(appended)
            appended.append(row)
        indices.append(i)
    return np.vstack((rows, np.asarray(appended))), np.asarray(indices)[inverse].reshape(-1, 3)


def plant_edge_vertices(poly, knots):
    """Split the horizon seam's edges at the playable seam's vertices."""
    points = []
    for a, b in zip(poly, np.roll(poly, -1, axis=0)):
        points.append(a)
        if abs(a[2]) < EPS and abs(b[2]) < EPS and abs(a[0]-b[0]) > EPS:
            lo, hi = sorted((a[0], b[0]))
            x = knots[(knots > lo + EPS) & (knots < hi - EPS)]
            if a[0] > b[0]:
                x = x[::-1]
            for t in (x-a[0])/(b[0]-a[0]):
                points.append(a+t*(b-a))
    poly = np.asarray(points)
    # A triangle fan must start off the seam to keep every edge subdivision.
    return np.roll(poly, -np.argmax(np.abs(poly[:, 2])), axis=0)


def rebuild(rows, faces, bottom, cap, height, bands, deform, seam_knots=None):
    bounds = [(0, LEFT, 1), (0, RIGHT, -1), (2, bottom, 1), (2, cap, -1)]
    xyz = rows[faces][:, :, :3]
    low, high = xyz.min(1), xyz.max(1)
    selected = np.flatnonzero((high[:, 0] > LEFT) & (low[:, 0] < RIGHT) &
                              (high[:, 2] > bottom) & (low[:, 2] < cap) &
                              (low[:, 1] > -.15) & (high[:, 1] < height))
    retained = np.ones(len(faces), dtype=bool)
    patches = []
    joins = []
    areas = [0., 0.]

    def emit(poly):
        for i in range(1, len(poly)-1):
            tri = poly[[0,i,i+1]]
            horizontal = area(tri[:, XZ])
            if horizontal > EPS:
                patches.append(tri)
                areas[1] += horizontal

    for index in selected:
        source = rows[faces[index]].astype(np.float64)
        interior, exterior = clip_collar(source, bounds)
        if interior is None:
            continue
        retained[index] = False
        areas[0] += area(source[:, XZ])
        for polygon in exterior:
            emit(polygon)
        slices = []
        for at in bands:
            interior, previous = partition(interior, 2, at, 1)
            if len(previous) > 2:
                slices.append(previous)
            if len(interior) < 3:
                break
        if len(interior) > 2:
            slices.append(interior)
        for poly in slices:
            if seam_knots is not None:
                poly = plant_edge_vertices(poly, seam_knots)
            deform(poly)
            seam = np.abs(poly[:, 2]) < EPS
            joins.extend(poly[seam, :2])
            emit(poly)

    assert np.sum(~retained) > 100 and abs(areas[0]-areas[1]) < .005, areas
    rows, patch_faces = reindex(rows, patches)
    faces = np.vstack((faces[retained], patch_faces))
    assert len(rows) < 65536
    return rows, faces, np.asarray(joins), int(np.sum(~retained)), abs(areas[0]-areas[1])


def save_rows(model, primitive, names, rows, faces):
    for i, key in enumerate(names):
        size = 2 if key == "TEXCOORD_0" else 3
        primitive["attributes"][key] = model.acc(rows[:, :size], f"VEC{size}")
        rows = rows[:, size:]
    primitive["indices"] = model.acc(faces, "SCALAR", 5123)


def normals(normal, strength, slope):
    target = np.column_stack((-slope, np.ones(len(slope)), np.zeros(len(slope))))
    target /= np.linalg.norm(target, axis=1)[:, None]
    normal += (target-normal)*strength[:, None]
    normal /= np.linalg.norm(normal, axis=1)[:, None]


def reshape_inner(land, cuts):
    primitive, _ = channels(land)
    names = (*ATTRIBUTES, "TEXCOORD_0")
    rows = load_rows(land, primitive, names)
    faces = land.read(primitive["indices"]).reshape(-1, 3)
    x_edge, _ = edge_profile(rows[:, :3], rows[:, 3:6])
    tris = rows[faces][:, :, :3]
    x_grid = np.linspace(LEFT, RIGHT, 291)
    # The inner bound is the actual exploration cut, independent of the
    # render-mesh limits. Keep the reshaped ground behind that line.
    edge = np.vstack((cuts[0][2:][::-1], cuts[1][1:-1][::-1]))
    assert np.all(np.diff(edge[:,0]) > 0)

    def stop(x):
        return np.clip(np.interp(x, edge[:,0], edge[:,1])-.95, .1, RIDGE)
    ridge = np.array([height_at(tris, x, z) for x,z in zip(x_grid, stop(x_grid))])
    # A three-H average keeps the berm's broad contour and suppresses needle
    # peaks at the synthetic window boundary.
    ridge = np.convolve(np.pad(ridge, (3, 3), mode="edge"), np.array([1,2,3,4,3,2,1])/16, mode="valid")

    def extended(x):
        fade = smooth(LEFT, 8., x) * (1-smooth(141., RIGHT, x))
        return -.012 + .84*fade*np.maximum(0., np.interp(x, x_grid, ridge)+.012)

    def move(poly):
        x,y,z = poly[:, :3].T
        fade = smooth(LEFT, 5., x) * (1-smooth(145., RIGHT, x))
        weight = (1-smooth(np.zeros(len(z)), stop(x), z))*fade
        target = extended(x)
        y += weight*(target-y)
        slope = (extended(x+.02)-extended(x-.02))/.04
        normals(poly[:, 3:6], weight, slope)

    result, new_faces, joins, clipped, delta = rebuild(rows, faces, 0., RIDGE, 2.8, (.65, 1.35, 2.15, 2.8), move)
    # Remove the superseded vertical north skirt above the original lower
    # terrain cap. Its top was at the former seam and is now inside the berm.
    original = result[new_faces][:, :, :3]
    skirt = (np.abs(original[:, :, 2]).max(1) < EPS) & (original[:, :, 0].min(1) >= LEFT) & (original[:, :, 0].max(1) <= RIGHT)
    new_faces = new_faces[~skirt]
    save_rows(land, primitive, names, result, new_faces)
    compact(land)
    x, y = edge_profile(result[:, :3], result[:, 3:6])
    assert np.isin(x_edge, x).all()
    land.d["asset"].setdefault("extras", {})["ycNorthernTerrainJoin"] = [LEFT, RIGHT, RIDGE]
    return x, y, len(faces), len(new_faces), clipped, delta, int(skirt.sum())


def reshape_outer(landscape, x_edge, y_edge):
    horizon, fields = landscape.d["meshes"][0]["primitives"]
    assert set(horizon["attributes"]) == set(ATTRIBUTES)
    rows = load_rows(landscape, horizon, ATTRIBUTES)
    faces = landscape.read(horizon["indices"]).reshape(-1, 3)
    field_faces = landscape.read(fields["indices"]).reshape(-1)
    field_attrs = {key: landscape.read(index) for key, index in fields["attributes"].items()}

    def move(poly):
        x, y, z = poly[:, :3].T
        fade = smooth(LEFT, 1.5, x) * (1-smooth(RIGHT-1.5, RIGHT, x))
        weight = fade*(1-smooth(0., OUTSIDE, -z))*(1-smooth(0., INNER_OVERLAP, z))
        target = np.interp(x,x_edge,y_edge) - .10*smooth(0., .9, z)
        y += weight*(target-y)
        slope = (np.interp(x+.02,x_edge,y_edge)-np.interp(x-.02,x_edge,y_edge))/.04
        normals(poly[:, 3:6], weight, slope)

    result, new_faces, joins, clipped, delta = rebuild(rows, faces, -OUTSIDE, INNER_OVERLAP, .12,
                                                       (-4.5, -2.4, -1., 0., .6), move, x_edge)
    full = joins[(joins[:, 0] >= 1.5) & (joins[:, 0] <= RIGHT-1.5)]
    error = np.abs(full[:, 1]-np.interp(full[:, 0], x_edge, y_edge)).max()
    assert error < 1.e-6
    save_rows(landscape, horizon, ATTRIBUTES, result, new_faces)
    vertices, remapped = np.unique(field_faces, return_inverse=True)
    for key, values in field_attrs.items():
        fields["attributes"][key] = landscape.acc(values[vertices], f"VEC{values.shape[1]}")
    fields["indices"] = landscape.acc(remapped, "SCALAR", 5123)
    compact(landscape)
    field_output = landscape.read(fields["indices"]).reshape(-1)
    for key, values in field_attrs.items():
        np.testing.assert_array_equal(landscape.read(fields["attributes"][key])[field_output], values[field_faces])
    landscape.d["asset"].setdefault("extras",{})["ycNorthernTerrainJoin"] = [LEFT, RIGHT, -OUTSIDE, INNER_OVERLAP]
    return {
        "horizon_triangles": [len(faces), len(new_faces)],
        "field_triangles_unchanged": len(field_faces)//3,
        "horizon_collar_clipped_triangles": clipped,
        "horizon_collar_area_difference_H2": delta,
        "aligned_edge_samples": len(full),
        "max_join_error_H": float(error),
        "horizon_draw_primitives": 2,
    }


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--baseline", type=Path, required=True)
    cli.add_argument("--output", type=Path, required=True)
    args = cli.parse_args()
    assert args.baseline.resolve() != args.output.resolve()
    landscape = surface.GLB(args.baseline/OUTER)
    land = surface.GLB(args.baseline/INNER)
    for model in (landscape, land):
        assert "ycNorthernTerrainJoin" not in model.d["asset"].get("extras",{})
    layout = Path(__file__).resolve().parents[1]/"map-r02/layout-r01.json"
    cuts = [np.asarray(row["polygon"]) for row in json.loads(layout.read_bytes())["cuts"]]
    x,y,old,new,clipped,delta,skirt = reshape_inner(land, cuts)
    report = reshape_outer(landscape,x,y)
    report.update(playable_triangles=[old,new], playable_collar_clipped_triangles=clipped,
                  playable_collar_area_difference_H2=delta, old_north_skirt_triangles=skirt)
    for model, asset in ((land,INNER),(landscape,OUTER)):
        target = args.output/asset
        target.parent.mkdir(parents=True, exist_ok=True)
        model.save(target)
    (args.output.parent/"north-geometry.json").write_text(json.dumps(report, indent=2)+"\n", encoding="utf-8")
    print(report)


if __name__ == "__main__":
    main()
