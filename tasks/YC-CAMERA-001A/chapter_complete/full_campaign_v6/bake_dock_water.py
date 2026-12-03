"""Bake the weak reflection and highlight bands clipped to the actual dock water."""
from pathlib import Path
from random import Random
import numpy as np

from bake_weather_sky import GLB, Mesh

HERE = Path(__file__).resolve().parent
SOURCE = HERE.parent / "quality_models/river.glb"


def river_mask():
    river = GLB(SOURCE)
    prim = river.d["meshes"][0]["primitives"][0]
    points = river.read(prim["attributes"]["POSITION"])[:, [0, 2]]
    if "indices" in prim:
        points = points[river.read(prim["indices"]).ravel()]
    triangles = points.reshape(-1, 3, 2)
    lo, hi = triangles.min(axis=1), triangles.max(axis=1)
    edge, offset = triangles[:, 1] - triangles[:, 0], triangles[:, 2] - triangles[:, 0]
    area = edge[:, 0] * offset[:, 1] - edge[:, 1] * offset[:, 0]
    triangles = triangles[(hi[:, 0] > 36) & (lo[:, 0] < 67) & (np.abs(area) > 1e-7)]
    a, b, c = np.moveaxis(triangles, 1, 0)

    def side(start, end, p):
        edge, offset = end - start, p - start
        return edge[:, 0] * offset[:, 1] - edge[:, 1] * offset[:, 0]

    def wet(x, z):
        signs = np.stack((side(a, b, [x, z]), side(b, c, [x, z]), side(c, a, [x, z])))
        return ((signs >= 0).all(axis=0) | (signs <= 0).all(axis=0)).any()

    return wet


def ribbon(mesh, wet, x, z, length, width, skew, rgb, opacity, height, drift=0):
    outline = [(x-length, height, z-skew), (x-length*.59, height, z-width),
               (x+length*.47, height, z-width*.82), (x+length, height, z+skew),
               (x+length*.63, height, z+width), (x-length*.58, height, z+width*.76)]
    if not all(wet(u+dx, w+dz) for u, _, w in outline
               for dx, dz in ((0, 0), (-drift, -drift), (-drift, drift),
                              (drift, -drift), (drift, drift))):
        return False
    for i, point in enumerate(outline):
        mesh.face([(x, height, z), point, outline[(i+1) % len(outline)]],
                  [(*rgb, opacity), (*rgb, 0), (*rgb, 0)])
    return True


def bake(output):
    wet = river_mask()
    rng = Random(1661)
    glints, reflections = Mesh(), Mesh()
    count = 0
    for _ in range(512):
        if count == 58:
            break
        count += ribbon(glints, wet, rng.uniform(39, 64), rng.uniform(46.9, 52.2),
                        rng.uniform(.22, .98), rng.uniform(.025, .10), rng.uniform(-.06, .06),
                        (.69, .90, .88), rng.uniform(.13, .29), -.088, .058)
    assert count == 58, "The dock water no longer covers the highlight region."
    for i in range(17):
        z = 50.15 + .088*i
        x = 49.8 + .14*np.sin(1.3*i)
        ribbon(reflections, wet, x, z, 1.42-.036*i, .081, .033,
               (.12, .20, .21), .26 - .006*i, -.092)
    glints.save(output / "dock-water-glints.glb")
    reflections.save(output / "dock-water-reflections.glb")


if __name__ == "__main__":
    bake(HERE / "v6models")
