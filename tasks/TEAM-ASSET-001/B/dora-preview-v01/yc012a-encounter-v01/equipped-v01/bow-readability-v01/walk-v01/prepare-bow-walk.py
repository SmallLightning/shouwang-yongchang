"""Stage the existing YC-012A scene and add the pinned v04 GLB and bow tracks."""
import copy
import hashlib
import json
from pathlib import Path
import runpy
import shutil
import sys

BASE=Path("tasks/TEAM-ASSET-001/B/dora-preview-v01/yc012a-encounter-v01/equipped-v01")
ATTACH=Path("asset_records/models/3D-VMD-008_v01/runtime-attachment-v01")
ACTOR=Path("tasks/TEAM-ASSET-001/B/dora-preview-v01/walk-contact-v01/forward-travel-v04/candidates/3D-SOL-001/moving-contact.glb")


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def main(repo,out):
    runpy.run_path(str(repo/BASE/"prepare-equipped-encounter.py"))["main"](repo,out)
    src=repo/ACTOR
    actor=out/"models/3D-SOL-001-walk-v04.glb"
    shutil.copyfile(src,actor)
    view=out/"matched_view.lua"
    source=view.read_text(encoding="utf-8")
    assert source.count('"models/3D-SOL-001.glb"')==1
    tracked=out/"walk_view.lua"
    tracked.write_text(source.replace('"models/3D-SOL-001.glb"','"models/3D-SOL-001-walk-v04.glb"'),encoding="utf-8")
    params=json.loads((repo/BASE/"bow-readability-v01/SWEEP.json").read_bytes())["candidates"]
    rig=runpy.run_path(str(repo/ATTACH/"equipment-follow/build-equipment-follow.py"))
    action=rig["write_track"]
    action.__globals__["RATE"]=240
    data={}
    for name in ("C0","C1","C4"):
        config=copy.deepcopy(rig["PROPS"]["bow"])
        config["angle"]=params[name]["angle_yxz"]
        action.__globals__["PROPS"]={"bow":config}
        track=out/(name+"_TRACK.lua")
        channels=action(actor,track)
        data[name]={"angle":config["angle"],"sha256":sha(track),"channels":channels}
    (out/"WALK_INPUTS.json").write_text(json.dumps({"actor_source":ACTOR.as_posix(),"actor_sha256":sha(actor),
         "prior_views_sha256":sha(view),"walk_view_sha256":sha(tracked),"bow_sha256":sha(out/"models/bow.glb"),
         "track_hz":240,"variants":data},indent=2)+"\n",encoding="utf-8")


if __name__=="__main__":
    main(*map(Path,sys.argv[1:]))
