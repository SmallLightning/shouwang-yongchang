"""Derive the V6 exploration rig without changing the source mesh or animation clips."""

from collections import defaultdict
from copy import deepcopy
from hashlib import sha256
import json
import math
from pathlib import Path
import struct


HERE = Path(__file__).resolve().parent
SOURCE = HERE.parents[3] / "assets/characters/gu_suchuan_rig_v2/GuSuchuan-rig-v2.glb"
OUTPUT = HERE / "motion/exploration"
FORMATS = {5121: "B", 5123: "H", 5125: "I", 5126: "f"}
SIZES = {"SCALAR": 1, "VEC2": 2, "VEC3": 3, "VEC4": 4, "MAT4": 16}
CLIPS = ("idle_sword", "Start", "Walk", "Run", "Stop", "Turn", "water_walk",
         "Jump", "dodge_jade", "slash_1", "slash_2", "slash_3")


class Asset:
    def __init__(self, source):
        self.source = source
        length = struct.unpack_from("<I", source, 12)[0]
        self.doc = json.loads(source[20:20 + length])
        self.binary = source[28 + length:]

    def view(self, index):
        view = self.doc["bufferViews"][index]
        offset = view.get("byteOffset", 0)
        return self.binary[offset:offset + view["byteLength"]]

    def values(self, index):
        accessor = self.doc["accessors"][index]
        fmt = "<" + SIZES[accessor["type"]] * FORMATS[accessor["componentType"]]
        view = accessor["bufferView"]
        step = self.doc["bufferViews"][view].get("byteStride", struct.calcsize(fmt))
        start = accessor.get("byteOffset", 0)
        data = self.view(view)
        return [struct.unpack_from(fmt, data, start + i * step)
                for i in range(accessor["count"])]


class Part:
    def __init__(self, asset, name):
        self.asset = asset
        self.name = name
        self.binary = bytearray()
        self.doc = {
            "asset": {"version": "2.0"},
            "scene": 0, "scenes": [{"nodes": [0]}],
            "nodes": [{"name": name, "mesh": 0}],
            "meshes": [{"primitives": []}],
            "bufferViews": [], "accessors": [], "materials": []
        }

    def accessor(self, data, kind, component, target, bounds=False):
        fmt = "<" + SIZES[kind] * FORMATS[component]
        offset = len(self.binary)
        self.binary.extend(b"".join(struct.pack(fmt, *row) for row in data))
        size = len(self.binary) - offset
        self.binary.extend(b"\0" * (-size % 4))
        view = len(self.doc["bufferViews"])
        self.doc["bufferViews"].append({
            "buffer": 0, "byteOffset": offset, "byteLength": size, "target": target
        })
        value = {"bufferView": view, "componentType": component, "count": len(data), "type": kind}
        if bounds:
            value["min"] = [min(col) for col in zip(*data)]
            value["max"] = [max(col) for col in zip(*data)]
        i = len(self.doc["accessors"])
        self.doc["accessors"].append(value)
        return i

    def add(self, primitive, faces, inverse=None, geometry=None):
        attributes = primitive["attributes"]
        assert primitive.get("mode", 4) == 4
        index = {v: j for j, v in enumerate(sorted(set(faces)))}
        out = {}
        for attr, acc in attributes.items():
            if attr in {"JOINTS_0", "WEIGHTS_0"}:
                continue
            spec = self.asset.doc["accessors"][acc]
            values = self.asset.values(acc) if geometry is None else geometry[attr]
            selected = [values[i] for i in index]
            if inverse is not None and attr in {"POSITION", "NORMAL"}:
                selected = [transform(inverse, row, attr == "POSITION") for row in selected]
            out[attr] = self.accessor(selected, spec["type"], spec["componentType"], 34962, attr == "POSITION")

        material = deepcopy(self.asset.doc["materials"][primitive["material"]])
        if "baseColorTexture" in material["pbrMetallicRoughness"]:
            assert len(self.asset.doc["images"]) == 1 and len(self.asset.doc["textures"]) == 1
            self.doc.update(images=[{"uri": "atlas.png"}],
                            textures=self.asset.doc["textures"], samplers=self.asset.doc["samplers"])
        section = {
            "attributes": out,
            "indices": self.accessor([(index[v],) for v in faces], "SCALAR", 5123, 34963),
            "material": len(self.doc["materials"])
        }
        self.doc["materials"].append(material)
        self.doc["meshes"][0]["primitives"].append(section)

    def save(self):
        self.doc["buffers"] = [{"byteLength": len(self.binary)}]
        data = json.dumps(self.doc, separators=(",", ":")).encode()
        data += b" " * (-len(data) % 4)
        header = struct.pack("<4sII", b"glTF", 2, 28 + len(data) + len(self.binary))
        result = header + struct.pack("<I4s", len(data), b"JSON") + data
        result += struct.pack("<I4s", len(self.binary), b"BIN\0") + self.binary
        write(OUTPUT / f"{self.name}.glb", result)


def transform(matrix, value, position):
    result = tuple(sum(matrix[4 * col + row] * value[col] for col in range(3)) +
                   (matrix[12 + row] if position else 0) for row in range(3))
    if position:
        return result
    norm = math.sqrt(sum(x * x for x in result))
    return tuple(x / norm for x in result)


def write(path, data):
    if not path.is_file() or path.read_bytes() != data:
        path.write_bytes(data)


def lua(value):
    if isinstance(value, str):
        return json.dumps(value)
    if isinstance(value, bool):
        return "true" if value else "false"
    if isinstance(value, (int, float)):
        return format(value, ".9g")
    return "{" + ",".join(lua(item) for item in value) + "}"


def main():
    asset = Asset(SOURCE.read_bytes())
    doc = asset.doc
    joints = doc["skins"][0]["joints"]
    matrices = asset.values(doc["skins"][0]["inverseBindMatrices"])
    nodes = doc["nodes"]
    names = [node["name"] for node in nodes]
    parents = {child: i for i, node in enumerate(nodes) for child in node.get("children", [])}
    # Same external sword as HeroActor. The GLB's internal blade would overlap it.
    active = [i for i, node in enumerate(nodes) if "skin" not in node and names[i] != "blade_in_hand"]
    index = {key: i + 1 for i, key in enumerate(active)}
    parts = {}
    total = 0
    OUTPUT.mkdir(parents=True, exist_ok=True)
    write(OUTPUT / "atlas.png", asset.view(doc["images"][0]["bufferView"]))
    for primitive in doc["meshes"][0]["primitives"]:
        weights = asset.values(primitive["attributes"]["WEIGHTS_0"])
        ids = asset.values(primitive["attributes"]["JOINTS_0"])
        assert all(sum(w > 1e-7 for w in row) == 1 and abs(max(row) - 1) < 1e-6 for row in weights)
        binding = [ids[i][row.index(max(row))] for i, row in enumerate(weights)]
        indices = [v[0] for v in asset.values(primitive["indices"])]
        by_bone = defaultdict(list)
        for i in range(0, len(indices), 3):
            face = indices[i:i + 3]
            j = binding[face[0]]
            assert all(binding[v] == j for v in face), "Cannot split a cross-joint triangle"
            by_bone[j].extend(face)
        geometry = {attr: asset.values(acc) for attr, acc in primitive["attributes"].items()
                    if attr not in {"JOINTS_0", "WEIGHTS_0"}}
        for j, faces in sorted(by_bone.items()):
            node = joints[j]
            if node not in parts:
                parts[node] = Part(asset, names[node])
            inverse = matrices[j]
            assert all(abs(sum(inverse[4*c+r] * inverse[4*k+r] for r in range(3)) - int(c == k)) < 1e-5
                       for c in range(3) for k in range(3)), "Bind basis is not orthonormal"
            parts[node].add(primitive, faces, inverse, geometry)
            total += len(faces) // 3
    for i in active:
        if "mesh" in nodes[i]:
            parts[i] = Part(asset, names[i])
            for primitive in doc["meshes"][nodes[i]["mesh"]]["primitives"]:
                faces = [v[0] for v in asset.values(primitive["indices"])]
                parts[i].add(primitive, faces)
    for part in parts.values():
        part.save()

    animations = {entry["name"]: entry for entry in doc["animations"]}
    lines = ["-- Derived from GuSuchuan-rig-v2.glb. Run build_exploration_rig.py to regenerate.",
             "return {", f" source={lua(sha256(asset.source).hexdigest())},", " joints={"]
    defaults = {"translation": (0, 0, 0), "rotation": (0, 0, 0, 1), "scale": (1, 1, 1)}
    for i in active:
        node = nodes[i]
        row = [names[i], index.get(parents.get(i), 0), i in parts]
        row.extend(component for path in defaults for component in node.get(path, defaults[path]))
        lines.append(f"  {lua(row)},")
    lines.extend((" },", " clips={"))
    for name in CLIPS:
        animation = animations[name]
        duration = max(asset.values(s["input"])[-1][0] for s in animation["samplers"])
        lines.append(f"  {name}={{duration={lua(duration)},tracks={{")
        for channel in animation["channels"]:
            target = channel["target"]
            i = target["node"]
            if i not in index:
                continue
            path = list(defaults).index(target["path"]) + 1
            sampler = animation["samplers"][channel["sampler"]]
            interpolation = sampler.get("interpolation", "LINEAR")
            assert interpolation in {"LINEAR", "STEP"}
            keys = [item[0] for item in asset.values(sampler["input"])]
            values = asset.values(sampler["output"])
            lines.append(f"   {lua([index[i], path, interpolation == 'STEP', keys, [v for row in values for v in row]])},")
        lines.append("  }},")
    lines.extend((" }", "}", ""))
    write(OUTPUT / "tracks.lua", "\n".join(lines).encode())
    print(f"{len(parts)} parts, {total} source skinned triangles, {len(CLIPS)} original clips")


if __name__ == "__main__":
    main()
