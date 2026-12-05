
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
tone={"outer roll":(124,92,81),"outer fold":(113,83,73),"dark sleeve":(72,58,54),"inner linen":(146,133,119),"inner fold":(103,94,85),"side face":(103,74,67),"side overlap":(113,80,71)}
faces_used=0
assert max(max(f["uv"][1::2]) for e in m["elements"] for f in e["faces"].values())<992
def colors(cube,role):
    global faces_used
    for face,value in zip(directions,(1,.84,.84,.95,1.08,.75)):
        x=8+(faces_used%30)*8
        y=992+8*(faces_used//30)
        faces_used+=1
        assert y+7<1024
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
    dst.update(name=name,uuid=str(uuid.uuid5(uuid.NAMESPACE_URL,"yongchang/enm004/v11/"+name)))
    m["elements"].append(dst)
    owners[src["uuid"]]["children"].append(dst["uuid"])
    parts[name]=dst
    return dst

def coords(s,x0,x1,y0,y1,z0,z1):
    a,b=sorted((s*x0,s*x1))
    return [a,y0,z0],[b,y1,z1]

for side,label in ((-1,"L"),(1,"R")):
    pivot=[side*4.77,17.87,-.18]
    sleeve=[
        ("deep overlapping cuff",3.17,6.27,15.02,16.52,-1.97,1.695,"outer roll",-7,pivot),
        ("brown wrist layer",3.66,5.948,14.53,15.28,-1.71,1.472,"dark sleeve",-3,[side*4.82,15.02,-.10]),
        ("layered cool cuff",3.81,5.91,13.96,14.816,-1.555,1.325,"inner linen",-4,[side*4.87,14.49,-.10]),
        ("deep lower cuff",4.025,5.74,13.88,14.25,-1.43,1.199,"inner fold",-4,[side*4.87,14.37,-.10]),
    ]
    for name,x0,x1,y0,y1,z0,z1,role,angle,origin in sleeve:
        lo,hi=coords(side,x0,x1,y0,y1,z0,z1)
        setbox(parts[f"{name} {label}"],lo,hi,[0,0,side*angle],origin,role)
    lo,hi=coords(side,3.27,6.098,16.19,16.84,-1.82,1.587)
    setbox(add(f"deep overlapping cuff {label}",f"outer cuff cloth return {label}"),lo,hi,
           [0,0,-side*7],pivot,"outer fold")
    # Front and rear outer leaves overlap in the centre of the hip-side profile.
    # Independent top pivots let both pieces flare from waist to hem.
    old=parts[f"side long cloth {label}"]
    lo,hi=coords(side,3.775,4.155,4.375,14.685,-.89,2.06)
    setbox(old,lo,hi,[-4.0,0,side*4.5],[side*3.87,14.48,.68],"side face")
    lo,hi=coords(side,3.642,4.005,4.505,14.596,-2.11,.981)
    setbox(add(old["name"],f"front half continuous side flare {label}"),lo,hi,
           [4.1,0,side*4.5],[side*3.62,14.49,-.66],"side overlap")
    # Move the matching visible fold planes with their front/rear fabric envelope.
    for name,angle in (("front",3.45),("rear",-3.45)):
        for row in (f"{name} {label} main panel", f"{name} {label} fold 1",
                    f"{name} {label} fold 2",f"{name} {label} fold 3",
                    f"{name} tapered robe side {label}"):
            parts[row]["rotation"][0]=angle

for name in ("rear R main panel","rear R fold 1","rear R fold 2","rear R fold 3",
             "rear tapered robe side R","overlapping rear split lining"):
    for field in ("from","to","origin"):
        parts[name][field][2]+=.14

buf=io.BytesIO()
atlas.save(buf,format="PNG",optimize=True)
texture["source"]="data:image/png;base64,"+base64.b64encode(buf.getvalue()).decode("ascii")
dst.write_text(json.dumps(m,ensure_ascii=False,separators=(",",":")),encoding="utf-8")
