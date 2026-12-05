"""Stage the exact pinned encounter with the local v10 spearman as a controlled substitution."""
import hashlib
import json
from itertools import combinations
from pathlib import Path
import runpy
import shutil
import sys

import numpy as np

ANC = Path("tasks/TEAM-ASSET-001/B/dora-preview-v01/yc012a-encounter-v01")
MODELS = Path("asset_records/models")
ATTACH = MODELS/"3D-VMD-008_v01/runtime-attachment-v01"
NEW = MODELS/"3D-SOL-002_v10/assembly/character.glb"

def sha(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()

def main(repo, stage, evidence):
    setup = runpy.run_path(str(repo/ANC/"equipped-v01/prepare-equipped-encounter.py"))
    setup["main"](repo, stage)
    backup = stage/"models/3D-SOL-002.glb"
    candidate = stage/"models/3D-SOL-002-v10.glb"
    shutil.copyfile(repo/NEW, candidate)
    assert sha(candidate) == sha(repo/NEW)
    initial = stage/"matched_view.lua"
    code = initial.read_text(encoding="utf-8")
    assert code.count('"models/3D-SOL-002.glb"') == 1
    current = stage/"current_view.lua"
    current.write_text(code.replace('"models/3D-SOL-002.glb"','"models/3D-SOL-002-v10.glb"'),encoding="utf-8")
    for name in ("INPUTS.json","GEAR.json","GEAR_CONFIG.lua"):
        shutil.copyfile(stage/name,evidence/name)

    check = runpy.run_path(str(repo/ATTACH/"equipped-walk-v04/check-equipped-crossings.py"))
    check["positive_control"]()
    fit = runpy.run_path(str(repo/ATTACH/"spear-shield-follow/build-spear-shield-follow.py"))
    tools = runpy.run_path(str(repo/MODELS/"3D-ENM-004_v01/appearance-v14-review/fit-coat-motion.py"))
    mount = json.loads((stage/"GEAR.json").read_bytes())["spear"]
    assert mount["actor_sha256"] == sha(backup) and mount["trial_yaw_delta_degrees"] == 0
    part = stage/"models/spear.glb"
    assert mount["isolated_sha256"] == sha(part)
    pts,labels = check["prop_geometry"](fit["fixture"].fixture,tools["accessor"],part)
    position = np.array(mount["mesh_pose"]["position"])
    q = np.array(mount["mesh_pose"]["rotation"])
    prop = pts@tools["quaternion_matrix"](q).T*mount["scale"]+position
    result = {}
    for tag,p in (("BASE",backup),("V10",candidate)):
        actor = tools["Model"](p)
        pose = actor.world({},0)
        transform = pose[actor.ids[mount["bone"]]]
        np.testing.assert_allclose(transform[:3,3]+transform[:3,:3]@mount["offset"],position,atol=1e-8,rtol=0)
        skin = check["skinned_triangles"](actor)
        body = check["pose_triangles"](skin,pose)
        scale = .7/float(np.ptp(body[...,1]))
        offsets = [np.array([(k-2)*.33,-float(body[...,1].min())*scale,(k%2)*.18]) for k in (1,2,3)]
        render_axes = np.array([-1,1,-1])
        bodies = [body*render_axes*scale+offset for offset in offsets]
        props = [prop*render_axes*scale+offset for offset in offsets]
        own,_ = check["overlaps"](body,prop)
        named={(str(skin[-1][i]),str(labels[j])) for i,j in own}
        expected=check["GRIPS"]["spear"]
        extra=sorted(named-{expected})
        peer={f"{a+1}->{b+1}":len(check["overlaps"](props[a],bodies[b])[0])
              for a in range(3) for b in range(3) if a!=b}
        mutual={f"{a+1}<->{b+1}":len(check["overlaps"](props[a],props[b])[0])
                for a,b in combinations(range(3),2)}
        assert expected in named and not any((*peer.values(),*mutual.values())) and not extra,(tag,named,peer,mutual)
        result[tag]={"actor_sha256":sha(p),"scale":scale,"hand_grip_crosses":True,
                     "own_non_grip_crosses":extra,"peer_crosses":peer,"prop_crosses":mutual}
    out={"candidate":NEW.as_posix(),"camera_sha256":sha(stage/"camera.lua"),"spear_sha256":sha(part),
         "original_view_sha256":sha(initial),"v10_view_sha256":sha(current),"static_crossings":result}
    (evidence/"SETUP.json").write_text(json.dumps(out,indent=2)+"\n",encoding="utf-8")

if __name__=="__main__":
    main(*map(Path,sys.argv[1:]))
