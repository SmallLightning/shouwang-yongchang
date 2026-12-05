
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
tone={"pants":(60,54,51),"gather":(69,61,55),"wrap":(157,140,126),"wrap edge":(171,152,137),"boot":(56,48,44),"toe":(66,55,49),"toe shadow":(52,43,39),"sole":(45,39,35)}
faces_used=0
assert not any(max(f["uv"][::2])>=143 and 108<=min(f["uv"][1::2])<225 for e in m["elements"] for f in e["faces"].values())
def colors(cube,role):
    global faces_used
    for face,value in zip(directions,(1,.84,.84,.95,1.08,.75)):
        x=143+(faces_used%14)*8
        y=108+8*(faces_used//14)
        faces_used+=1
        assert y+7<225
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
    dst.update(name=name,uuid=str(uuid.uuid5(uuid.NAMESPACE_URL,"yongchang/enm004/v13/"+name)))
    m["elements"].append(dst)
    owners[src["uuid"]]["children"].append(dst["uuid"])
    parts[name]=dst
    return dst


def shaped(cube,s,x0,x1,y0,y1,z0,z1,role,rot=(0,0,0),pivot=None):
    a,b=sorted((x0*s,x1*s))
    setbox(cube,[a,y0,z0],[b,y1,z1],rot,pivot,role)

for side,label in ((-1,"L"),(1,"R")):
    def part(name):
        return parts[f"{name} {label}"]
    def extra(parent,name):
        return add(f"{parent} {label}",f"{name} {label}")
    shaped(part("shin front rolled cloth"),side,.755,3.469,4.447,5.61,-1.63,1.043,"pants")
    shaped(part("gathered trouser fold"),side,.961,3.159,3.65,4.33,-1.501,1.047,"gather")
    shaped(extra("shin front rolled cloth","rounded lower trouser flare"),side,.827,3.37,4.06,4.717,
           -1.575,1.021,"pants")
    shaped(part("two tone trouser end"),side,.79,3.247,2.56,3.51,-1.69,1.548,"wrap")
    shaped(part("folded gray top welt"),side,.817,3.224,3.308,3.63,-1.789,1.637,"wrap edge")

    shaped(part("thick rough sole"),side,.733,3.257,.125,.467,-2.28,1.085,"sole")
    shaped(extra("thick rough sole","forefoot tread"),side,.89,3.088,0,.421,-2.971,.163,"sole")
    shaped(extra("thick rough sole","low heel tread"),side,.918,3.091,0,.443,.743,1.479,"sole")
    shaped(part("toe expansion"),side,.812,3.19,.461,1.28,-2.536,-.46,"toe")
    shaped(extra("toe expansion","rounded toe centre"),side,1.008,2.992,.379,1.106,-2.933,-2.229,"toe")
    shaped(extra("toe expansion","angled inner toe shoulder"),side,.803,1.183,.438,1.173,-2.72,-2.244,"boot",
           [0,side*17,0],[side*1.013,.786,-2.498])
    shaped(extra("toe expansion","angled outer toe shoulder"),side,2.821,3.23,.446,1.17,-2.682,-2.247,"toe shadow",
           [0,-side*15,0],[side*3.01,.80,-2.47])
    shaped(part("toe band"),side,.941,3.052,1.104,1.589,-2.210,-1.119,"boot",
           [13,0,0],[side*1.98,1.31,-1.61])
    shaped(part("stepped block heel"),side,.972,3.018,.397,1.571,.902,1.439,"toe shadow",
           [-9,0,0],[side*1.99,.87,1.12])

buf=io.BytesIO()
atlas.save(buf,format="PNG",optimize=True)
texture["source"]="data:image/png;base64,"+base64.b64encode(buf.getvalue()).decode("ascii")
dst.write_text(json.dumps(m,ensure_ascii=False,separators=(",",":")),encoding="utf-8")
