"""Build editable and runtime candidates for a vertical-only R1 Walk correction."""
import argparse
import copy
import hashlib
import importlib.util
import json
from pathlib import Path
import subprocess
from uuid import NAMESPACE_URL, uuid5

import numpy as np

HEAD = "5094230a73f653a0e32413176f2a62206837d970"
ASSETS = "asset_records/models"
AUTHOR_RATE = 120
VERIFY_RATE = 479


def load(path):
    spec=importlib.util.spec_from_file_location(path.stem,path)
    module=importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def blob(repo, path):
    return subprocess.check_output(["git","-C",str(repo),"cat-file","blob",f"{HEAD}:{path}"])


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def save(path, obj):
    path.write_text(json.dumps(obj,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")


def metrics(record):
    return {"lowest_sole_y":min(record["deepest_sample"][1:]),
            "maximum_lower_sole_y":min(record["max_of_lower_sole_sample"][1:])}


def check_tree(doc, curves):
    nodes=doc["nodes"]
    parents={child:i for i,node in enumerate(nodes) for child in node.get("children",[])}
    hip,=(i for i,n in enumerate(nodes) if n.get("name")=="Hips")
    root,= (i for i,n in enumerate(nodes) if n.get("name")=="Root")
    assert parents[hip]==root and root not in parents and root not in curves and hip not in curves
    assert {"matrix","rotation","scale"}.isdisjoint(nodes[root])
    assert {"matrix","rotation","scale"}.isdisjoint(nodes[hip])
    for i in doc["skins"][0]["joints"]:
        if i==root:
            continue
        while i!=hip and i in parents:
            i=parents[i]
        assert i==hip
    return hip


def add_glb_track(glb_io, doc, binary, hip, times, offsets, output):
    upgraded=copy.deepcopy(doc)
    data=bytearray(binary)
    start=upgraded["nodes"][hip]["translation"]
    rows=[(start[0],start[1]+float(y),start[2]) for y in offsets]
    input_id=glb_io.append_accessor(upgraded,data,[(float(t),) for t in times],"f","SCALAR",5126,with_bounds=True)
    output_id=glb_io.append_accessor(upgraded,data,rows,"f","VEC3",5126)
    walk=next(clip for clip in upgraded["animations"] if clip["name"]=="Walk")
    walk["channels"].append({"sampler":len(walk["samplers"]),"target":{"node":hip,"path":"translation"}})
    walk["samplers"].append({"input":input_id,"output":output_id,"interpolation":"LINEAR"})
    glb_io.write_glb(upgraded,data,output)


def compare_glb(analysis, original_doc, original_binary, hip, candidate):
    new_doc,new_data=analysis.glb(candidate)
    assert new_data[:len(original_binary)]==original_binary
    walk=next(clip for clip in new_doc["animations"] if clip["name"]=="Walk")
    added=walk["channels"].pop()
    sampler=walk["samplers"].pop()
    assert added["target"]=={"node":hip,"path":"translation"}
    assert sampler["input"]==len(original_doc["accessors"])
    assert sampler["output"]==len(original_doc["accessors"])+1
    assert sampler["interpolation"]=="LINEAR"
    assert added["sampler"]==len(walk["samplers"])
    del new_doc["bufferViews"][len(original_doc["bufferViews"]):]
    del new_doc["accessors"][len(original_doc["accessors"]):]
    new_doc["buffers"][0]["byteLength"]=original_doc["buffers"][0]["byteLength"]
    assert new_doc==original_doc


def add_editor_track(original_bytes, role, times, offsets, output):
    source=json.loads(original_bytes)
    edited=copy.deepcopy(source)
    hip,=(group for group in edited["groups"] if group["name"]=="Hips")
    walk=next(clip for clip in edited["animations"] if clip["name"]=="Walk")
    assert walk["loop"]=="loop" and walk["length"]==1 and hip["uuid"] not in walk["animators"]
    keys=[{"channel":"position","uuid":str(uuid5(NAMESPACE_URL,f"yongchang/{role}/Walk-grounding/hips/{i}")),
           "data_points":[{"x":"0","y":repr(float(y)*16),"z":"0"}],
           "time":float(t),"interpolation":"linear"}
          for i,(t,y) in enumerate(zip(times,offsets))]
    walk["animators"][hip["uuid"]]={"name":"Hips","type":"bone","keyframes":keys}
    with output.open("x",encoding="utf-8") as file:
        json.dump(edited,file,ensure_ascii=False,separators=(",",":"))
    snapshot=json.loads(output.read_bytes())
    edited_track=next(clip for clip in snapshot["animations"] if clip["name"]=="Walk")["animators"].pop(hip["uuid"])
    assert snapshot==source
    assert np.array_equal(np.array([float(k["data_points"][0]["y"])/16 for k in edited_track["keyframes"]]),offsets)


def main(repo, output):
    output.mkdir(parents=True,exist_ok=False)
    measure=load(repo/"tasks/TEAM-ASSET-001/B/dora-preview-v01/walk-contact-v01/measure-walk-contact.py")
    pack=load(repo/ASSETS/"3D-VMD-008_v01/runtime-attachment-v01/sidecar-follow/build-follow-fixture.py")
    rows={}
    for role in measure.ACTORS:
        pair=output/role
        pair.mkdir()
        model=f"{ASSETS}/{role}_v01/assembly"
        original=pair/"original.glb"
        candidate=pair/"grounded.glb"
        editor=pair/"model.bbmodel"
        original.write_bytes(blob(repo,f"{model}/character.glb"))
        editor_input=blob(repo,f"{model}/model.bbmodel")
        doc, binary=measure.glb(original)
        hips=check_tree(doc,measure.walk_track(doc,binary))
        measure.RATE=AUTHOR_RATE
        samples=np.asarray(measure.audit(original)["samples"])
        times=samples[:,0]
        offsets=-samples[:,1:].min(axis=1)/measure.SCALE
        assert abs(offsets[0]-offsets[-1])<1e-6
        offsets[-1]=offsets[0]
        add_glb_track(pack,doc,binary,hips,times,offsets,candidate)
        compare_glb(measure,doc,binary,hips,candidate)
        add_editor_track(editor_input,role,times,offsets,editor)
        measure.RATE=VERIFY_RATE
        baseline=measure.audit(original)
        result=measure.audit(candidate)
        # This tolerance is for the isolated conversion probe. Production acceptance is separate.
        assert max(map(abs,metrics(result).values()))<.00030,role
        rows[role]={"source_glb":f"{model}/character.glb","source_bbmodel":f"{model}/model.bbmodel",
                    "source_bbmodel_sha256":hashlib.sha256(editor_input).hexdigest(),
                    "baseline_sha256":sha(original),"runtime_candidate_sha256":sha(candidate),
                    "editor_candidate_sha256":sha(editor),"original_clip_count":len(doc["animations"]),
                    "bb_position_offset_range":[float(offsets.min()*16),float(offsets.max()*16)],
                    "before":metrics(baseline),"after":metrics(result),
                    "verify_samples":{"before":baseline["samples"],"after":result["samples"]}}
        print(role,metrics(baseline),metrics(result))
    save(output/"SUPPORT.json",{"published_head":HEAD,"author_hz":AUTHOR_RATE,"verification_hz":VERIFY_RATE,
                                "units":"Dora test scene","scene_scale":measure.SCALE,"actors":rows})


if __name__=="__main__":
    parser=argparse.ArgumentParser()
    parser.add_argument("repo",type=Path)
    parser.add_argument("output",type=Path)
    args=parser.parse_args()
    main(args.repo,args.output)
