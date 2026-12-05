
import json
from copy import deepcopy
from pathlib import Path
import sys
import uuid
source,target=map(Path,sys.argv[1:])
m=json.loads(source.read_bytes())
gs={g["uuid"]:g["name"] for g in m["groups"]}
owners={}
def walk(nodes,parent=None):
    for n in nodes:
        if isinstance(n,str):
            owners[n]=parent
        else:
            walk(n["children"],n)
walk(m["outliner"])
cubes={g["name"]:g for g in m["elements"]}
def transform(cube,scale,center=(0,0,0),move=(0,0,0)):
    for k in ("from","to","origin"):
        cube[k]=[round(c+(p-c)*a+t,5) for p,c,a,t in zip(cube[k],center,scale,move)]
def make(source,name,lo,hi,pivot,turn):
    n=deepcopy(source)
    n.update({"name":name,"uuid":str(uuid.uuid5(uuid.NAMESPACE_URL,"yongchang/enm004/v05/"+name)),
              "from":lo,"to":hi,"origin":pivot,"rotation":turn})
    m["elements"].append(n)
    owners[source["uuid"]]["children"].append(n["uuid"])

for c in m["elements"][:]:
    name=c["name"]
    group=gs[owners[c["uuid"]]["uuid"]]
    if group.startswith(("enm004_head~","enm004_headband~")):
        transform(c,(.88,.86,.96),(0,25.16,0))
        if "lower cheek" in name or "chin block" in name:
            transform(c,(.92,1,1))
        if name=="nose":
            c["from"][2]-=.15
        continue
    if name=="neck":
        transform(c,(.87,1,.92))
    if name.startswith("ash inner stand collar"):
        c["to"][1]+=.34
        c["to"][2]+=.21
for side,label,word in ((-1,"L","left"),(1,"R","right")):
    for stem,z in (("upper short sleeve",6),("sleeve side fold",9),("sloped ochre top",18),
                   ("sleeve folded edge",5),("bridging shoulder cloth",13)):
        c=cubes[f"{stem} {label}"]
        c["rotation"]=[0,0,side*z]
        if stem=="sloped ochre top":
            c["from"][1]-=.16
            c["to"][1]+=.15
        if stem=="sleeve folded edge":
            c["from"][1]-=.24
    drape=cubes[f"shoulder join {word}"]
    drape["rotation"]=[0,0,side*12]
    drape["to"][1]+=.33
    c=cubes[f"brown wrist layer {label}"]
    transform(c,(1.15,1.06,1.12),(side*4.9,15.25,-.1))
    c=cubes[f"wide folded front {label}"]
    transform(c,(1.09,1.02,1.08),(side*4.9,16.65,0))
    tail=cubes[f"rear {word} ribbon"]
    px,py,pz=tail["origin"]
    tail["from"][1]=round(py-1.60,5)
    tail["from"][2]=round(pz-.13,5)
    tail["to"][2]=round(pz+.33,5)
    tail["rotation"]=[-29,0,-side*10]
    # The upper wrap angles rearward. The lower end falls almost vertically.
    x=side*.77
    y=py-1.22
    z=pz+.70
    drop=1.37 if side>0 else 1.55
    make(tail,f"folded hanging headband end {label}",[x-.25,y-drop,z-.08],[x+.25,y+.27,z+.35],
        [x,y,z],[-4,0,-side*4])
assert len({c["uuid"] for c in m["elements"]})==len(m["elements"])
target.write_text(json.dumps(m,ensure_ascii=False,separators=(",",":")),encoding="utf-8")
