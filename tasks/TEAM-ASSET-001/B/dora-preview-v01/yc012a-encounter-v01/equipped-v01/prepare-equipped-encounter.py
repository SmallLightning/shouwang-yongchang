"""Stage the same YC-012A map and fit the published props to existing R1 geometry."""
import copy
import hashlib
from itertools import combinations
import json
from pathlib import Path
import runpy
import sys
import subprocess

import numpy as np

ROOT = "asset_records/models/3D-VMD-008_v01/runtime-attachment-v01"
ANCESTOR = "tasks/TEAM-ASSET-001/B/dora-preview-v01/yc012a-encounter-v01"


def sha(data):
    return hashlib.sha256(data).hexdigest()


def lua_value(values):
    return "{" + ",".join(format(value, ".14g") for value in values) + "}"


def main(repo, output):
    scene = runpy.run_path(str(repo/ANCESTOR/"prepare-encounter.py"))
    scene["stage"](repo, output)
    actors = runpy.run_path(str(repo/"asset_records/models/3D-ENM-004_v01/appearance-v14-review/fit-coat-motion.py"))
    check = runpy.run_path(str(repo/ROOT/"equipped-walk-v04/check-equipped-crossings.py"))
    check["positive_control"]()
    spears = runpy.run_path(str(repo/ROOT/"spear-shield-follow/build-spear-shield-follow.py"))
    helper = spears["fixture"]
    setup = [("bow", helper.PROPS["bow"]), ("spear", spears["CASES"]["spear"][1]),
             ("shield", spears["CASES"]["shield"][1])]
    metadata = {}
    lua = ["return {"]
    for idx, (name, spec) in enumerate(setup, 1):
        role = f"3D-SOL-00{idx}"
        data = subprocess.check_output(
            ["git","-C",str(repo),"cat-file","blob",scene["ART"]+":asset_records/models/"+spec["source"]])
        raw = output/f"{name}-source.glb"
        raw.write_bytes(data)
        isolated = output/f"models/{name}.glb"
        helper.isolate_prop(raw, isolated, spec["groups"], spec["asset_pivot"])
        source = output/f"models/{role}.glb"
        actor = actors["Model"](source)
        world = actor.world({},0)
        bone = world[actor.ids[spec["bone"]]]
        chain = helper.chain_for(actor.doc, spec["bone"])
        samples = helper.sample_chain(actor.nodes, chain, {}, 0)
        q = (0,0,0,1)
        for _,rot in samples:
            q = helper.product(rot,q)
        position = helper.point_world(samples,spec["offset"])
        grip_q=helper.product(q,helper.rotation_yxz(*spec["angle"]))
        skin = check["skinned_triangles"](actor)
        body = check["pose_triangles"](skin,world)
        pts,labels = check["prop_geometry"](helper.fixture,actors["accessor"],isolated)
        rotate = actors["quaternion_matrix"](grip_q)
        expected = [list(np.asarray(p)@rotate.T*spec["scale"]+np.asarray(position)) for p in spec["check_points"]]
        assert np.max(np.abs(np.asarray(position)-(bone[:3,3]+bone[:3,:3]@np.asarray(spec["offset"]))))<1e-8
        common = {
            **copy.deepcopy(spec), "role": role, "original_sha256": sha(data),
            "isolated_sha256": sha(isolated.read_bytes()), "actor_sha256": sha(source.read_bytes()),
            "mesh_pose": {"position": list(position), "rotation": list(grip_q), "expected": expected},
        }
        flat = body.reshape(-1,3)
        scale=.7/(float(flat[:,1].max())-float(flat[:,1].min()))
        foot_offset=-float(flat[:,1].min())*scale
        offsets=[np.asarray([(k-2)*.33,foot_offset,(k%2)*.18]) for k in (1,2,3)]
        render_axes=np.array([-1,1,-1])
        bodies=[body*render_axes*scale+offset for offset in offsets]
        yaw_history={}
        for delta in (0,-5,5,-10,10,-15,15,-20,20,-25,25,-30,30,-40,40,-50,50,-60,60,-90,90):
            # A trial rotates only at each actor's existing candidate grip.
            grip=helper.product(q,helper.rotation_yxz(spec["angle"][0]+delta,*spec["angle"][1:]))
            r=actors["quaternion_matrix"](grip)
            current=pts@r.T*spec["scale"]+np.array(position)
            props=[current*render_axes*scale+offset for offset in offsets]
            self_pairs,_=check["overlaps"](body,current)
            named={(str(skin[-1][i]),str(labels[j])) for i,j in self_pairs}
            bad=named-{check["GRIPS"][name]}
            neighbors={}
            for i in range(3):
                for j in range(3):
                    if i==j: continue
                    pair,_=check["overlaps"](props[i],bodies[j])
                    if len(pair): neighbors[f"{i+1}->{j+1}"]=int(len(pair))
            gear_pairs={}
            for i,j in combinations(range(3),2):
                pair,_=check["overlaps"](props[i],props[j])
                if len(pair): gear_pairs[f"{i+1}<->{j+1}"]=int(len(pair))
            yaw_history[str(delta)]={"hand_grip_crosses":list(check["GRIPS"][name]) in [list(z) for z in named],
                                     "own_other_crosses":[list(x) for x in sorted(bad)], "neighbor_crosses":neighbors,
                                     "gear_crosses":gear_pairs}
        common["scale_07H"]=scale
        common["yaw_exploration"]=yaw_history
        common["trial_pose"]="GLB default"
        metadata[name]=common
        def lua_entry(deg):
            fit_q=helper.product(q,helper.rotation_yxz(spec["angle"][0]+deg,*spec["angle"][1:]))
            fit_r=actors["quaternion_matrix"](fit_q)
            refs=[list(np.asarray(p)@fit_r.T*spec["scale"]+np.asarray(position)) for p in spec["check_points"]]
            return '{{name="{}",location={},rotation={},scale={:.15g},points={{{}}},expected={{{}}}}}'.format(
                name,lua_value(position),lua_value(fit_q),spec["scale"],
                ",".join(lua_value(x) for x in spec["check_points"]),",".join(lua_value(x) for x in refs))
        choose=next(int(deg) for deg, result in yaw_history.items()
                    if result["hand_grip_crosses"] and not (result["own_other_crosses"]
                        or result["neighbor_crosses"] or result["gear_crosses"]))
        common["trial_yaw_delta_degrees"]=choose
        lua.append("{initial="+lua_entry(0)+",fitted="+lua_entry(choose)+"},")
    lua.append("}")
    (output/"GEAR_CONFIG.lua").write_text("\n".join(lua)+"\n",encoding="UTF-8")
    (output/"GEAR.json").write_text(json.dumps(metadata,ensure_ascii=False,indent=2)+"\n",encoding="UTF-8")
    for name,item in metadata.items():
        print(name, item["yaw_exploration"]["0"],
              "nearest valid positive grip",next((d for d,v in item["yaw_exploration"].items()
                 if v["hand_grip_crosses"] and not (v["own_other_crosses"] or v["neighbor_crosses"] or v["gear_crosses"])),None))


if __name__ == "__main__":
    main(*map(Path,sys.argv[1:]))
