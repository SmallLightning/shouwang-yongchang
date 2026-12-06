"""Continue the visible river through the two water gates into the distant terrain."""
from collections import Counter
from math import atan2, pi, sin

import numpy as np

from build_river_finish import banks
from build_surface_details import GLB


class RiverMouths:
    def __init__(self, source):
        self.model = GLB(source)
        assert not self.model.d.get("extras", {}).get("riverMouths"), "Use the original river mesh"
        self.mesh = self.model.d["meshes"][0]["primitives"][0]
        self.attributes = self.mesh["attributes"]
        self.positions = self.model.read(self.attributes["POSITION"])
        self.indices = self.model.read(self.mesh["indices"]).ravel()
        self.floor = float(self.positions[0, 1])

        # Each mouth joins exactly to the terminal edge of the existing water mesh.
        edge_count = Counter()
        index_for_point = {}
        for triangle in self.indices.reshape(-1, 3):
            points = tuple(tuple(self.positions[index]) for index in triangle)
            index_for_point.update(zip(points, triangle))
            edge_count.update(tuple(sorted((a, b))) for a, b in zip(points, points[1:] + points[:1]))
        terminal = [edge for edge, count in edge_count.items()
                    if count == 1 and abs(edge[0][2] - edge[1][2]) > 11]
        assert len(terminal) == 2, "Expected two full-width river ends"
        self.edges = [np.array([index_for_point[p] for p in edge])
                      for edge in sorted(terminal)]

        self.x = np.linspace(.13, 170., 1501)
        self.lower, self.upper = banks(self.positions, self.indices, self.x)

    def section(self, index, distance):
        p = self.positions[self.edges[index]].copy()
        side = -1 if index == 0 else 1
        p[:, 0] += side * distance
        center = p[:, 2].mean()
        # Near the joins the stream is almost straight. Both ends curve into the hills.
        bend = (12 if index == 0 else -14) * sin(distance / 44 * pi / 2) ** 2
        p[:, 2] = center + bend + (p[:, 2] - center) * (1 - .23 * distance / 44)
        return p

    def bank_height(self, x, y, z):
        if 20 < x < 148 or x < -48 or x > 219:
            return y, 0
        if self.x[0] <= x <= self.x[-1]:
            low = np.interp(x, self.x, self.lower)
            high = np.interp(x, self.x, self.upper)
        else:
            side = int(x > self.x[-1])
            edge_x = self.positions[self.edges[side], 0].mean()
            section = self.section(side, min(44, abs(x - edge_x)))
            low, high = sorted(section[:, 2])
        # Sink the landscape behind the rendered banks. The playable ground is a separate mesh.
        edge = max(low - z, z - high)
        toe = np.clip((2.5 - edge) / 1.7, 0, 1)
        end = np.clip((x + 47) / 4 if x < 0 else (218 - x) / 5 if x > 170 else 1, 0, 1)
        return float(y + (min(y, self.floor - .31) - y) * toe * end), float(toe * end)

    def extend(self, target):
        geom = {key: self.model.read(index) for key, index in self.attributes.items()}
        count = 0
        faces = []
        extra = {key: [] for key in geom}
        for side, pair in enumerate(self.edges):
            if self.positions[pair[0], 2] > self.positions[pair[1], 2]:
                pair = pair[::-1]
            previous = None
            for distance in range(0, 45, 2):
                p = self.section(side, distance)
                p = p[np.argsort(p[:, 2])]
                for key, values in geom.items():
                    new = p if key == "POSITION" else values[pair].copy()
                    if key == "TEXCOORD_0":
                        new[:, 0] += (1 if side == 0 else -1) * distance * .0038
                    extra[key].append(new)
                if previous is not None:
                    low, high = previous
                    row = (low, high, count, high, count + 1, count)
                    if side == 0:
                        row = (low, count, high, high, count, count + 1)
                    faces.append(row)
                previous = (count, count + 1)
                count += 2

        surface = {"attributes": {}, "material": self.mesh["material"]}
        for key, values in extra.items():
            attribute = np.concatenate(values)
            surface["attributes"][key] = self.model.acc(attribute, f"VEC{attribute.shape[1]}")
        surface["indices"] = self.model.acc(np.concatenate(faces), "SCALAR", 5125)
        self.model.d["meshes"][0]["primitives"] = [surface]
        self.model.d["nodes"][0]["name"] = "river-mouths"
        self.model.d.setdefault("extras", {})["riverMouths"] = 2
        target.parent.mkdir(parents=True, exist_ok=True)
        self.model.save(target)

    def sink_land_caps(self, source, target):
        land = GLB(source)
        attributes = land.d["meshes"][0]["primitives"][0]["attributes"]
        vertices = land.read(attributes["POSITION"])
        ends = (vertices[:, 0].min(), vertices[:, 0].max())
        for edge, end in zip(self.edges, ends):
            low, high = sorted(self.positions[edge, 2])
            fraction = (vertices[:, 2] - low) / (high - low)
            # Preserve the actual banks. Only lower the caps through the wet core.
            mask = (np.abs(vertices[:, 0] - end) < .40) & (fraction > .13) & (fraction < .87)
            assert mask.any()
            vertices[mask, 1] = np.minimum(vertices[mask, 1], self.floor - .065)
        attributes["POSITION"] = land.acc(vertices, "VEC3")
        target.parent.mkdir(parents=True, exist_ok=True)
        land.save(target)


def terrain_sectors():
    # Only add tessellation near the two valleys where the banks turn.
    for step in range(160):
        angle = 2 * pi * step / 160
        west = atan2(26, -85) < angle < atan2(13, -85) + .08
        east = angle < .15 or angle > 2 * pi - .24
        yield 4 if west or east else 1
