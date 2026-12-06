"""Move the blades that intersect the gate apron to its grass verge."""
import argparse
import json
from pathlib import Path

import numpy as np

from build_access_joints import GAME, gate_walk, surface
from clear_courtyard_tree import Glb, positions


SOURCE = Path("quality_models/village-grasses.glb")
BATCH = Path("scene_new/static-decor.glb")


def move_blades(baseline, output):
    asset = gate_walk()
    bed, = [part for part in asset.parts if part["name"] == "Yard crossing subbase"]
    vertices = np.asarray(bed["vertices"]) + (146, 0, 28)
    cx = (vertices[:, 0].min() + vertices[:, 0].max()) / 2
    near, far = vertices[:, 2].min(), vertices[:, 2].max()
    zw = np.array([max(abs(vertices[vertices[:, 2] == z, 0] - cx)) for z in (near, far)])

    original = surface.GLB(baseline / SOURCE)
    primitive, = original.d["meshes"][0]["primitives"]
    xyz = np.array(original.read(primitive["attributes"]["POSITION"]), dtype=np.float32)
    face_indices = np.array(original.read(primitive["indices"]), dtype=int).reshape(-1, 3)
    blades = xyz[face_indices]
    lo, hi = blades.min(axis=1), blades.max(axis=1)
    widths = np.interp(hi[:, 2], [near, far], zw)
    affected = (lo[:, 0] <= cx + widths + .01) & (hi[:, 0] >= cx - widths - .01)
    affected &= (lo[:, 2] < far) & (hi[:, 2] > near)

    adjusted = xyz.copy()
    changed = set()
    for ids, left, right, width in zip(face_indices[affected], lo[affected], hi[affected], widths[affected]):
        assert not changed.intersection(ids), ids
        assert len(np.unique(ids)) == 3
        clearance = .07
        shift = cx - width - right[0] - clearance if (left[0] + right[0]) / 2 < cx else (
            cx + width - left[0] + clearance)
        adjusted[ids, 0] += shift
        changed.update(ids)
    assert len(changed) == 3 * affected.sum() and len(changed) > 0

    for relative in (SOURCE, BATCH):
        glb = Glb(baseline / relative)
        hits = 0
        for accessor, data in positions(glb):
            if data.shape == xyz.shape and np.array_equal(data, xyz):
                data[:] = adjusted
                accessor["min"] = data.min(axis=0).tolist()
                accessor["max"] = data.max(axis=0).tolist()
                hits += 1
        assert hits == 1, relative
        destination = output / relative
        destination.parent.mkdir(parents=True, exist_ok=True)
        glb.save(destination)

    moves = np.linalg.norm(adjusted - xyz, axis=1)
    return {"shifted_blades": int(affected.sum()), "shifted_vertices_per_render_path": len(changed),
            "maximum_shift_H": float(moves.max()), "unchanged_vertex_count": int((moves == 0).sum())}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--baseline", type=Path, default=GAME)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    report = move_blades(args.baseline, args.output)
    (args.output.parent / "verge.json").write_text(json.dumps(report, indent=2), encoding="utf-8")
    print(report)
