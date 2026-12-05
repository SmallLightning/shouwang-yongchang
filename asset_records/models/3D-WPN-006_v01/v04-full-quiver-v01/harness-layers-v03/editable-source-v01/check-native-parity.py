"""Check Blockbench's actual vertices, UVs and saved edit roundtrip against Dora inputs."""
import gzip
from itertools import product
import json
from pathlib import Path
import runpy
import sys

import numpy as np

ASSETS=Path("asset_records/models")
P=ASSETS/"3D-WPN-006_v01/v04-full-quiver-v01"
WALK=Path("tasks/TEAM-ASSET-001/B/dora-preview-v01/walk-contact-v01/forward-travel-v04/candidates/3D-SOL-001")
SCALE=16

def check(repo,fixture,native,out):
    h=runpy.run_path(str(repo/P/"check-full-quiver.py"))
    trial=h["Trial"](repo,fixture)
    project_path=out/"3D-SOL-001_v03_EDITABLE.bbmodel"
    project=json.loads(project_path.read_bytes())
    base=json.loads((repo/WALK/"model.bbmodel").read_bytes())
    assert len(base["groups"])==63 and base["groups"]==project["groups"][:63]
    assert base["animations"]==project["animations"]
    changed=[a["name"] for a,b in zip(base["elements"],project["elements"]) if a!=b]
    assert set(changed)=={"short linen collar","cross linen collar"}
    elements={e["name"]:e for e in project["elements"]}
    assert sum(e["type"]=="cube" for e in project["elements"])==111
    mesh=[m for m in project["elements"] if m["type"]=="mesh"]
    assert len(mesh)==10
    for child in mesh:
        for face in child["faces"].values():
            assert len(face["vertices"])==4
            assert set(face["vertices"])==set(face["uv"])
            assert set(face["vertices"]).issubset(child["vertices"])
            assert 0<=face["texture"]<len(project["textures"])
    saved=json.loads((native/"NATIVE_ROUNDTRIP.bbmodel").read_bytes())
    assert {m["uuid"] for m in saved["elements"]}=={m["uuid"] for m in project["elements"]}
    edit=json.loads((out/"BLOCKBENCH_EDIT_CHECK.json").read_bytes())
    assert edit["old"]==edit["undo"] and abs((edit["changed"]-edit["old"])-.08)<1e-9

    rig=trial.rig["fixture"]
    access=trial.fit["accessor"]
    src_a,buf_a=rig.read_glb(fixture/"actor-lapel.glb")
    attrs=src_a["meshes"][0]["primitives"][0]["attributes"]
    source_points=access(src_a,buf_a,attrs["POSITION"])
    source_uv=access(src_a,buf_a,attrs["TEXCOORD_0"])
    skin=trial.c["skinned_triangles"](trial.actor)
    pos_h=np.column_stack((source_points,np.ones(len(source_points))))
    source_ids={}
    for name in changed:
        el=elements[name]
        lo,hi,origin=(np.array(el[k]) for k in ("from","to","origin"))
        v=np.radians(el["rotation"][2])
        rot=np.array(((np.cos(v),-np.sin(v),0),(np.sin(v),np.cos(v),0),(0,0,1)))
        points=(np.array(list(product(*zip(lo,hi))))-origin)@rot.T+origin
        delta=np.linalg.norm(points[:,None]-source_points[None,:]*SCALE,axis=2)
        ids=np.flatnonzero(delta.min(axis=0)<2e-5)
        assert len(ids)==24
        source_ids[name]=ids

    files=("NATIVE_GEOMETRY.json","NATIVE_WALK.json","NATIVE_CROSSARMS.json","NATIVE_ROUNDTRIP_GEOMETRY.json")
    render={key:json.loads((native/key).read_bytes()) for key in files}
    expected_tex={e["name"]:(e["width"],e["height"]) for e in project["textures"]}
    assert len(expected_tex)==5
    result={}
    def measure(expected,uv,seen,name,count=None):
        points=np.array(seen["positions"])
        texcoords=np.array(seen["uv"]).reshape(-1,2)
        assert len(expected)==len(points)==len(texcoords),name
        if count is not None:
            assert len(seen["index"])==count,name
        distance=np.max(np.abs(expected[:,None]-points[None,:]),axis=-1)
        peak=float(max(distance.min(axis=0).max(),distance.min(axis=1).max()))
        assert peak<.00003,(name,peak)
        packed=uv*np.array((1,-1))+np.array((0,1))
        diff=np.max(np.abs(packed[:,None]-texcoords[None,:]),axis=-1)
        match=np.where(distance<.00003,diff,100)
        uv_peak=float(max(match.min(axis=0).max(),match.min(axis=1).max()))
        assert uv_peak<1e-6,(name,uv_peak)
        return {"vertices":len(points),"max_xyz_component_error_BB":peak,"max_uv_error":uv_peak}

    quiver_offset=np.array(json.loads((out.parent/"SHOULDER.json").read_bytes())["quiver_offset"])
    rest=trial.actor.world({},0)
    for file,clip,phase,bow in ((files[0],None,0,True),(files[1],"Walk",.5,True),
                                (files[2],"CrossArms",.23333375,False),(files[3],None,0,True)):
        active=render[file]
        points=active["positions"]
        assert {k:(w,h) for k,w,h in active["textures"]}==expected_tex
        assert len(active["animations"])==7
        world=trial.actor.world(trial.actor.curves(clip),phase) if clip else rest
        res={}
        # Only the collar has modified positions in the actor. Use its retained rigid skin transforms.
        for name,indices in source_ids.items():
            skin_doc=trial.actor.doc["skins"][0]
            slots=trial.actor.acc(trial.actor.doc["meshes"][0]["primitives"][0]["attributes"]["JOINTS_0"]).astype(int)
            assert len(set(slots[indices,0]))==1
            j=skin_doc["joints"][slots[indices[0],0]]
            loc=(np.linalg.inv(rest[j])@pos_h[indices].T).T
            moved=(world[j]@loc.T).T[:,:3]
            res[name]=measure(moved*SCALE,source_uv[indices],points[name],name,count=36)
        choices=[("shoulder-fit",trial.qslot),("quiver",trial.qslot)]
        if bow:
            choices.append(("bow",trial.bslot))
        for name,bone in choices:
            g,raw=rig.read_glb(fixture/(name+".glb"))
            for node in g["nodes"]:
                key=node["name"]
                pri=g["meshes"][node["mesh"]]["primitives"][0]
                p=access(g,raw,pri["attributes"]["POSITION"])+np.asarray(node.get("translation",(0,0,0)))
                uv=access(g,raw,pri["attributes"]["TEXCOORD_0"])
                if name=="shoulder-fit":
                    inv=np.linalg.inv(rest[bone])
                    p=p@inv[:3,:3].T+inv[:3,3]
                if name=="quiver":
                    p=p@trial.q_rot.T*trial.info["setup"]["scale"]+quiver_offset
                if name=="bow":
                    p=p@trial.bow_rot.T*trial.shaft_key["scale"]+np.asarray(trial.shaft_key["offset"])
                p=p@world[bone][:3,:3].T+world[bone][:3,3]
                assert points[key]["grandParent"]==("HandL" if name=="bow" else "Chest")
                count=len(access(g,raw,pri["indices"]))
                res[key]=measure(p*SCALE,uv,points[key],key,count=count)
        result[file]={"blockbench":active["version"],"clip":clip,"phase":phase,"bow_in_comparison":bow,
                      "elements":res,"max_xyz_component_error_BB":max(x["max_xyz_component_error_BB"] for x in res.values()),
                      "max_uv_error":max(x["max_uv_error"] for x in res.values())}
    parity={"candidate_sha256":h["sha"](project_path),"base_groups_kept":63,
            "animations_kept":[a["name"] for a in project["animations"]],
            "native_checks":result,"textures":expected_tex,"edit_check":edit}
    (out/"NATIVE_PARITY.json").write_text(json.dumps(parity,indent=2)+"\n",encoding="UTF-8")
    payload=json.dumps(render,separators=(",",":"),ensure_ascii=False).encode()
    (out/"NATIVE_CAPTURE.json.gz").write_bytes(gzip.compress(payload,mtime=0))
    print({k:(v["max_xyz_component_error_BB"],v["max_uv_error"]) for k,v in result.items()})

if __name__=="__main__":
    check(*map(Path,sys.argv[1:]))
