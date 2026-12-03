"""Bake the original sky and horizon meshes for V6's weather renderer."""
from math import cos, pi, radians, sin, tau
from pathlib import Path
from random import Random
import sys

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT.parents[2] / "YC-012A/tools"))
from glb import GLB


class Mesh:
    def __init__(self):
        self.positions = []
        self.colors = []
        self.indices = []

    def face(self, points, colors):
        start = len(self.positions)
        self.positions.extend(points)
        self.colors.extend(colors)
        for index in range(1, len(points) - 1):
            self.indices.extend((start, start + index, start + index + 1))

    def save(self, path):
        glb = GLB()
        glb.d["extensionsUsed"] = ["KHR_materials_unlit"]
        glb.d["materials"] = [{
            "alphaMode": "BLEND",
            "doubleSided": True,
            "extensions": {"KHR_materials_unlit": {}},
        }]
        glb.d["meshes"] = [{"primitives": [{
            "attributes": {
                "POSITION": glb.acc(self.positions, "VEC3"),
                "COLOR_0": glb.acc(self.colors, "VEC4"),
            },
            "indices": glb.acc(self.indices, "SCALAR", 5125),
            "material": 0,
        }]}]
        glb.d["nodes"] = [{"mesh": 0}]
        glb.save(path)


def bands(profile, sectors=48):
    mesh = Mesh()
    for (radius, height, alpha), (upper, top, fade) in zip(profile, profile[1:]):
        colors = [(1, 1, 1, alpha)] * 2 + [(1, 1, 1, fade)] * 2
        for index in range(sectors):
            a = tau * index / sectors
            b = tau * (index + 1) / sectors
            mesh.face([
                (radius * sin(a), height, radius * cos(a)),
                (radius * sin(b), height, radius * cos(b)),
                (upper * sin(b), top, upper * cos(b)),
                (upper * sin(a), top, upper * cos(a)),
            ], colors)
    return mesh


def clouds(specs, distance, seed):
    mesh = Mesh()
    rng = Random(seed)
    lobes = ((-.61, .78, .08), (-.25, 1.05, .25),
             (.14, 1.27, .45), (.49, .96, .20), (.72, .61, -.02))
    for azimuth, height, width, thickness in specs:
        angle = radians(azimuth)
        sx, sz = cos(angle), -sin(angle)
        fx, fz = sin(angle), cos(angle)
        for offset, scale, lift in lobes:
            span = (.21 + rng.random() * .07) * width * scale
            depth = span * (.55 + rng.random() * .3)
            radial = distance + rng.uniform(-.021, .021)
            x, z = fx * radial + sx * offset * width, fz * radial + sz * offset * width
            y = height + lift * thickness
            outline = [rng.uniform(.83, 1.14) for _ in range(9)]
            levels = ((.56, -.43), (1, -.19), (.78, .29), (.29, .58))
            rings = []
            for radius, level in levels:
                ring = []
                for j, jitter in enumerate(outline):
                    turn = tau * j / len(outline) + pi / 12
                    side = cos(turn) * span * radius * jitter
                    front = sin(turn) * depth * radius * jitter
                    ring.append((x + sx * side + fx * front, y + level * thickness * scale,
                                 z + sz * side + fz * front))
                rings.append(ring)
            mesh.face(rings[0][::-1], [(.81, .84, .87, 1)] * len(outline))
            mesh.face(rings[-1], [(1, 1, 1, 1)] * len(outline))
            for level, (lower, upper) in enumerate(zip(rings, rings[1:])):
                for j in range(len(outline)):
                    k = (j + 1) % len(outline)
                    shade = (.86, .93, .98)[level] + rng.uniform(-.018, .018)
                    color = (shade, min(1, shade + .012), min(1, shade + .025), 1)
                    mesh.face([lower[j], lower[k], upper[k], upper[j]], [color] * 4)
    return mesh


def bake(output):
    # Preserve the old haze ring's world-space footprint and fade out its top.
    bands([(255, 0, 1), (256, 7, .82), (257, 13, .53), (265, 29, .16),
           (275, 70, 0)], 36).save(output / "haze.glb")
    profile = [(-78, 1), (-20, 1), (-5, 1), (0, .98), (5, .86), (11, .64),
               (19, .36), (28, .16), (42, .04), (60, 0)]
    bands([(cos(radians(e)), sin(radians(e)), alpha) for e, alpha in profile]).save(
        output / "sky-horizon.glb")

    low = [(4, .109, .132, .021), (44, .135, .170, .026), (92, .098, .142, .015),
           (131, .142, .177, .024), (176, .112, .151, .020), (220, .137, .179, .027),
           (261, .102, .146, .016), (300, .148, .196, .028), (337, .104, .131, .016)]
    high = [(15, .302, .195, .039), (71, .277, .176, .029), (122, .328, .202, .036),
            (180, .285, .179, .037), (234, .337, .210, .046), (286, .276, .181, .030),
            (331, .332, .159, .031)]
    clouds(low, .78, 1556).save(output / "sky-cloud-low.glb")
    clouds(high, .84, 1557).save(output / "sky-cloud-high.glb")


if __name__ == "__main__":
    bake(ROOT / "v6models")
