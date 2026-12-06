"""Remove legacy edge pieces and grass embedded in confirmed stone pads."""

import argparse
from collections import Counter
import json
from pathlib import Path
import sys

import numpy as np


MAP_WORK = Path(__file__).resolve().parent.parent / "map-r02"
sys.path.insert(0, str(MAP_WORK))
from close_entrance_paving import GLB, components, shorten_indices


VERGES = Path("quality_models/road-verges.glb")
GRASS = Path("quality_models/village-grasses.glb")
BATCHES = (Path("scene_new/static-decor.glb"), Path("scene_new/overview-static-decor.glb"))
PAVING = Path("scene_new/layout_r02/map-batch.glb")


def group_triangles(model):
    for mesh in model.d["meshes"]:
        for part in mesh["primitives"]:
            pos = model.read(part["attributes"]["POSITION"])
            index = part.get("indices")
            vertex_ids = model.read(index) if index is not None else np.arange(len(pos))
            yield part, pos, vertex_ids.reshape(-1, 3)


def distance_inside(points, polygon):
    """Positive nearest-edge distance for points inside a possibly concave ring."""
    a = polygon
    b = np.roll(a, -1, axis=0)
    edge = b-a
    rel = points[:, None]-a
    fraction = np.clip(np.sum(rel*edge, axis=2)/np.sum(edge**2, axis=1), 0, 1)
    distance = np.linalg.norm(rel-fraction[:, :, None]*edge, axis=2).min(axis=1)
    dz = np.where(edge[:, 1] == 0, 1, edge[:, 1])
    crosses = ((rel[:, :, 1] >= 0) != ((points[:, None, 1]-b[:, 1]) >= 0))
    crosses &= rel[:, :, 0] < edge[:, 0]*rel[:, :, 1]/dz
    return np.where(crosses.sum(axis=1)%2, distance, -distance)


def in_surface(points, triangles):
    a = triangles[:, 0]
    ab = triangles[:, 1]-a
    ac = triangles[:, 2]-a
    rel = points[:, None]-a
    det = ab[:, 0]*ac[:, 1]-ab[:, 1]*ac[:, 0]
    with np.errstate(divide="ignore", invalid="ignore"):
        u = (rel[:, :, 0]*ac[:, 1]-rel[:, :, 1]*ac[:, 0])/det
        v = (ab[:, 0]*rel[:, :, 1]-ab[:, 1]*rel[:, :, 0])/det
        return ((abs(det)>1e-8)&(u>=-1e-6)&(v>=-1e-6)&(u+v<=1+1e-6)).any(axis=1)


def paved_plots(baseline):
    model = GLB(baseline/PAVING)
    _, pos, faces = next(group_triangles(model))
    triangles = pos[faces]
    definitions = (
        ("layout-r01.json", "plots", "paving", .018),
        ("layout-r02-additions.json", "surfaces", "stone", .034),
    )
    for file, group, kind, height in definitions:
        rows = json.loads((MAP_WORK/file).read_text(encoding="utf-8"))[group]
        surface = triangles[np.isclose(triangles[:, :, 1], height, atol=.00001).all(axis=1)][:, :, [0, 2]]
        for row in rows:
            if row["kind"] != kind:
                continue
            polygon = np.array(row["polygon"])
            first, last = polygon.min(0)-.25, polygon.max(0)+.25
            region = surface[((surface.max(axis=1)>first)&(surface.min(axis=1)<last)).all(axis=1)]
            assert len(region)>0, row["id"]
            yield row["id"], height, polygon, region


def geometry_keys(triangles):
    """Match a face independently of its index base or vertex ordering."""
    xyz = np.ascontiguousarray(triangles, dtype="<f4")
    order = np.lexsort((xyz[:, :, 2], xyz[:, :, 1], xyz[:, :, 0]), axis=1)
    sorted_vertices = np.take_along_axis(xyz, order[:, :, None], axis=1)
    return np.ascontiguousarray(sorted_vertices.reshape(-1,9)).view("V36").ravel()


def select_mesh(path, plots):
    model = GLB(path)
    (_, xyz, face_ids), = group_triangles(model)
    triangles = xyz[face_ids]
    groups = components(xyz, face_ids)
    selected = np.zeros(len(face_ids), dtype=bool)
    notes = []
    for group_id in np.unique(groups):
        indices = np.flatnonzero(groups==group_id)
        vertices = np.unique(triangles[indices].reshape(-1, 3), axis=0)
        points = vertices[:, [0, 2]]
        center = (points.min(0)+points.max(0))*.5
        outline = triangles[indices][:, :, [0, 2]]
        midpoints = (outline+np.roll(outline,-1,axis=1))*.5
        samples = np.concatenate((points,midpoints.reshape(-1,2),outline.mean(axis=1)))
        for key, height, polygon, surface in plots:
            if vertices[:, 1].max()<=height+.005:
                continue
            first, last = polygon.min(0)+.025, polygon.max(0)-.025
            if not (np.all(center>first) and np.all(center<last)):
                continue
            if distance_inside(center[None], polygon)[0]<.075:
                continue
            if not ((distance_inside(samples, polygon)>.020).all() and in_surface(samples,surface).all()):
                continue
            selected[indices] = True
            notes.append((key, len(indices), float(center[0]), float(center[1])))
            break
    return geometry_keys(triangles[selected]), notes


def update(baseline, output):
    plots = tuple(paved_plots(baseline))
    data = {relative: select_mesh(baseline/relative, plots) for relative in (VERGES, GRASS)}
    all_keys = np.concatenate(tuple(keys for keys, _ in data.values()))
    assert len(all_keys)==len(np.unique(all_keys)), "Ambiguous removed triangle geometry"
    selected = {p.as_posix(): {"components": len(notes), "triangles": len(keys),
                         "by_plot": Counter(n[0] for n in notes), "centres": notes}
                for p, (keys, notes) in data.items()}
    counts = {}
    for relative in (VERGES, GRASS, *BATCHES):
        model = GLB(baseline/relative)
        known = data[relative][0] if relative in data else all_keys
        found = []
        for part,pos,ids in group_triangles(model):
            tri_keys = geometry_keys(pos[ids])
            drop = np.isin(tri_keys, known)
            if not drop.any():
                continue
            found.extend(tri_keys[drop])
            shorten_indices(model,part["indices"],ids[~drop])
        assert np.array_equal(np.sort(np.asarray(found,dtype="V36")),np.sort(known)), (
            str(relative),len(known),len(found))
        dest = output/relative
        dest.parent.mkdir(parents=True, exist_ok=True)
        model.save(dest)
        counts[relative.as_posix()] = len(found)
    return {"confirmed_paving_plots":[key for key,*_ in plots],
            "selected":selected,"removed_per_render_variant":counts}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--baseline", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    cli = parser.parse_args()
    report = update(cli.baseline, cli.output)
    (cli.output.parent/"geometry.json").write_text(json.dumps(report,indent=2)+"\n",encoding="utf8")
    print(report["removed_per_render_variant"])
