"""Bake the roof chimney and reusable transparent smoke puff for V6."""

from math import exp
from pathlib import Path
import sys

from PIL import Image

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT.parents[2] / "YC-012A/tools"))
from glb import GLB


def linear(rgb):
    return tuple(((c / 255 + .055) / 1.055) ** 2.4 if c > 10 else c / 3294.6 for c in rgb)


def chimney(path):
    model = GLB()
    positions, normals, colors = [], [], []
    sides = ((-1, 0, 0), (0, 0, 1), (1, 0, 0), (0, 0, -1))
    masonry = ((130, 109, 91), (153, 129, 107), (120, 102, 89), (145, 124, 105))
    stone = ((105, 102, 91), (137, 130, 112), (111, 105, 96), (124, 116, 100))

    def ring(y, x, z):
        return [(-x, y, -z), (-x, y, z), (x, y, z), (x, y, -z)]

    def face(a, b, c, d, normal, color):
        positions.extend((a, b, c, a, c, d))
        normals.extend([normal] * 6)
        colors.extend([linear(color)] * 6)

    def course(lower, upper, palette):
        for i, normal in enumerate(sides):
            j = (i + 1) % 4
            face(lower[i], lower[j], upper[j], upper[i], normal, palette[i])

    # The exposed stack has shallow mortar grooves and a projecting stone cap.
    base = ring(0, .186, .158)
    middle = ring(.42, .18, .153)
    course(base, middle, masonry)
    course(middle, ring(.451, .168, .141), stone)
    course(ring(.451, .168, .141), ring(.47, .18, .153), stone)
    course(ring(.47, .18, .153), ring(.82, .166, .148), masonry[::-1])
    course(ring(.82, .166, .148), ring(.87, .215, .184), stone)
    outer = ring(1, .215, .184)
    course(ring(.87, .215, .184), outer, stone)

    inner = ring(1, .100, .084)
    throat = ring(.73, .090, .073)
    for i in range(4):
        j = (i + 1) % 4
        face(outer[i], outer[j], inner[j], inner[i], (0, 1, 0), (133, 125, 109))
        face(throat[j], throat[i], inner[i], inner[j],
             tuple(-value for value in sides[i]), (63, 53, 46))
    face(*throat, (0, 1, 0), (39, 35, 32))

    model.d["materials"] = [{"pbrMetallicRoughness": {"roughnessFactor": .95, "metallicFactor": 0}}]
    model.d["meshes"] = [{"primitives": [{"attributes": {
        "POSITION": model.acc(positions, "VEC3"),
        "NORMAL": model.acc(normals, "VEC3"),
        "COLOR_0": model.acc(colors, "VEC3"),
    }, "material": 0}]}]
    model.d["nodes"] = [{"mesh": 0}]
    model.save(path)


def smoke_puff(path):
    size = 40
    lobes = ((-.25, -.10, .55, .66), (.22, .10, .67, .73), (-.08, .32, .61, .42))
    pixels = []
    for row in range(size):
        for col in range(size):
            x, y = 2 * (col + .5) / size - 1, 2 * (row + .5) / size - 1
            density = 0.0
            for cx, cy, rx, ry in lobes:
                d = ((x - cx) / rx) ** 2 + ((y - cy) / ry) ** 2
                density = max(density, exp(-2 * d))
            fade = min(1, max(0, (density - .10) / .69))
            fade = fade * fade * (3 - 2 * fade)
            # Keep a little finite-resolution character while softening each silhouette.
            alpha = round(fade * 20) * 12
            value = round(232 + 23 * (1 - fade))
            pixels.append((value, value, value, alpha))
    texture = Image.new("RGBA", (size, size))
    texture.putdata(pixels)

    model = GLB()
    model.texture(texture)
    model.d["samplers"][0].update(wrapS=33071, wrapT=33071)
    model.d["extensionsUsed"] = ["KHR_materials_unlit"]
    model.d["materials"][0].update(alphaMode="BLEND", extensions={"KHR_materials_unlit": {}})
    model.d["meshes"] = [{"primitives": [{"attributes": {
        "POSITION": model.acc([(-.5, -.5, 0), (.5, -.5, 0), (.5, .5, 0), (-.5, .5, 0)], "VEC3"),
        "TEXCOORD_0": model.acc([(0, 1), (1, 1), (1, 0), (0, 0)], "VEC2"),
    }, "indices": model.acc([0, 1, 2, 0, 2, 3], "SCALAR", 5123), "material": 0}]}]
    model.d["nodes"] = [{"mesh": 0}]
    model.save(path)


def bake(output):
    chimney(output / "roof-chimney.glb")
    smoke_puff(output / "roof-smoke-puff.glb")


if __name__ == "__main__":
    bake(ROOT / "v6models")
