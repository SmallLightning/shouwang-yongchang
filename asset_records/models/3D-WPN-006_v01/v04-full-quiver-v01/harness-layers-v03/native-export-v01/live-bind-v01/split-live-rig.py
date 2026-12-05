"""Split the verified native export into a stable actor and independently visible fittings."""
from copy import deepcopy
import hashlib
import json
from pathlib import Path
import runpy
import shutil
import sys

RIG=Path("asset_records/models/3D-VMD-008_v01/runtime-attachment-v01/equipment-follow/build-equipment-follow.py")
CLIPS=("Idle","RaiseHand","BendKnee","TurnHead","Walk","CrossArms","DeepBend")
RATE=240
BONES=("Chest","HandL")
CONTROLS=((0,0,0),(.11,.02,-.04),(0,.12,-.05))
ARROWS=tuple(f"arrow_slot_{i}" for i in range(1,6))

def sha(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()

def create(repo,source,out):
    helper=runpy.run_path(str(repo/RIG))
    facade=helper["fixture"]
    original,raw=facade.read_glb(source)
    assert not original.get("skins")
    nodes=original["nodes"]
    parent={i:j for j,n in enumerate(nodes) for i in n.get("children",[])}
    names={n["name"]:i for i,n in enumerate(nodes)}
    clips={a["name"]:a for a in original["animations"]}
    assert set(clips)==set(CLIPS)
    c4=names["C4 bow"]
    quiver=names["Five-arrow quiver"]
    assert parent[c4]==names["HandL"] and parent[quiver]==names["Chest"]

    def descendants(i):
        return {i}.union(*(descendants(j) for j in nodes[i].get("children",[])))

    def write(file_name,keep,roots,animated):
        indexed={old:i for i,old in enumerate(sorted(keep))}
        result=deepcopy(original)
        n=[]
        for i in sorted(keep):
            row=deepcopy(nodes[i])
            if "children" in row:
                children=[indexed[c] for c in row["children"] if c in keep]
                if children:
                    row["children"]=children
                else:
                    del row["children"]
            n.append(row)
        result["nodes"]=n
        result["scenes"]=[{"nodes":[indexed[i] for i in roots],"name":file_name}]
        result["scene"]=0
        if animated:
            for a,b in zip(result["animations"],original["animations"]):
                assert len(a["channels"])==len(b["channels"])
                for channel in a["channels"]:
                    channel["target"]["node"]=indexed[channel["target"]["node"]]
        else:
            result.pop("animations",None)
        p=out/(file_name+".glb")
        facade.write_glb(result,raw,p)
        verified,data=facade.read_glb(p)
        assert data[:len(raw)]==raw
        for k in ("accessors","materials","images","meshes"):
            assert verified[k]==original[k],k
        return {"file":p.name,"sha256":sha(p),"nodes":len(n),
                "draw_nodes":[n["name"] for n in verified["nodes"] if "mesh" in n],
                "payload_unchanged":True}
    info={}
    all_ids=set(range(len(nodes)))
    scene_roots=original["scenes"][original.get("scene",0)]["nodes"]
    body_keep=all_ids-descendants(c4)-descendants(quiver)
    info["actor"]=write("live-actor",body_keep,scene_roots,True)
    info["bow"]=write("live-c4",descendants(c4),[c4],False)
    arrow_ids={names[k] for k in ARROWS}
    assert all(parent[i]==quiver for i in arrow_ids)
    info["bag"]=write("live-bag",descendants(quiver)-arrow_ids,[quiver],False)
    for i,n in enumerate(ARROWS,1):
        info[n]=write(f"live-arrow-{i}",{quiver}|descendants(names[n]),[quiver],False)
    assert sorted(x for d in info.values() for x in d["draw_nodes"])==sorted(n["name"] for n in nodes if "mesh" in n)
    assert len(info["actor"]["draw_nodes"])==111
    reference=out/"reference-complete.glb"
    shutil.copyfile(source,reference)

    def emit(values):
        return "{"+",".join(f"{v:.10f}" for v in values)+"}"
    lines=[
        "return {rate="+str(RATE)+",",
        "controls={"+",".join(emit(a) for a in CONTROLS)+"},",
        "bones={"
    ]
    for bone in BONES:
        chain=helper["chain_for"](original,bone)
        lines.append(bone+"={")
        for clip in CLIPS:
            config=helper["channels"](original,raw,clips[clip],chain)
            lines.append(clip+"={")
            previous=None
            for i in range(RATE+1):
                t=i/RATE
                sampled=helper["sample_chain"](nodes,chain,config,t)
                origin=helper["point_world"](sampled,(0,0,0))
                q=(0,0,0,1)
                for _,rot in sampled:
                    q=helper["product"](rot,q)
                if previous is not None and facade.dot(previous,q)<0:
                    q=tuple(-x for x in q)
                previous=q
                lines.append(emit((*origin,*q))+",")
            lines.append("},")
        lines.append("},")
    lines+=["},","}"]
    track=out/"live-tracks.lua"
    track.write_text("\n".join(lines)+"\n",encoding="UTF-8")
    provenance={"native_reference_sha256":sha(source),"frames_per_second":RATE,"clips":CLIPS,
                "bone_tracks":BONES,"parts":info,"tracks_sha256":sha(track),
                "bind_method":"GLB descendants of Chest and HandL retain their native local transforms."}
    (out/"PARTS_PROVENANCE.json").write_text(json.dumps(provenance,indent=2)+"\n",encoding="UTF-8")
    print("Static draw nodes",[(name,len(row["draw_nodes"])) for name,row in info.items()])

if __name__=="__main__":
    create(*map(Path,sys.argv[1:]))
