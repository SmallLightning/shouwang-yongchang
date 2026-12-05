"""Create local Dora state variants by pruning named native Blockbench GLB nodes."""
from pathlib import Path
import copy
import hashlib
import json
import runpy
import sys

RIG=Path("asset_records/models/3D-VMD-008_v01/runtime-attachment-v01/equipment-follow/build-equipment-follow.py")
ARROWS=tuple(f"arrow_slot_{i}" for i in range(1,6))

def build(repo,source,out):
    api=runpy.run_path(str(repo/RIG))["fixture"]
    g,blob=api.read_glb(source)
    names={n["name"]:i for i,n in enumerate(g["nodes"]) if "name" in n}
    assert not g.get("skins") and all(k in names for k in (*ARROWS,"C4 bow","quiver_body","linen_harness"))
    assert sum(n.get("name")=="C4 bow" for n in g["nodes"])==1

    def subtree(i):
        return {i}.union(*(subtree(j) for j in g["nodes"][i].get("children",[])))

    def prune(output_name,targets):
        keep=set(range(len(g["nodes"]))).difference(*(subtree(names[label]) for label in targets))
        remap={old:i for i,old in enumerate(sorted(keep))}
        reduced=copy.deepcopy(g)
        nodes=[]
        for old in sorted(keep):
            node=copy.deepcopy(g["nodes"][old])
            if "children" in node:
                node["children"]=[remap[i] for i in node["children"] if i in keep]
                if not node["children"]:
                    del node["children"]
            nodes.append(node)
        reduced["nodes"]=nodes
        for scene in reduced["scenes"]:
            scene["nodes"]=[remap[i] for i in scene["nodes"] if i in keep]
        for a,base in zip(reduced["animations"],g["animations"]):
            assert a["samplers"]==base["samplers"]
            kept=[c for c in a["channels"] if c["target"]["node"] in keep]
            assert len(kept)==len(base["channels"]),a["name"]
            for channel in kept:
                channel["target"]["node"]=remap[channel["target"]["node"]]
        p=out/(output_name+".glb")
        api.write_glb(reduced,blob,p)
        actual,payload=api.read_glb(p)
        assert payload[:len(blob)]==blob
        assert actual["materials"]==g["materials"] and actual["images"]==g["images"]
        assert actual["accessors"]==g["accessors"] and actual["meshes"]==g["meshes"]
        return {"sha256":hashlib.sha256(p.read_bytes()).hexdigest(),"remaining_nodes":len(nodes),
                "removed":[g["nodes"][i]["name"] for i in sorted(set(range(len(g["nodes"])))-keep)],
                "clips_unchanged":[a["name"] for a in g["animations"]],"payload_unchanged":True}

    results={}
    for name,cut in (
        ("native-one-out",("arrow_slot_3",)),
        ("native-empty",ARROWS),
        ("native-worn",("C4 bow",)),
        ("native-worn-empty",("C4 bow",*ARROWS)),
    ):
        results[name]=prune(name,cut)
    (out/"STATE_VARIANTS.json").write_text(json.dumps(results,indent=2)+"\n",encoding="UTF-8")

if __name__=="__main__":
    build(*map(Path,sys.argv[1:]))
