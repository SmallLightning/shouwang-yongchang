import json
from pathlib import Path
import runpy
import sys

import numpy as np
from PIL import Image


def polygon(points):
    """Convex hull of a cuboid's side projection in (forward depth, height)."""
    points = sorted(set((float(x), float(y)) for x, y in points))
    def half(items):
        hull = []
        for point in items:
            while len(hull) >= 2:
                ax, ay = hull[-2]
                bx, by = hull[-1]
                cx, cy = point
                if (bx-ax)*(cy-ay) - (by-ay)*(cx-ax) > 0:
                    break
                hull.pop()
            hull.append(point)
        return hull[:-1]
    return half(points) + half(reversed(points))


def section(verify, doc, blob):
    accessor = verify["accessor"]
    mesh, = doc["meshes"]
    primitive, = mesh["primitives"]
    skin, = doc["skins"]
    ids = [doc["nodes"][i]["name"] for i in skin["joints"]]
    attrs = primitive["attributes"]
    points = accessor(doc, blob, attrs["POSITION"])
    joint = accessor(doc, blob, attrs["JOINTS_0"])[:,0]
    selected = points[joint == ids.index("FootR")] * 16
    return [
        polygon(piece[:, (2,1)])
        for piece in selected.reshape(-1,24,3)
    ]


def top_at(cube_projections, z):
    heights = []
    for poly in cube_projections:
        for (za, ya),(zb, yb) in zip(poly, poly[1:]+poly[:1]):
            if min(za,zb) <= z <= max(za,zb):
                if abs(za-zb) < 1e-9:
                    heights.append(max(ya,yb))
                else:
                    heights.append(ya+(z-za)/(zb-za)*(yb-ya))
    return max(heights)


def profile(reference, baseline, candidate):
    pixels = np.asarray(Image.open(reference).convert("RGB"), dtype=float).mean(axis=2)
    source_columns = [382,386,390,394,398,402,406,412,415]
    scale = (1.479 + 2.971)/(488-375)
    old_errors, new_errors, rows = [], [], []
    for x in source_columns:
        mask = np.flatnonzero(pixels[770:825,x] < 98)
        assert len(mask), x
        art_row = int(mask[0]+770)
        z = -2.971+(x-375)*scale
        desired = (825-art_row)*scale
        a, b = top_at(baseline,z), top_at(candidate,z)
        old_errors.append(abs(a-desired))
        new_errors.append(abs(b-desired))
        rows.append({"source_x":x, "source_y":art_row, "z":z, "art_y":desired, "v16_y":a, "v17_y":b})
    return {
        "reference_roi_rows": [770,824],
        "dark_pixel_threshold_gray_average": 98,
        "outsole_pixel_anchors": [[375,825],[488,825]],
        "outsole_model_z": [-2.971,1.479],
        "units": "Blockbench",
        "mean_absolute_height_deviation": {
            "v16": sum(old_errors)/len(rows),
            "v17": sum(new_errors)/len(rows),
        },
        "samples": rows,
    }


def main():
    old, helpers, candidate, reference = map(Path, sys.argv[1:])
    n = runpy.run_path(str(helpers / "ground-walk.py"))
    parse, curves, samples = n["glb"], n["exported_curves"], n["sample"]
    allow = old / "character.glb"
    adoc, adata = parse(allow)
    bdoc, bdata = parse(candidate)
    a, b = curves(adoc,adata), curves(bdoc,bdata)
    assert a.keys() == b.keys()
    for key,(mode,time,path) in a.items():
        other = b[key]
        assert other[0] == mode and np.array_equal(other[1],time) and np.array_equal(other[2],path), key
    foot_a, foot_b = (samples(path,479,16/34.65) for path in (allow,candidate))
    assert foot_a["samples"] == foot_b["samples"]
    technical = runpy.run_path(str(helpers / "fit-coat-motion.py"))
    model = technical["Model"](candidate)
    clearance = {}
    for clip in ("Walk","DeepBend","BendKnee"):
        track = model.curves(clip)
        checks = [
            [time, *(int(np.count_nonzero(technical["score"](model,track,bone,time))) for bone in technical["SKIRTS"])]
            for time in np.linspace(0,1,480).tolist()
        ]
        assert all(row[1:] == [0,0] for row in checks), clip
        clearance[clip] = checks
    print(json.dumps({
        "source_sha256": foot_b["input_sha256"],
        "identical_animated_channels": len(a),
        "identical_sole_frames": len(foot_b["samples"]),
        "side_profile": profile(reference,section(n,adoc,adata),section(n,bdoc,bdata)),
        "coat_clearance_points": clearance,
    }, indent=2))


if __name__ == "__main__":
    main()
