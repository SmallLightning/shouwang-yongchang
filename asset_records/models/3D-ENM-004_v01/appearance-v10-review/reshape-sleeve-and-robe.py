
import base64
import io
import json
from pathlib import Path
import sys

from PIL import Image

src,dst=map(Path,sys.argv[1:])
m=json.loads(src.read_bytes())
parts={e["name"]:e for e in m["elements"]}
texture=m["textures"][0]
atlas=Image.open(io.BytesIO(base64.b64decode(texture["source"].split(",")[1]))).convert("RGBA")
directions=("north","east","south","west","up","down")
tone={"body":(107,79,71),"fold":(116,86,77),"warm cuff":(122,91,82),
      "inner cuff":(133,123,113),"dark cuff":(70,62,58),"collar":(145,130,113),"collar shadow":(120,107,98)}
faces_used=0
assert max(max(f["uv"][1::2]) for e in m["elements"] for f in e["faces"].values())<949
def colors(cube,role):
    global faces_used
    for face,value in zip(directions,(1,.84,.84,.95,1.08,.75)):
        x=8+(faces_used%30)*8
        y=952+8*(faces_used//30)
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

def side_box(name,side,x0,x1,y0,y1,z0,z1,role,spin=0,pivot=None):
    xa,xb=sorted((side*x0,side*x1))
    setbox(parts[name],[xa,y0,z0],[xb,y1,z1],[0,0,side*spin],pivot,role)

for side,label in ((-1,"L"),(1,"R")):
    pivot=[side*4.75,17.9,-.20]
    side_box(f"forearm volume {label}",side,3.49,5.92,14.95,19.04,-1.585,1.31,"body",-2,pivot)
    side_box(f"wide folded front {label}",side,3.38,5.96,15.87,18.38,-1.745,1.435,"fold",-2,pivot)
    side_box(f"sleeve folded edge {label}",side,3.51,5.815,17.96,19.54,-1.95,1.69,
             "body",-3,[side*4.15,19.55,0])
    colors(parts[f"upper short sleeve {label}"],"body")
    colors(parts[f"sleeve side fold {label}"],"fold")
    side_box(f"deep overlapping cuff {label}",side,3.26,6.18,15.13,16.43,-1.925,1.615,"warm cuff",-2,pivot)
    side_box(f"brown wrist layer {label}",side,3.77,5.84,14.47,15.34,-1.696,1.451,"dark cuff",0)
    side_box(f"layered cool cuff {label}",side,3.89,5.80,14.03,14.64,-1.493,1.251,"inner cuff")
    side_box(f"deep lower cuff {label}",side,4.015,5.71,13.91,14.14,-1.385,1.154,"dark cuff")
    for face,angle in (("front",2.6),("rear",-2.4)):
        for name in [f"{face} {label} main panel",
                     f"{face} {label} fold 1",f"{face} {label} fold 2",
                     f"{face} {label} fold 3",f"{face} tapered robe side {label}"]:
            c=parts[name]
            c["rotation"][0]=angle
    side_panel=parts[f"side long cloth {label}"]
    side_panel["from"][2]-=.18
    side_panel["to"][2]+=.17

colors(parts["long ash lapel"],"collar")
colors(parts["short ash inner lapel"],"collar shadow")

buf=io.BytesIO()
atlas.save(buf,format="PNG",optimize=True)
texture["source"]="data:image/png;base64,"+base64.b64encode(buf.getvalue()).decode("ascii")
dst.write_text(json.dumps(m,ensure_ascii=False,separators=(",",":")),encoding="utf-8")
