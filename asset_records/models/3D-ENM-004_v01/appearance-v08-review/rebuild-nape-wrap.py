
from copy import deepcopy
import base64
import io
import json
import math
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
tone={"cloth":(77,66,74),"cloth_fold":(64,54,60),"edge":(96,82,91),
      "hair":(63,44,38),"hair_tip":(72,50,42),"rim":(210,155,114),"ear_shadow":(152,101,75)}
faces_used=0
assert max(max(f["uv"][1::2]) for e in m["elements"] for f in e["faces"].values())<842
def colors(cube,role):
    global faces_used
    for face,value in zip(directions,(1,.84,.84,.95,1.08,.75)):
        x=8+(faces_used%30)*8
        y=844+8*(faces_used//30)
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
    dst.update(name=name,uuid=str(uuid.uuid5(uuid.NAMESPACE_URL,"yongchang/enm004/v08/"+name)))
    m["elements"].append(dst)
    owners[src["uuid"]]["children"].append(dst["uuid"])
    parts[name]=dst
    return dst
def flank(side,a,b):
    return sorted((side*a,side*b))
def span(c,start,end,width,thickness,role):
    dx,dy,dz=(b-a for a,b in zip(start,end))
    length=math.sqrt(dx*dx+dy*dy+dz*dz)
    pitch=-math.degrees(math.asin(dz/length))
    yaw=math.degrees(math.atan2(dx,-dy))
    x,y,z=start
    setbox(c,[x-width/2,y-length-.09,z-thickness/2],
           [x+width/2,y+.07,z+thickness/2],[pitch,0,yaw],list(start),role)

for side,label,word in ((-1,"L","left"),(1,"R","right")):
    h=parts[f"temple hair {label}"]
    h["from"][1]=27.62
    h["from"][2]=.27
    h["to"][2]=1.98
    a,b=flank(side,1.97,2.23)
    setbox(add(h["name"],f"stepped sideburn {label}"),[a,27.20,-1.058],[b,28.93,-.65],
           [11,0,-side*5],[side*2.04,28.29,-.79],"hair")
    a,b=flank(side,2.02,2.27)
    setbox(add(h["name"],f"rear ear hair tuft {label}"),[a,26.89,.25],[b,28.01,.88],
           [9,0,side*4],[side*2.08,27.72,.62],"hair_tip")
    a,b=flank(side,2.165,2.36)
    setbox(parts[f"ear stepped rim {label}"],[a,26.78,-.36],[b,27.56,.22],role="rim")
    a,b=flank(side,2.25,2.488)
    setbox(add(f"ear stepped rim {label}",f"ear concha {label}"),[a,27.00,-.234],[b,27.31,.049],role="ear_shadow")
    a,b=flank(side,2.195,2.409)
    setbox(add(f"ear stepped rim {label}",f"tapered lower ear rim {label}"),[a,26.65,-.287],[b,26.999,.114],
           [-10,0,0],[side*2.29,26.82,-.047],"rim")
    parts[f"side band {word}"]["rotation"] = [5.8 if side<0 else 6.3,0,0]

right_strap=add("cloth band across nape","rear right strap descending to knot")
setbox(parts["cloth band across nape"],[-2.055,28.98,2.57],[.11,29.56,3.07],[0,0,-16],
       [0,28.96,2.83],"cloth")
setbox(right_strap,[-.12,29.00,2.56],[2.057,29.60,3.091],[0,0,16],[0,28.98,2.85],"cloth")
setbox(parts["rear cloth knot"],[-.397,28.59,2.91],[.416,29.43,3.49],[0,0,32],[0,29.0,3.26],"cloth_fold")
setbox(add("rear cloth knot","rolled cloth knot oval"),[-.322,28.674,3.22],[.341,29.315,3.76],
       [0,0,-14],[.015,28.99,3.50],"edge")
setbox(add("rear cloth knot","cloth knot crown crease"),[-.23,29.04,3.53],[.238,29.34,3.81],
       [0,0,-7],[0,29.19,3.63],"edge")
left=((-.175,28.71,3.31),(-.47,27.75,3.742),(-.56,26.05,4.12))
right=((.183,28.68,3.325),(.485,27.87,3.981),(.53,26.31,4.565))
for label,word,points,widths in (("L","left",left,(.56,.59)),("R","right",right,(.52,.55))):
    a,b,c=points
    span(parts[f"rear {word} ribbon"],a,b,widths[0],.50,"cloth")
    span(parts[f"folded hanging headband end {label}"],b,c,widths[1],.48,
         "cloth_fold" if label=="L" else "edge")

buf=io.BytesIO()
atlas.save(buf,format="PNG",optimize=True)
texture["source"]="data:image/png;base64,"+base64.b64encode(buf.getvalue()).decode("ascii")
assert len({e["uuid"] for e in m["elements"]})==len(m["elements"])
dst.write_text(json.dumps(m,ensure_ascii=False,separators=(",",":")),encoding="utf-8")
