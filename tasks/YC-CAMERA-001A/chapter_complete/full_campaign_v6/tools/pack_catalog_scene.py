"""Build render copies of referenced static catalog models, grouped by material."""

from collections import defaultdict
from copy import deepcopy
from pathlib import Path
import re
import sys

import numpy as np

GAME = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(GAME / "catalog_battle"))
from build_draw_models import GLB, transform


def scene_paths():
    for folder in ("catalog_arch", "catalog_life"):
        manifest = (GAME / folder / "bindings.lua").read_text(encoding="utf-8")
        yield from re.findall(r'"(catalog_[^"]+\.glb)"', manifest)
    catalog = (GAME / "CatalogSceneModels.lua").read_text(encoding="utf-8")
    yield from re.findall(r'"(catalog_[^"]+\.glb)"', catalog)
    for model in re.findall(r'\{"([^"]+)"', catalog):
        yield f"catalog_life/{model}.glb"
    yield "catalog_arch/3D-WAT-003.glb"
    yield "catalog_life/3D-TRN-002.glb"
    yield "catalog_life/3D-CUL-005.glb"


def pack(source, out_path):
    model = GLB(source)
    doc = model.d
    if {"skins", "animations", "extensions", "extensionsRequired", "extensionsUsed"} & doc.keys():
        return
    if any(m.get("alphaMode") == "BLEND" for m in doc["materials"]):
        return
    parts = defaultdict(list)
    source_count = 0

    def gather(index, parent):
        nonlocal source_count
        node = doc["nodes"][index]
        world = parent @ transform(node)
        basis = world[:3, :3]
        if "mesh" in node:
            for primitive in doc["meshes"][node["mesh"]]["primitives"]:
                assert primitive.get("mode", 4) == 4 and "targets" not in primitive
                attributes = primitive["attributes"]
                assert set(attributes) == {"POSITION", "NORMAL", "TEXCOORD_0"}
                points = model.read(attributes["POSITION"]) @ basis.T + world[:3, 3]
                normals = model.read(attributes["NORMAL"]) @ np.linalg.inv(basis)
                normals /= np.linalg.norm(normals, axis=1, keepdims=True)
                uv = model.read(attributes["TEXCOORD_0"])
                corners = model.read(primitive["indices"]).ravel()
                if np.linalg.det(basis) < 0:
                    corners = corners.reshape(-1, 3)[:, [0, 2, 1]].ravel()
                parts[primitive["material"]].append((points, normals, uv, corners))
                source_count += 1
        for child in node.get("children", ()):
            gather(child, world)

    for root in doc["scenes"][doc.get("scene", 0)]["nodes"]:
        gather(root, np.eye(4))
    if source_count <= len(parts):
        return

    output = GLB()
    for key in ("materials", "textures", "samplers", "images"):
        if key in doc:
            output.d[key] = deepcopy(doc[key])
    for image in output.d.get("images", ()):
        view = doc["bufferViews"][image["bufferView"]]
        offset = view.get("byteOffset", 0)
        image["bufferView"] = output.view(model.buf[offset:offset + view["byteLength"]])
    primitives = []
    for material, chunks in sorted(parts.items()):
        indices = []
        count = 0
        for points, _, _, corners in chunks:
            indices.append(corners.astype(np.uint32) + count)
            count += len(points)
        attributes = {
            name: output.acc(np.vstack([chunk[i] for chunk in chunks]), kind)
            for i, (name, kind) in enumerate((("POSITION", "VEC3"), ("NORMAL", "VEC3"), ("TEXCOORD_0", "VEC2")))
        }
        primitives.append(dict(material=material, attributes=attributes,
                               indices=output.acc(np.concatenate(indices), "SCALAR", 5123 if count <= 65536 else 5125)))
    output.d["nodes"] = [{"mesh": 0}]
    output.d["meshes"] = [{"primitives": primitives}]
    output.save(out_path)
    return source_count, len(primitives)


if __name__ == "__main__":
    for path in sorted(set(scene_paths())):
        source = GAME / path
        if source.is_file():
            result = pack(source, source.with_suffix(".render.glb"))
            if result:
                print(path, *result)
