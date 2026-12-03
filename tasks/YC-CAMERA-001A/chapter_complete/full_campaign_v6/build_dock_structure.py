"""Build the inner bend's opaque quay and timber supports under the existing deck."""

import argparse
from pathlib import Path
from random import Random
import sys

import numpy as np

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT.parents[2] / "YC-012A/tools"))
from glb import GLB


def read_positions(model):
    primitive, = model.d["meshes"][0]["primitives"]
    positions = model.read(primitive["attributes"]["POSITION"])
    if "indices" in primitive:
        positions = positions[model.read(primitive["indices"]).ravel()]
    return positions


def linear(color):
    color = np.clip(np.asarray(color) / 255, 0, 1)
    return np.where(color <= .04045, color / 12.92, ((color + .055) / 1.055) ** 2.4)


class Structure:
    def __init__(self):
        self.positions = []
        self.normals = []
        self.colors = []
        self.indices = []

    def face(self, points, interior, color, dark_base=0):
        points = np.asarray(points)
        normal = np.cross(points[1] - points[0], points[2] - points[0])
        if np.dot(normal, points.mean(axis=0) - interior) < 0:
            points = points[::-1]
            normal = -normal
        normal /= np.linalg.norm(normal)
        start = len(self.positions)
        self.positions.extend(points)
        self.normals.extend([normal] * len(points))
        tone = 1 + .075 * max(normal[1], 0) - .16 * max(-normal[1], 0)
        for point in points:
            # End grain and stone at the waterline are darker than the dry upper faces.
            wet = np.clip((-.034 - point[1]) / .085, 0, 1)
            self.colors.append(linear(np.asarray(color) * tone * (1 - dark_base * wet)))
        for i in range(1, len(points) - 1):
            self.indices.extend((start, start + i, start + i + 1))

    def timber(self, a, b, width, height, color):
        a, b = np.asarray(a), np.asarray(b)
        direction = (b - a) / np.linalg.norm(b - a)
        reference = [1, 0, 0] if abs(direction[1]) > .9 else [0, 1, 0]
        right = np.cross(direction, reference)
        right *= width / (2 * np.linalg.norm(right))
        up = np.cross(right, direction) * height / (2 * np.linalg.norm(right))
        offsets = [right + up, -right + up, -right - up, right - up]
        self.prism(a + offsets, b + offsets, color, .23)

    def prism(self, lower, upper, color, wet):
        lower, upper = np.asarray(lower), np.asarray(upper)
        middle = (lower.mean(axis=0) + upper.mean(axis=0)) * .5
        self.face(lower, middle, color, wet)
        self.face(upper, middle, color, wet)
        for i in range(len(lower)):
            j = (i + 1) % len(lower)
            self.face([lower[i], lower[j], upper[j], upper[i]], middle, color, wet)

    def save(self, target):
        model = GLB()
        model.d["asset"]["generator"] = "YongChang V6 inner-bend quay"
        model.d["materials"] = [{"pbrMetallicRoughness": {"roughnessFactor": .92, "metallicFactor": 0}}]
        model.d["meshes"] = [{"primitives": [{"attributes": {
            "POSITION": model.acc(self.positions, "VEC3"),
            "NORMAL": model.acc(self.normals, "VEC3"),
            "COLOR_0": model.acc(self.colors, "VEC3"),
        }, "indices": model.acc(self.indices, "SCALAR", 5123), "material": 0}]}]
        model.d["nodes"] = [{"mesh": 0}]
        target.parent.mkdir(parents=True, exist_ok=True)
        model.save(target)


def dock_supports(mesh, deck):
    corners = np.unique(deck, axis=0)
    assert len(corners) == 4 and np.ptp(corners[:, 1]) < .0001
    water_edge = corners[np.argsort(corners[:, 2])[:2]]
    left, right = water_edge[np.argsort(water_edge[:, 0])]
    sideways = right - left
    toward_land = np.array([-sideways[2], 0, sideways[0]]) / np.linalg.norm(sideways)
    surface = float(left[1])
    left, right = (point + .057 * toward_land for point in (left, right))
    left[1] = right[1] = surface - .027
    mesh.timber(left, right, .116, .051, (109, 81, 58))

    for index, at in enumerate((.095, .34, .61, .865)):
        crossbeam = left + (right - left) * at
        crossbeam[1] = surface - .034
        mesh.timber(crossbeam + .033 * toward_land, crossbeam + 1.8 * toward_land,
                    .143, .062, (108, 80, 57))
        for offset in (.125, 1.29):
            top = crossbeam + offset * toward_land
            foot = top.copy()
            foot[1] = -.205
            mesh.timber(foot, top, .154, .136, (129 + index * 2, 103 + index * 2, 74))
    return surface


def river_edge(river):
    edges = river.reshape(-1, 3, 3)
    a = edges.reshape(-1, 3)
    b = np.roll(edges, -1, axis=1).reshape(-1, 3)

    def shore_at(x):
        crosses = (np.minimum(a[:, 0], b[:, 0]) <= x) & (x < np.maximum(a[:, 0], b[:, 0]))
        start, stop = a[crosses], b[crosses]
        t = (x - start[:, 0]) / (stop[:, 0] - start[:, 0])
        assert len(t), x
        return float(np.max(start[:, 2] + t * (stop[:, 2] - start[:, 2])))

    return shore_at


def quay(mesh, river):
    edge = river_edge(river)
    level = float(np.median(river[:, 1]))
    rng = Random(1556)
    for start, stop in ((44.7, 47.15), (54.35, 59.05)):
        for course in range(2):
            x = start + .21 * course
            while x < stop - .16:
                end = min(stop, x + rng.uniform(.39, .68))
                taper = min(1, (x + .25 - start) / .68, (stop + .11 - x) / .70)
                x0, x1 = x + .012, end - .016
                width = (.22 if course == 0 else .16) * taper
                front = taper * (-.141 + rng.uniform(-.022, .018) - (.034 if course == 0 else 0))
                z0, z1 = edge(x0) + front, edge(x1) + front
                bottom = level + (-.08 if course == 0 else .004)
                top = bottom + (.085 if course == 0 else .098 + rng.uniform(-.009, .007))
                corners = [(x0, z0), (x1, z1), (x1, z1 + width), (x0, z0 + width)]
                lower = [[u, bottom, v] for u, v in corners]
                upper = [[u, top, v + .012] for u, v in corners]
                variation = rng.randint(-9, 9)
                stone = (127 + variation, 123 + variation, 105 + variation)
                mesh.prism(lower, upper, stone, .22)
                x = end
    return level


def bake(target):
    mesh = Structure()
    deck_y = dock_supports(mesh, read_positions(GLB(ROOT / "quality_models/berth.glb")))
    water_y = quay(mesh, read_positions(GLB(ROOT.parent / "quality_models/river.glb")))
    points = np.asarray(mesh.positions)
    assert np.isfinite(points).all() and points[:, 1].max() < deck_y
    mesh.save(target)
    print(f"{len(mesh.indices) // 3} triangles; deck {deck_y:.3f} H, water {water_y:.3f} H")
    print("bounds", points.min(axis=0), points.max(axis=0))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, required=True)
    bake(parser.parse_args().output)
