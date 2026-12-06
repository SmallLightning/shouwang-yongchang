"""Open the paved stair approach's camera corridor by moving its eastern tree."""
import argparse
import json
from pathlib import Path

import numpy as np

import bake_canopy_camera as canopy
from bake_tree_collision import GAME, bounds, build, vertices
from clear_courtyard_tree import Glb, keys, positions


SOURCE = Path("quality_models/trees-yard.glb")
BATCH = Path("scene_new/static-decor.glb")
OLD_ROOT = np.array((146.51349, 34.56392))
SHIFT = np.array((1.50, 0, .95))
DRILL_SQUARE = GAME / "quality_models/yard-drill-square.glb"


def move_tree(relative, known, baseline, output):
    glb = Glb(baseline / relative)
    selected = []
    for accessor, array in positions(glb):
        mask = np.isin(keys(np.round(array, 5)), known)
        selected.append(array[mask].copy())
        if mask.any():
            array[mask] += SHIFT
            accessor["min"] = array.min(axis=0).tolist()
            accessor["max"] = array.max(axis=0).tolist()
    target = output / relative
    target.parent.mkdir(parents=True, exist_ok=True)
    glb.save(target)
    return np.concatenate(selected)


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--output", type=Path, required=True)
    cli.add_argument("--baseline", type=Path, default=GAME)
    args = cli.parse_args()
    output, baseline = args.output.resolve(), args.baseline.resolve()
    assert output not in (GAME, baseline)
    trunks = list(bounds(baseline / SOURCE))
    roots = np.array([(x, z) for x, z, *_ in trunks])
    index = int(np.argmin(np.linalg.norm(roots - OLD_ROOT, axis=1)))
    assert np.linalg.norm(roots[index] - OLD_ROOT) < .001, roots
    square_edge = min(points[:, 2].min() for points in vertices(DRILL_SQUARE))
    # The fitted trunk box is inset to 93% of the authored seven-sided base.
    expected_root = roots[index] + SHIFT[[0, 2]]
    paving_gap = float(square_edge - expected_root[1] - trunks[index][3] / (2 * .93))
    assert paving_gap > .20, paving_gap
    batch = list(canopy.batched([baseline / SOURCE]))
    source_vertices = np.concatenate(batch[index][1])
    known = keys(source_vertices.astype(np.float32))
    standalone = move_tree(SOURCE, known, baseline, output)
    combined = move_tree(BATCH, known, baseline, output)
    assert len(standalone) == len(combined) > 0
    assert np.array_equal(np.sort(keys(standalone)), np.sort(keys(combined)))

    paths = sorted((GAME / "quality_models").glob("trees-*.glb"))
    paths = [output / SOURCE if path.name == SOURCE.name else path for path in paths]
    build(paths=paths, output=output)
    relocated = list(canopy.batched(paths))
    canopy.write(output, relocated, list(canopy.extras()))
    new_root = np.array(list(bounds(output / SOURCE))[index][:2])
    assert np.allclose(new_root, expected_root, atol=1e-5)
    old_min, old_max = source_vertices.min(0), source_vertices.max(0)
    (output.parent / "placement.json").write_text(json.dumps({
        "source": str(SOURCE),
        "visual_vertices_moved_per_variant": len(standalone),
        "components_moved": len(batch[index][1]),
        "before_root_xz": roots[index].tolist(),
        "after_root_xz": new_root.tolist(),
        "shift_xyz": SHIFT.tolist(),
        "trunk_to_drill_paving_H": paving_gap,
        "before_bounds": [old_min.tolist(), old_max.tolist()],
        "after_bounds": [(old_min + SHIFT).tolist(), (old_max + SHIFT).tolist()],
    }, indent=2) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
