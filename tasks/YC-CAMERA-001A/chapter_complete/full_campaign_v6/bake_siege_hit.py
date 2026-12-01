"""Bake the Block-to-Death bridge and the guarded spear entry mark for V6."""

import json
import struct
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
SOURCE = HERE.parent / "r2/motion/GuSuchuan-ACT-R2.glb"
OUTPUT = HERE / "motion/GuSuchuan-ACT-R2.glb"
SCALE = .413054415
LIFT = .039501042
BRIDGE_END = 10


def read_accessor(doc, binary, index):
    accessor = doc["accessors"][index]
    view = doc["bufferViews"][accessor["bufferView"]]
    dtype = np.dtype({5121: "u1", 5123: "<u2", 5125: "<u4", 5126: "<f4"}[accessor["componentType"]])
    size = {"SCALAR": 1, "VEC3": 3, "VEC4": 4, "MAT4": 16}[accessor["type"]]
    offset = view.get("byteOffset", 0) + accessor.get("byteOffset", 0)
    return np.ndarray(
        (accessor["count"], size), dtype, binary, offset,
        (view.get("byteStride", dtype.itemsize * size), dtype.itemsize),
    ).copy()


def add_accessor(doc, binary, values, kind):
    data = np.asarray(values, dtype="<f4")
    doc["bufferViews"].append({"buffer": 0, "byteOffset": len(binary), "byteLength": data.nbytes})
    binary.extend(data.tobytes())
    accessor = {"bufferView": len(doc["bufferViews"]) - 1, "count": len(data),
                "componentType": 5126, "type": kind}
    if kind == "SCALAR":
        accessor.update(min=[float(data[0])], max=[float(data[-1])])
    doc["accessors"].append(accessor)
    return len(doc["accessors"]) - 1


def tracks(doc, binary, animation):
    result = {}
    for channel in animation["channels"]:
        sampler = animation["samplers"][channel["sampler"]]
        assert sampler.get("interpolation", "LINEAR") == "LINEAR"
        key = channel["target"]["node"], channel["target"]["path"]
        result[key] = (
            read_accessor(doc, binary, sampler["input"]).ravel(),
            read_accessor(doc, binary, sampler["output"]),
        )
    return result


def mix(a, b, amount, rotation):
    if rotation:
        dot = float(a @ b)
        if dot < 0:
            b, dot = -b, -dot
        if dot < .9995:
            angle = np.arccos(dot)
            return (np.sin((1 - amount) * angle) * a + np.sin(amount * angle) * b) / np.sin(angle)
    value = a * (1 - amount) + b * amount
    return value / np.linalg.norm(value) if rotation else value


def sample(track, time, rotation):
    times, values = track
    i = int(np.searchsorted(times, time, side="right")) - 1
    if i < 0:
        return values[0]
    if i == len(times) - 1:
        return values[i]
    return mix(values[i], values[i + 1], (time - times[i]) / (times[i + 1] - times[i]), rotation)


def world_pose(doc, animation, time):
    parents = {child: i for i, node in enumerate(doc["nodes"]) for child in node.get("children", [])}
    cache = {}

    def pose(i):
        if i in cache:
            return cache[i]
        node = doc["nodes"][i]
        values = []
        for key, default in (("translation", [0, 0, 0]), ("rotation", [0, 0, 0, 1]), ("scale", [1, 1, 1])):
            track = animation.get((i, key))
            values.append(sample(track, time, key == "rotation") if track else node.get(key, default))
        translation, quat, scale = values
        x, y, z, w = quat / np.linalg.norm(quat)
        matrix = np.eye(4)
        matrix[:3, :3] = np.array([
            [1 - 2 * (y * y + z * z), 2 * (x * y - z * w), 2 * (x * z + y * w)],
            [2 * (x * y + z * w), 1 - 2 * (x * x + z * z), 2 * (y * z - x * w)],
            [2 * (x * z - y * w), 2 * (y * z + x * w), 1 - 2 * (x * x + y * y)],
        ]) * scale
        matrix[:3, 3] = translation
        cache[i] = pose(parents[i]) @ matrix if i in parents else matrix
        return cache[i]

    return [pose(i) for i in range(len(doc["nodes"]))]


def skin_vertices(doc, binary, animation, time):
    pose = world_pose(doc, animation, time)
    skin = doc["skins"][0]
    inv = read_accessor(doc, binary, skin["inverseBindMatrices"]).reshape(-1, 4, 4).transpose(0, 2, 1)
    transforms = np.asarray(pose)[skin["joints"]] @ inv
    primitive = doc["meshes"][0]["primitives"][0]
    attrs = primitive["attributes"]
    pos = read_accessor(doc, binary, attrs["POSITION"])
    ids = read_accessor(doc, binary, attrs["JOINTS_0"])
    weights = read_accessor(doc, binary, attrs["WEIGHTS_0"])
    p4 = np.column_stack((pos, np.ones(len(pos))))
    moved = np.sum((transforms[ids] @ p4[:, None, :, None])[..., 0] * weights[..., None], axis=1)
    return moved[:, :3] * np.array([-SCALE, SCALE, -SCALE]) + [0, LIFT, 0]


def first_triangle(vertices, triangles, origin, direction):
    a, b, c = vertices[triangles].transpose(1, 0, 2)
    p = np.cross(direction, c - a)
    determinant = np.einsum("ij,ij->i", b - a, p)
    inverse = np.divide(1, determinant, out=np.zeros_like(determinant), where=abs(determinant) > 1e-8)
    delta = origin - a
    u = inverse * np.einsum("ij,ij->i", delta, p)
    q = np.cross(delta, b - a)
    v = inverse * (q @ direction)
    distance = inverse * np.einsum("ij,ij->i", c - a, q)
    distance[(u < 0) | (v < 0) | (u + v > 1) | (distance <= 0)] = np.inf
    i = int(np.argmin(distance))
    assert np.isfinite(distance[i]), "expected the descending spear to meet a garment triangle"
    return triangles[i], np.array([1 - u[i] - v[i], u[i], v[i]])


def main():
    blob = SOURCE.read_bytes()
    length = struct.unpack_from("<I", blob, 12)[0]
    doc = json.loads(blob[20:20 + length])
    binary = bytearray(blob[28 + length:])
    animations = {a["name"]: a for a in doc["animations"]}
    block = tracks(doc, binary, animations["Block"])
    death = animations["Death"]
    original = tracks(doc, binary, death)
    for channel in death["channels"]:
        node, key = channel["target"]["node"], channel["target"]["path"]
        guarded = block.get((node, key))
        if guarded is None:
            continue
        times, values = original[node, key]
        initial = guarded[1][-1]
        if np.allclose(initial, values[0], atol=1e-6):
            continue
        kind = "VEC4" if key == "rotation" else "VEC3"
        sampler = death["samplers"][channel["sampler"]]
        start_times = np.arange(BRIDGE_END, dtype=float) / 30
        keep = times >= BRIDGE_END / 30 - 1e-6
        start_values = []
        for f, time in enumerate(start_times):
            t = f / BRIDGE_END
            eased = t * t * (3 - 2 * t)
            start_values.append(mix(initial, sample((times, values), time, key == "rotation"), eased, key == "rotation"))
        if times[keep][0] > BRIDGE_END / 30 + 1e-6:
            start_times = np.append(start_times, BRIDGE_END / 30)
            start_values.append(sample((times, values), BRIDGE_END / 30, key == "rotation"))
        sampler["input"] = add_accessor(doc, binary, np.concatenate((start_times, times[keep])), "SCALAR")
        sampler["output"] = add_accessor(doc, binary, np.vstack((start_values, values[keep])), kind)

    guarded = skin_vertices(doc, binary, block, .9)
    indices = doc["meshes"][0]["primitives"][0]["indices"]
    triangles = read_accessor(doc, binary, indices).reshape(-1, 3)
    # Enter the visible front of the chest above the pendant, between the forearms.
    direction = np.array([-.40, -.56, -.82])
    direction /= np.linalg.norm(direction)
    origin = np.array([.035, .576, .093]) - .65 * direction
    face, weights = first_triangle(guarded, triangles, origin, direction)
    contact = weights @ guarded[face]
    assert abs(contact[0]) < .060 and .54 <= contact[1] <= .59 and contact[2] > .10, contact
    changed = tracks(doc, binary, death)
    assert np.allclose(world_pose(doc, changed, 0), world_pose(doc, block, .9), atol=1e-6)
    for frame in range(BRIDGE_END, 91):
        assert np.allclose(world_pose(doc, changed, frame / 30), world_pose(doc, original, frame / 30), atol=1e-6)
    mark = ", ".join(f"{axis:.9f}" for axis in np.concatenate((contact, direction)))
    (HERE / "SiegeHitTrack.lua").write_text(
        "-- Generated by bake_siege_hit.py. Coat point and travel direction in hero-local H.\n"
        "return {" + mark + "}\n", encoding="ascii",
    )

    doc["buffers"][0]["byteLength"] = len(binary)
    encoded = json.dumps(doc, separators=(",", ":")).encode()
    encoded += b" " * (-len(encoded) % 4)
    OUTPUT.write_bytes(
        struct.pack("<4sII", b"glTF", 2, 28 + len(encoded) + len(binary))
        + struct.pack("<I4s", len(encoded), b"JSON") + encoded
        + struct.pack("<I4s", len(binary), b"BIN\0") + binary
    )
    print("Guard contact", contact, "Direction", direction)


if __name__ == "__main__":
    main()
