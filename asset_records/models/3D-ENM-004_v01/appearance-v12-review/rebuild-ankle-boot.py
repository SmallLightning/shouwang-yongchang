
from copy import deepcopy
import base64
import io
import json
from pathlib import Path
import sys
import uuid

from PIL import Image

src,dst=map(Path,sys.argv[1:])
m=json.loads(src.read_bytes())
parts={e["name"]:e for e in m["elements"]}
owners={}
def expose(nodes,parent=None):
    for n in nodes:
        if isinstance(n,str):
            owners[n]=parent
        else:
            expose(n["children"],n)
expose(m["outliner"])
texture=m["textures"][0]
atlas=Image.open(io.BytesIO(base64.b64decode(texture["source"].split(",")[1]))).convert("RGBA")
directions=("north","east","south","west","up","down")
tone={"trouser":(59,55,51),"fold":(66,60,55),"sleeve gray":(132,118,109),"edge gray":(152,137,126),"binding":(83,73,66),"boot":(55,47,44),"toe":(68,56,51),"heel":(46,40,39),"sole":(45,38,37)}
faces_used=0
assert not any(max(f["uv"][::2])>=143 and 20<=min(f["uv"][1::2])<105 for e in m["elements"] for f in e["faces"].values())
def colors(cube,role):
    global faces_used
    for face,value in zip(directions,(1,.84,.84,.95,1.08,.75)):
        x=143+(faces_used%14)*8
        y=20+8*(faces_used//14)
        faces_used+=1
        assert y+7<105
        for v in range(8):
            for u in range(8):
                variation=3 if v==1 and 2<=u<=5 else -3 if v==6 else 0
                pixel=tuple(min(255,max(0,round(k*value)+variation)) for k in tone[role])
                atlas.putpixel((x+u,y+v),(*pixel,255))
        cube["faces"][face]["uv"]=[x+1,y+1,x+7,y+7]

def setbox(c,lo,hi,rot=(0,0,0),pivot=None,role=None):
    assert all(x<y for x,y in zip(lo,hi)),c["name"]
    c.update({"from":list(lo),"to":list(hi),"rotation":list(rot),
              "origin":pivot or [(x+y)/2 for x,y in zip(lo,hi)]})
    if role:
        colors(c,role)
def add(seed,name):
    src=parts[seed]
    dst=deepcopy(src)
    dst.update(name=name,uuid=str(uuid.uuid5(uuid.NAMESPACE_URL,"yongchang/enm004/v12/"+name)))
    m["elements"].append(dst)
    owners[src["uuid"]]["children"].append(dst["uuid"])
    parts[name]=dst
    return dst

groups={g["uuid"]:g["name"] for g in m["groups"]}
for part in m["elements"]:
    parent=groups[owners[part["uuid"]]["uuid"]]
    if "~long_coat~" in parent and part["from"][1]<5.35:
        part["from"][1]=round(part["from"][1]+1.37,5)
for name,delta in (("inner long plain hanging strip",1.81),("outer short overlapping strip",1.58)):
    parts[name]["from"][1]+=delta

def sym(name,s,label,x0,x1,y0,y1,z0,z1,role,rot=(0,0,0)):
    a,b=sorted((s*x0,s*x1))
    setbox(parts[f"{name} {label}"],[a,y0,z0],[b,y1,z1],rot,role=role)

for side,label in ((-1,"L"),(1,"R")):
    sym("shin front rolled cloth",side,label,.759,3.403,4.13,5.97,-1.62,1.493,"trouser")
    sym("ankle band",side,label,.913,3.203,2.88,4.08,-1.497,1.402,"fold")
    a,b=sorted((side*.832,side*3.318))
    setbox(add(f"shin front rolled cloth {label}",f"gathered trouser fold {label}"),
           [a,3.704,-1.575],[b,4.392,1.418],role="trouser")
    sym("two tone trouser end",side,label,.82,3.22,2.50,3.48,-1.667,1.529,"sleeve gray")
    sym("dark binding at boot",side,label,.89,3.12,2.25,2.75,-1.522,1.402,"binding")
    a,b=sorted((side*.788,side*3.268))
    setbox(add(f"two tone trouser end {label}",f"folded gray top welt {label}"),
           [a,3.245,-1.804],[b,3.575,1.653],role="edge gray")
    sym("boot vamp",side,label,.874,3.11,.43,2.402,-1.687,1.244,"boot")
    sym("toe expansion",side,label,.773,3.23,.46,1.372,-2.881,-.416,"toe")
    sym("toe band",side,label,.918,3.115,1.105,1.589,-2.089,-1.236,"boot",[12,0,0])
    sym("stepped block heel",side,label,.954,3.041,.386,1.51,.879,1.39,"heel")
    colors(parts[f"thick rough sole {label}"],"sole")

for side in ("L","R"):
    rolled=parts[f"shin front rolled cloth {side}"]
    rolled["to"][1]-=.36
    rolled["to"][2]-=.41
    parts[f"gathered trouser fold {side}"]["to"][2]-=.35
for name in ("rear L main panel","rear L fold 1","rear L fold 2","rear L fold 3","rear tapered robe side L"):
    for key in ("from","to","origin"):
        parts[name][key][2]+=.14

buf=io.BytesIO()
atlas.save(buf,format="PNG",optimize=True)
texture["source"]="data:image/png;base64,"+base64.b64encode(buf.getvalue()).decode("ascii")
dst.write_text(json.dumps(m,ensure_ascii=False,separators=(",",":")),encoding="utf-8")
