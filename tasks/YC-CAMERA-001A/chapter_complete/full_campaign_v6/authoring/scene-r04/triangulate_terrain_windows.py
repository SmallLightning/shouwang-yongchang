"""Run inside Blender to triangulate a set of surveyed terrain windows."""
import json
from pathlib import Path
import sys

from mathutils import Vector
from mathutils.geometry import delaunay_2d_cdt


def triangulate(spec):
    vertices, _, faces, _, _, _ = delaunay_2d_cdt(
        [Vector(p) for p in spec["points"]], spec["edges"], [], 0, 1.e-5, False,
    )
    assert all(len(face)==3 for face in faces)
    return {"points":[list(p) for p in vertices],"faces":faces}


if __name__=="__main__":
    source, target = map(Path,sys.argv[sys.argv.index("--")+1:])
    windows = json.loads(source.read_bytes())
    target.write_text(json.dumps([triangulate(spec) for spec in windows]),encoding="utf-8")
