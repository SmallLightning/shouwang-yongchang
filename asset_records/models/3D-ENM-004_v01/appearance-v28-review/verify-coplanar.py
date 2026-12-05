"""Detect same-facing coincident rest surfaces in the actual exported cubes."""

import argparse
from hashlib import sha256
import json
from pathlib import Path
import runpy

import numpy as np

NORMAL_EPSILON = 3e-6
PLANE_EPSILON = 2e-7
OVERLAP_EPSILON = 3e-6


def has_area_overlap(one, two):
    for vertices in (one, two):
        for i in (1, 2):
            edge = vertices[i] - vertices[0]
            direction = np.asarray([-edge[1], edge[0]])
            direction /= np.linalg.norm(direction)
            a, b = one @ direction, two @ direction
            if min(a.max(), b.max()) - max(a.min(), b.min()) <= OVERLAP_EPSILON:
                return False
    return True


def inspect(helper, path):
    lib = runpy.run_path(str(helper))
    doc, blob = lib["glb"](path)
    attrs = doc["meshes"][0]["primitives"][0]["attributes"]
    vertices, normals = (
        lib["accessor"](doc, blob, attrs[field]).reshape(-1, 4, 3)
        for field in ("POSITION", "NORMAL")
    )
    axes = normals.mean(axis=1)
    axes /= np.linalg.norm(axes, axis=1, keepdims=True)
    assert np.max(abs(normals - axes[:, None, :])) < NORMAL_EPSILON
    origin = vertices.mean(axis=1)
    assert np.max(abs(np.einsum("mij,mj->mi", vertices-origin[:,None,:], axes))) < PLANE_EPSILON*2
    hits = []
    for first in range(len(vertices)):
        # Only planes with equal outward direction and elevation can overlap visibly.
        normal = axes[first]
        close_planes = abs((origin[first + 1:] - origin[first]) @ normal) < PLANE_EPSILON
        close_normals = np.linalg.norm(axes[first + 1:] - normal, axis=1) <= NORMAL_EPSILON
        index = np.flatnonzero(close_planes & close_normals) + first + 1
        projection = np.delete(np.eye(3), abs(normal).argmax(), axis=1)
        a = vertices[first] @ projection
        for second in index:
            b = vertices[second] @ projection
            if has_area_overlap(a,b):
                hits.append([int(first // 6), int(first % 6), int(second // 6), int(second % 6)])
    return {"sha256":sha256(path.read_bytes()).hexdigest(),"face_count":len(vertices),
            "coplanar_exposed_face_pairs":hits}


def main():
    parser = argparse.ArgumentParser()
    for arg in ("helper","baseline","final","output"):
        parser.add_argument(arg,type=Path)
    args = parser.parse_args()
    report = {k:inspect(args.helper,path) for k,path in (("baseline_v27",args.baseline),("candidate_v28",args.final))}
    args.output.write_text(json.dumps(report,indent=2)+"\n",encoding="utf-8")
    print(report)


if __name__ == "__main__":
    main()
