"""Build directional bounds for the opaque tree geometry already rendered in V6."""
import argparse
import json
from pathlib import Path
import re

import numpy as np

from bake_tree_collision import bounds, placed_tree_ranges
from build_curtain_masonry import surface
from pack_shore_stones import components as face_components

GAME = Path(__file__).resolve().parents[2]
AXES = np.array((
    (1,0,0),(0,1,0),(0,0,1),
    (1,1,0),(1,-1,0),(1,0,1),(1,0,-1),(0,1,1),(0,1,-1),
    (1,1,1),(1,1,-1),(1,-1,1),(1,-1,-1),
))
EXTRA_PATTERN = re.compile(
    r'\["id"\]="(canopy-tree|willow-tree)",\["path"\]="([^"]+)",'
    r'\["pos"\]=\{([^}]+)\},\["yaw"\]=(-?[\d.]+),'
    r'\["scale"\]=([\d.]+),\["zone"\]="village"'
)


def components(path):
    model = surface.GLB(path)
    node, = model.d["nodes"]
    assert not {"matrix","translation","rotation","scale"} & node.keys()
    for primitive in model.d["meshes"][node["mesh"]]["primitives"]:
        vertices = model.read(primitive["attributes"]["POSITION"])
        triangles = (model.read(primitive["indices"]).reshape(-1,3)
                     if "indices" in primitive else np.arange(len(vertices)).reshape(-1,3))
        welded, weld = np.unique(np.round(vertices,5), axis=0, return_inverse=True)
        triangles = weld[triangles]
        adjacency = [set() for _ in welded]
        for triangle in triangles:
            for v in triangle:
                adjacency[v].update(triangle)
        remaining = set(range(len(welded)))
        while remaining:
            root = min(remaining)
            remaining.remove(root)
            region, todo = [root], [root]
            while todo:
                for i in sorted(adjacency[todo.pop()]):
                    if i in remaining:
                        remaining.remove(i)
                        todo.append(i)
                        region.append(i)
            yield welded[region].astype(np.float64)


def indexed_components(points, faces):
    IDs=face_components(points,faces)
    return [np.unique(points[faces[IDs==i]].reshape(-1,3),axis=0).astype(np.float64) for i in np.unique(IDs)]


def batched(paths=None):
    if paths is None:
        paths = sorted((GAME/"quality_models").glob("trees-*.glb"))
    for path in paths:
        ranges=placed_tree_ranges(path)
        if ranges:
            model=surface.GLB(path)
            primitive,=model.d["meshes"][0]["primitives"]
            points=model.read(primitive["attributes"]["POSITION"])
            faces=model.read(primitive["indices"]).reshape(-1,3)
            count=0
            for row in ranges:
                assert row["first"]==count and row["count"]>0
                selected=faces[count:count+row["count"]]
                # Normalize to this tree before partitioning; other trees can share the batch.
                used,local=np.unique(selected,return_inverse=True)
                yield path.stem,indexed_components(points[used],local.reshape(-1,3))
                count+=row["count"]
            assert count==len(faces)
            continue
        trunks = np.array([(x,z) for x,z,_,_ in bounds(path)])
        trees = [[] for _ in trunks]
        for part in components(path):
            assert len(part) in (12,14,45),(path,len(part))
            position = part[:,[0,2]].mean(0)
            nearest = np.argmin(np.linalg.norm(trunks-position,axis=1))
            trees[nearest].append(part)
        assert all(len(parts)==11 for parts in trees),(path, list(map(len,trees)))
        yield from ((path.stem, parts) for parts in trees)


def extras(overrides=None):
    data = (GAME/"V6SceneData.lua").read_text(encoding="utf-8")
    entries = EXTRA_PATTERN.findall(data)
    assert len(entries)==3,entries
    for name,path,position,yaw,scale in entries:
        position = np.array([float(x) for x in position.split(",")])
        angle = np.deg2rad(float(yaw))
        c,s = np.cos(angle),np.sin(angle)
        rot = np.array(((c,0,-s),(0,1,0),(s,0,c)))
        model = (overrides or {}).get(path, GAME/path)
        parts = [part@rot*float(scale)+position for part in components(model)]
        assert (20 <= len(parts) <= 26 or len(parts) == 81) if name == "canopy-tree" else 60 <= len(parts) <= 140, (name, len(parts))
        yield name,parts


def limits(points,directions=AXES):
    proj = points@directions.T
    spans = np.column_stack((proj.min(0),proj.max(0)))
    # Round outwards so the quantized bounds still contain the source mesh.
    spans[:,0] = np.floor(spans[:,0]*1e5)/1e5
    spans[:,1] = np.ceil(spans[:,1]*1e5)/1e5
    assert np.all(proj.min(0)>=spans[:,0]-1e-10) and np.all(proj.max(0)<=spans[:,1]+1e-10)
    return "{"+",".join(f"{x:.5f}" for x in spans.ravel())+"}"


def write(output, base, scattered):
    assert base
    out=output
    out.mkdir(parents=True,exist_ok=True)
    lines=["-- Derived from the opaque tree meshes by authoring/scene-r04/bake_canopy_camera.py.",
           "-- Each tree and each opaque component expose lower/upper bounds along the declared axes.",
           "return {axes={"]
    lines.extend(" {"+",".join(str(x) for x in axis)+"}," for axis in AXES)
    lines.append("},trees={")
    details=[]
    for name,parts in base+scattered:
        points=np.concatenate(parts)
        lines.append(" {"+limits(points,AXES[:3])+",{")
        lines.extend("  "+limits(part)+"," for part in parts)
        lines.append(" }},")
        details.append(dict(asset=name,components=len(parts),minimum=points.min(0).tolist(),
                            maximum=points.max(0).tolist()))
    lines.append("}}")
    (out/"CanopyCameraData.lua").write_text("\n".join(lines)+"\n",encoding="utf-8")
    (out.parent/"canopy-audit.json").write_text(json.dumps({
        "trees":len(details),"batched_trees":len(base),"placed_trees":len(scattered),
        "components":sum(x["components"] for x in details),"axes":len(AXES),"bounds":details,
    },indent=2),encoding="utf-8")


def main():
    parse=argparse.ArgumentParser(description=__doc__)
    parse.add_argument("--output",type=Path,required=True)
    args=parse.parse_args()
    write(args.output,list(batched()),list(extras()))


if __name__=="__main__":
    main()
