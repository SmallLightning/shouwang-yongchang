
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
assert all(a[k]==b[k] for k in ("groups","animations","outliner"))
groups={g["uuid"]:g["name"] for g in b["groups"]}
owners={}
def visit(nodes,parent=None):
    for node in nodes:
        if isinstance(node,str):
            owners[node]=parent
        else:
            visit(node["children"],groups[node["uuid"]])
visit(b["outliner"])
prior={e["uuid"]:e for e in a["elements"]}
revised={e["uuid"]:e for e in b["elements"]}
assert prior.keys()==revised.keys()
delta=[e for uid,e in revised.items() if e!=prior[uid]]
assert all(owners[e["uuid"]].startswith("enm004_outfit~") for e in delta)
tiles=[tuple(f["uv"]) for e in delta for f in e["faces"].values() if min(f["uv"][1::2])>=952]
assert len(tiles)==120 and len(set(tiles))==120
assert all(0<=x1<x2<256 and 0<=y1<y2<1024 for x1,y1,x2,y2 in tiles)
parts={e["name"]:e for e in b["elements"]}
layer_pairs=[("deep overlapping cuff","brown wrist layer"),("brown wrist layer","layered cool cuff"),
             ("layered cool cuff","deep lower cuff"),("deep overlapping cuff","forearm volume")]
checks={}
for side in "LR":
    checks[side]=[{"parts":[left,right],"min_projected_overlap":round(intersection(parts[left+" "+side],parts[right+" "+side]),5)}
                  for left,right in layer_pairs]
    assert all(pair["min_projected_overlap"]>=0.1 for pair in checks[side])
report={"changed_cubes":len(delta),"new_uv_tiles":len(tiles),"cuff_layer_contacts":checks,
        "unit":"Blockbench unit","method":"oriented-box separating axis test on rest pose with matching deeper sleeve layer"}
output.write_text(json.dumps(report,indent=2)+chr(10),encoding="utf8",newline=chr(10))
print(len(delta),len(tiles),len(layer_pairs)*2)