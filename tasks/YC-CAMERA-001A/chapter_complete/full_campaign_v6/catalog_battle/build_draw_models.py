"""Batch selected battlefield meshes by material without changing the archived GLBs."""
from collections import defaultdict
from functools import lru_cache
from io import BytesIO
from pathlib import Path
import sys

import numpy as np
from PIL import Image

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[3] / "YC-012A" / "tools"))
from glb import GLB


def transform(node):
    if "matrix" in node:
        return np.array(node["matrix"]).reshape(4, 4).T
    x, y, z, w = node.get("rotation", (0, 0, 0, 1))
    result = np.eye(4)
    result[:3, :3] = np.array([
        [1 - 2*(y*y+z*z), 2*(x*y-z*w), 2*(x*z+y*w)],
        [2*(x*y+z*w), 1 - 2*(x*x+z*z), 2*(y*z-x*w)],
        [2*(x*z-y*w), 2*(y*z+x*w), 1 - 2*(x*x+y*y)],
    ]) @ np.diag(node.get("scale", (1, 1, 1)))
    result[:3, 3] = node.get("translation", (0, 0, 0))
    return result


def texture_atlas(model):
    doc = model.d
    patches = []
    for material in doc["materials"]:
        texture = material["pbrMetallicRoughness"]["baseColorTexture"]["index"]
        image = doc["images"][doc["textures"][texture]["source"]]
        view = doc["bufferViews"][image["bufferView"]]
        start = view.get("byteOffset", 0)
        with Image.open(BytesIO(model.buf[start:start+view["byteLength"]])) as patch:
            patches.append(patch.convert("RGBA"))
    width = 1 << max(9, (max(patch.width for patch in patches)+8).bit_length())
    positions = {}
    x = y = 4
    row = 0
    for index in sorted(range(len(patches)), key=lambda i: -patches[i].height):
        patch = patches[index]
        if x+patch.width+4 > width:
            x,y,row = 4,y+row+8,0
        positions[index] = (x,y)
        x += patch.width+8
        row = max(row,patch.height)
    height = 1 << max(9, (y+row+4).bit_length())
    atlas = Image.new("RGBA", (width,height))
    regions = {}
    for index, patch in enumerate(patches):
        x,y = positions[index]
        w,h = patch.size
        atlas.paste(patch,(x,y))
        atlas.paste(patch.crop((0,0,1,h)),(x-1,y))
        atlas.paste(patch.crop((w-1,0,w,h)),(x+w,y))
        atlas.paste(atlas.crop((x-1,y,x+w+1,y+1)),(x-1,y-1))
        atlas.paste(atlas.crop((x-1,y+h-1,x+w+1,y+h)),(x-1,y+h))
        regions[index] = (np.array((x/width,y/height)),np.array((w/width,h/height)))
    payload = BytesIO()
    atlas.save(payload, format="PNG")
    doc["images"].append(dict(bufferView=model.view(payload.getvalue()), mimeType="image/png"))
    doc["textures"].append(dict(sampler=0, source=len(doc["images"])-1))
    material = dict(doc["materials"][0])
    material["pbrMetallicRoughness"] = dict(material["pbrMetallicRoughness"],
                                           baseColorTexture=dict(index=len(doc["textures"])-1))
    doc["materials"].append(material)
    return len(doc["materials"])-1, regions


def pack(asset, include=lambda name: True):
    model = GLB(HERE / f"3D-{asset}.glb")
    doc = model.d
    nodes = doc["nodes"]
    atlas = texture_atlas(model) if asset == "SOL-001" else None
    if atlas:
        # The battlefield uses these two clips. Their four shape tracks are all zero.
        doc["animations"] = [clip for clip in doc["animations"] if clip["name"] in ("Idle", "Walk")]
        for clip in doc["animations"]:
            retained_channels = []
            for channel in clip["channels"]:
                if channel["target"]["path"] == "weights":
                    assert not model.read(clip["samplers"][channel["sampler"]]["output"]).any()
                else:
                    retained_channels.append(channel)
            clip["channels"] = retained_channels
    roots = doc["scenes"][doc.get("scene", 0)]["nodes"]
    nodes_in_scene = tuple(roots)
    parents = {child: i for i, node in enumerate(nodes) for child in node.get("children", ())}
    active = {c["target"]["node"] for animation in doc.get("animations", ())
              for c in animation["channels"] if c["target"]["path"] != "weights"}
    skin = bool(active)
    joints = sorted(active | set(roots)) if skin else []
    joint_index = {node: slot for slot, node in enumerate(joints)}

    @lru_cache(None)
    def world(index):
        local = transform(nodes[index])
        return world(parents[index]) @ local if index in parents else local

    @lru_cache(None)
    def owner(index):
        return joint_index[index] if index in joint_index else owner(parents[index])

    batches = defaultdict(list)
    for index, node in enumerate(nodes):
        if "mesh" not in node:
            continue
        mesh = doc["meshes"][node["mesh"]]
        if not include(node.get("name", "")):
            del node["mesh"]
            continue
        matrix = world(index)
        for prim in mesh["primitives"]:
            assert prim.get("mode", 4) == 4
            assert set(prim["attributes"]) == {"POSITION", "NORMAL", "TEXCOORD_0"}
            data = {name: model.read(accessor) for name, accessor in prim["attributes"].items()}
            data["POSITION"] = data["POSITION"] @ matrix[:3, :3].T + matrix[:3, 3]
            normal = data["NORMAL"] @ np.linalg.inv(matrix[:3, :3])
            data["NORMAL"] = normal / np.linalg.norm(normal, axis=1, keepdims=True)
            if skin:
                count = len(normal)
                data["JOINTS_0"] = np.tile((owner(index), 0, 0, 0), (count, 1))
                data["WEIGHTS_0"] = np.tile((1, 0, 0, 0), (count, 1))
            corners = model.read(prim["indices"]).ravel() if "indices" in prim else np.arange(len(normal))
            if np.linalg.det(matrix[:3, :3]) < 0:
                corners = corners.reshape(-1, 3)[:, [0, 2, 1]].ravel()
            material = prim["material"]
            if atlas:
                atlas_material, regions = atlas
                origin, span = regions[material]
                uv = data["TEXCOORD_0"]
                assert np.min(uv) >= -.000001 and np.max(uv) <= 1.000001
                data["TEXCOORD_0"] = origin + uv*span
                material = atlas_material
            else:
                assert "targets" not in prim
            batches[material].append((data, corners))
        del node["mesh"]

    def primitive(material, group):
        attrs = {}
        for name in group[0][0]:
            values = np.vstack([data[name] for data, _ in group])
            component = 5123 if name == "JOINTS_0" else 5126
            attrs[name] = model.acc(values, f"VEC{values.shape[1]}", component)
        offset = 0
        indices = []
        for data, corners in group:
            indices.append(corners + offset)
            offset += len(data["POSITION"])
        return dict(material=material, attributes=attrs,
                    indices=model.acc(np.concatenate(indices), "SCALAR", 5123 if offset <= 65536 else 5125))

    primitives = [primitive(material, parts) for material, parts in sorted(batches.items())]
    mesh_index = len(doc["meshes"])
    doc["meshes"].append(dict(primitives=primitives))
    packed_node = dict(name=f"{asset} material batches", mesh=mesh_index)
    if skin:
        bind = np.linalg.inv(np.array([world(i) for i in joints]))
        accessor = model.acc(bind.transpose(0, 2, 1), "MAT4")
        doc["skins"] = [dict(joints=joints, skeleton=nodes_in_scene[0], inverseBindMatrices=accessor)]
        packed_node["skin"] = 0
    roots.append(len(nodes))
    nodes.append(packed_node)
    model.save(HERE / f"{asset}.draw.glb")
    print(asset, "active primitives", len(primitives), "joints", len(joints))


def euler(rx, ry, rz):
    x, y, z = np.deg2rad([rx, ry, rz])
    cx, cy, cz = np.cos([x, y, z])
    sx, sy, sz = np.sin([x, y, z])
    return (np.array([[cz, -sz, 0], [sz, cz, 0], [0, 0, 1]])
            @ np.array([[cy, 0, sy], [0, 1, 0], [-sy, 0, cy]])
            @ np.array([[1, 0, 0], [0, cx, -sx], [0, sx, cx]]))


def equip(asset, equipment):
    model = GLB(HERE / f"3D-{asset}.glb")
    doc = model.d
    body_node, = [node for node in doc["nodes"] if "skin" in node]
    body_mesh = doc["meshes"][body_node["mesh"]]
    body_primitive, = body_mesh["primitives"]
    skin = doc["skins"][body_node["skin"]]
    inverse = model.read(skin["inverseBindMatrices"]).reshape(-1,4,4).transpose(0,2,1)
    bind = np.linalg.inv(inverse)
    body = {name: model.read(index) for name, index in body_primitive["attributes"].items()}
    pieces = [(body,model.read(body_primitive["indices"]).ravel(),body_primitive["material"])]
    for bone, item, scale, grip, angles, shift in equipment:
        source = GLB(HERE / f"{item}.draw.glb")
        original, = source.d["meshes"][-1]["primitives"]
        material = source.d["materials"][original["material"]]
        texture = source.d["textures"][material["pbrMetallicRoughness"]["baseColorTexture"]["index"]]
        image = source.d["images"][texture["source"]]
        view = source.d["bufferViews"][image["bufferView"]]
        start = view.get("byteOffset", 0)
        payload = source.buf[start:start+view["byteLength"]]
        doc.setdefault("images", []).append(dict(bufferView=model.view(payload), mimeType=image["mimeType"]))
        sampler = source.d["samplers"][texture["sampler"]] if "sampler" in texture else {}
        doc.setdefault("samplers", []).append(sampler)
        doc.setdefault("textures", []).append(dict(source=len(doc["images"])-1, sampler=len(doc["samplers"])-1))
        doc["materials"].append(dict(material, pbrMetallicRoughness=dict(
            material["pbrMetallicRoughness"], baseColorTexture=dict(index=len(doc["textures"])-1))))
        data = {name: source.read(index) for name, index in original["attributes"].items()}
        rotation = euler(*angles)
        index, = [i for i, node in enumerate(doc["nodes"]) if node.get("name")==bone]
        joint = skin["joints"].index(index)
        matrix = bind[joint]
        local = (data["POSITION"]-np.array(grip))*scale @ rotation.T + shift
        data["POSITION"] = local @ matrix[:3,:3].T + matrix[:3,3]
        normal = data["NORMAL"] @ rotation.T @ np.linalg.inv(matrix[:3,:3])
        data["NORMAL"] = normal/np.linalg.norm(normal, axis=1, keepdims=True)
        count = len(normal)
        data["JOINTS_0"] = np.tile((joint,0,0,0), (count,1))
        data["WEIGHTS_0"] = np.tile((1,0,0,0), (count,1))
        pieces.append((data,source.read(original["indices"]).ravel(),len(doc["materials"])-1))
    atlas_material, regions = texture_atlas(model)
    offset = 0
    indices = []
    for data, corners, material in pieces:
        origin, span = regions[material]
        uv = data["TEXCOORD_0"]
        assert np.min(uv) >= -.000001 and np.max(uv) <= 1.000001
        data["TEXCOORD_0"] = origin + uv*span
        indices.append(corners+offset)
        offset += len(data["POSITION"])
    attributes = {}
    for name in body:
        values = np.vstack([data[name] for data, _, _ in pieces])
        component = 5123 if name=="JOINTS_0" else 5126
        attributes[name] = model.acc(values, f"VEC{values.shape[1]}", component)
    indices = model.acc(np.concatenate(indices), "SCALAR", 5123 if offset<=65536 else 5125)
    body_mesh["primitives"] = [dict(material=atlas_material, attributes=attributes, indices=indices)]
    model.save(HERE / f"{asset}.equipped.glb")
    print(asset, "mounted", ", ".join(spec[1] for spec in equipment))


if __name__ == "__main__":
    pack("SOL-001")
    pack("WPN-002", lambda name: name != "saber_scabbard")
    for asset in ("WPN-003", "WPN-004", "WPN-005", "WPN-007", "BAT-001", "BAT-002",
                  "BAT-004", "BAT-005", "BAT-006"):
        pack(asset)
    pack("BAT-003", lambda name: name.startswith("army_"))
    spear = ("HandR","WPN-003",1,(0,1.40,0),(-58,0,0),(.065,0,-.085))
    saber = ("HandR","WPN-002",1,(0,.21,0),(-59,0,-10),(.035,0,-.085))
    shield = ("HandL","WPN-007",1,(0,.425,.072),(0,-12,0),(-.075,0,-.085))
    bow = ("HandL","WPN-004",1,(0,1.006,0),(-32,-70,8),(-.075,0,-.085))
    equip("SOL-002", (spear,))
    equip("SOL-003", (saber,shield))
    equip("ENM-001", (saber,))
    equip("ENM-002", (bow,))
    equip("ENM-004", (saber,))
