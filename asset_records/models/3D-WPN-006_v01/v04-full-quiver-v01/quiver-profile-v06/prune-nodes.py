"""Remove named display objects without changing the remaining native export."""
from pathlib import Path
import copy,runpy,sys

def prune(repo,source,out,targets):
    pack=runpy.run_path(str(repo/"asset_records/models/3D-VMD-008_v01/runtime-attachment-v01/equipment-follow/build-equipment-follow.py"))["fixture"]
    g,buf=pack.read_glb(source)
    assert not g.get("skins")
    names={n["name"]:i for i,n in enumerate(g["nodes"])}
    def descend(i):
        return {i}.union(*(descend(n) for n in g["nodes"][i].get("children",[])))
    removed=set().union(*(descend(names[x]) for x in targets))
    keep=[i for i in range(len(g["nodes"])) if i not in removed]
    remap={i:k for k,i in enumerate(keep)}
    d=copy.deepcopy(g)
    d["nodes"]=[d["nodes"][i] for i in keep]
    for node in d["nodes"]:
        child=[remap[i] for i in node.get("children",[]) if i in remap]
        node.pop("children",None)
        if child:
            node["children"]=child
    for scene in d["scenes"]:
        scene["nodes"]=[remap[i] for i in scene["nodes"] if i in remap]
    for clip in d.get("animations",[]):
        for c in clip["channels"]:
            c["target"]["node"]=remap[c["target"]["node"]]
    pack.write_glb(d,buf,out)
    print(out.name,[g["nodes"][i]["name"] for i in sorted(removed)],flush=True)
if __name__=="__main__":
    a,b,c,*names=sys.argv[1:]
    prune(Path(a),Path(b),Path(c),names)
