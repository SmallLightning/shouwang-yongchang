
import json
from pathlib import Path
import sys
import numpy as np

def matrix(rot):
    x,y,z=np.deg2rad(rot)
    cx,cy,cz=np.cos([x,y,z]);sx,sy,sz=np.sin([x,y,z])
    return (np.array([[cz,-sz,0],[sz,cz,0],[0,0,1]]) @
            np.array([[cy,0,sy],[0,1,0],[-sy,0,cy]]) @
            np.array([[1,0,0],[0,cx,-sx],[0,sx,cx]]))

def box(c):
    matrix_ = matrix(c.get("rotation",[0,0,0]))
    lo,hi,o = (np.array(c[key],float) for key in ("from","to","origin"))
    return (o + matrix_@((lo+hi)/2-o),matrix_,(hi-lo)/2+c.get("inflate",0))

def intersection(a,b):
    p,u,h=box(a)
    q,v,k=box(b)
    candidates=list(u.T)+list(v.T)+[np.cross(x,y) for x in u.T for y in v.T]
    axes=np.array([x/np.linalg.norm(x) for x in candidates if np.linalg.norm(x)>1e-7])
    return float((np.abs(axes@u)@h + np.abs(axes@v)@k - np.abs(axes@(q-p))).min())

before,after,output=map(Path,sys.argv[1:])
a,b=(json.loads(f.read_bytes()) for f in (before,after))
assert a["groups"]==b["groups"] and a["animations"]==b["animations"]
names={e["name"]:e for e in b["elements"]}
groups={g["uuid"]:g["name"] for g in b["groups"]}
owners={}
def visit(nodes,route=()):
    for node in nodes:
        if isinstance(node,str):
            owners[node]=route
        else:
            visit(node["children"],route+(groups[node["uuid"]],))
visit(b["outliner"])
prev={e["uuid"]:e for e in a["elements"]}
latest={e["uuid"]:e for e in b["elements"]}
assert prev.keys()<=latest.keys()
changed=[e for uid,e in latest.items() if e!=prev.get(uid)]
assert all(owners[e["uuid"]][-1].startswith(("enm004_head~","enm004_headband~")) for e in changed)
uv=[tuple(f["uv"]) for e in changed for f in e["faces"].values() if min(f["uv"][1::2])>=844]
assert len(uv)==114 and len(set(uv))==114 and all(0<=r[0]<r[2]<256 and 0<=r[1]<r[3]<1024 for r in uv)
edges = [("cloth band across nape","rear cloth knot"),
         ("rear right strap descending to knot","rear cloth knot"),
         ("rear cloth knot","rear left ribbon"),
         ("rear cloth knot","rear right ribbon"),
         ("rear left ribbon","folded hanging headband end L"),
         ("rear right ribbon","folded hanging headband end R")]
checks=[]
for left,right in edges:
    x,y=names[left],names[right]
    depth=intersection(x,y)
    assert depth>.015,(left,right,depth)
    assert all("HairRoot" in owners[e["uuid"]] for e in (x,y))
    checks.append(dict(parts=[left,right],min_projected_overlap=round(depth,5)))
record=dict(source_changed_cubes=len(changed),new_face_uvs=len(uv),named_contacts=checks,
            unit="Blockbench unit",source_bone="HairRoot",method="oriented box separating-axis test")
output.write_text(json.dumps(record,indent=2)+"\n",encoding="utf8",newline="\n")
print(json.dumps(record))
