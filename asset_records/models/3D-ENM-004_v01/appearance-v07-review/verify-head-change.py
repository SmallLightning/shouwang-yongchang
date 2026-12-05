import json,sys
from pathlib import Path
a,b=(json.loads(Path(p).read_bytes()) for p in sys.argv[1:])
assert a["groups"]==b["groups"] and a["animations"]==b["animations"]
groups={g["uuid"]:g["name"] for g in b["groups"]}
owners={}
def walk(nodes,parent=None):
    for n in nodes:
        if isinstance(n,str):
            owners[n]=parent
        else:
            walk(n["children"],groups[n["uuid"]])
walk(b["outliner"])
old={e["uuid"]:e for e in a["elements"]}
new={e["uuid"]:e for e in b["elements"]}
assert old.keys()<=new.keys()
diffs=[e for uuid,e in new.items() if e!=old.get(uuid)]
assert all(owners[e["uuid"]].startswith(("enm004_head~","enm004_headband~")) for e in diffs)
uv=[tuple(f["uv"]) for e in diffs for f in e["faces"].values() if min(f["uv"][1::2])>=760]
assert len(uv)==180 and len(set(uv))==180 and all(0<=r[0]<r[2]<256 and 0<=r[1]<r[3]<1024 for r in uv)
print(f"{len(diffs)} changed head and headband cubes, exactly {len(uv)} new unique in-bounds face UVs")