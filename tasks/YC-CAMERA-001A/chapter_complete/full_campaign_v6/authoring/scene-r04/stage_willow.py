"""Stage the dock willow and replace its fitted camera volumes only."""
import argparse
import json
from pathlib import Path
import shutil

import numpy as np

from bake_canopy_camera import AXES, GAME, extras, limits, surface

MODEL = Path("scene_new/95-willow-tree-color.glb")
CAMERA = Path("CanopyCameraData.lua")


def camera_entry(parts):
    return (" {" + limits(np.concatenate(parts),AXES[:3]) + ",{\n"
            + "".join("  " + limits(part) + ",\n" for part in parts) + " }},\n")


def describe(path):
    model = surface.GLB(path)
    mesh, = model.d["meshes"]
    primitive, = mesh["primitives"]
    return {"triangles":model.d["accessors"][primitive["indices"]]["count"]//3,
            "draw_batches":len(mesh["primitives"]),"textures":len(model.d["textures"]),"bytes":path.stat().st_size}


def main(review):
    library = review/MODEL.name
    source = review.parent/"candidate-assets"
    old = list(extras())
    next_all = list(extras({MODEL.as_posix():library}))
    assert [label for label,_ in old]==[label for label,_ in next_all]
    assert all(camera_entry(before)==camera_entry(after) for (_,before),(_,after) in zip(old[:-1],next_all[:-1]))
    name,points = next_all[-1]
    assert name=="willow-tree"
    before,after = camera_entry(old[-1][1]),camera_entry(points)
    running=(GAME/CAMERA).read_text(encoding="utf8")
    assert running.count(before)==1,"Could not uniquely match existing willow camera bounds"
    new=running.replace(before,after,1)
    assert new.replace(after,before,1)==running
    (source/MODEL.parent).mkdir(parents=True,exist_ok=True)
    shutil.move(library,source/MODEL)
    (source/CAMERA).write_text(new,encoding="utf8")
    mesh=surface.GLB(source/MODEL)
    geom=mesh.d["meshes"][0]["primitives"][0]
    assert "NORMAL" in geom["attributes"] and "TANGENT" in geom["attributes"]
    p=np.vstack(points)
    assert p[:,1].min()<-.025 and 2.5<p[:,1].max()<2.8
    # Closed four-sided fronds have four or five sampled rings plus two cap centres.
    foliage=[q for q in points if len(q) in (18,22)]
    assert len(foliage)==110
    report={"anchor":[45.03,0,57.55],"scale":.98,"world_min":p.min(0).tolist(),"world_max":p.max(0).tolist(),
            "minimum_foliage_height":float(min(q[:,1].min() for q in foliage)),
            "camera":{"old_parts":len(old[-1][1]),"new_parts":len(points),"other_camera_data_unchanged":True},
            "baseline":describe(GAME/MODEL),"candidate":describe(source/MODEL)}
    (review.parent/"willow-fit.json").write_text(json.dumps(report,indent=2)+"\n",encoding="utf8")
    print(json.dumps(report,ensure_ascii=False))


if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("work",type=Path)
    main(parser.parse_args().work)
