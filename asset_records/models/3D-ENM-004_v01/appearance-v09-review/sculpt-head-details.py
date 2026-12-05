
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
tone={"cloth":(77,66,74),"cloth_fold":(64,54,60),"edge":(96,82,91),
      "hair":(63,44,38),"hair_tip":(76,55,46),"hair_glint":(84,60,50),"rim":(210,155,114),"ear_shadow":(152,101,75)}
faces_used=0
assert max(max(f["uv"][1::2]) for e in m["elements"] for f in e["faces"].values())<900
def colors(cube,role):
    global faces_used
    for face,value in zip(directions,(1,.84,.84,.95,1.08,.75)):
        x=8+(faces_used%30)*8
        y=904+8*(faces_used//30)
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
    dst.update(name=name,uuid=str(uuid.uuid5(uuid.NAMESPACE_URL,"yongchang/enm004/v09/"+name)))
    m["elements"].append(dst)
    owners[src["uuid"]]["children"].append(dst["uuid"])
    parts[name]=dst
    return dst
def flank(side,a,b):
    return sorted((side*a,side*b))
setbox(parts["rolled cloth knot oval"],[-.247,28.655,3.33],[.251,29.305,4.01],
       [-5,0,-8],[.018,28.99,3.65],"edge")
setbox(parts["cloth knot crown crease"],[-.237,29.225,3.44],[.259,29.427,3.836],
       [-7,0,6],[.01,29.31,3.67],"cloth")
setbox(add("rear cloth knot","left cloth knot bevel"),[-.49,28.729,3.29],[-.18,29.256,3.846],
       [0,-18,-12],[-.257,28.99,3.57],"cloth")
setbox(add("rear cloth knot","right cloth knot bevel"),[.179,28.746,3.33],[.485,29.234,3.856],
       [0,17,11],[.257,28.99,3.55],"cloth_fold")
setbox(add("rear cloth knot","knotted cloth lower fold"),[-.255,28.51,3.352],[.278,28.751,3.854],
       [5,0,-5],[.009,28.64,3.62],"cloth_fold")

for side,label,word in ((-1,"L","left"),(1,"R","right")):
    a,b=flank(side,2.235,2.416)
    setbox(parts[f"ear stepped rim {label}"],[a,26.862,-.352],[b,27.508,.175],
           [8,0,side*5],[side*2.28,27.21,-.08],"rim")
    a,b=flank(side,2.387,2.54)
    setbox(parts[f"ear concha {label}"],[a,27.043,-.172],[b,27.324,.04],
           [-23,0,-side*4],[side*2.46,27.20,-.09],"ear_shadow")
    a,b=flank(side,2.303,2.58)
    setbox(add(f"ear stepped rim {label}",f"forward helix step {label}"),
           [a,27.029,-.431],[b,27.411,-.263],[-16,0,side*11],
           [side*2.39,27.29,-.34],"rim")
    a,b=flank(side,2.32,2.549)
    setbox(add(f"ear stepped rim {label}",f"curved upper ear helix {label}"),
           [a,27.382,-.257],[b,27.573,.135],[15,0,side*9],
           [side*2.395,27.46,-.05],"rim")
    a,b=flank(side,1.995,2.23)
    sideburn=parts[f"stepped sideburn {label}"]
    sideburn["from"][1]=27.50
    sideburn["from"][2]=-.989 if side<0 else -.973

for name,lo,hi,rotation,role in (
    ("rear crown ridge left lower",[-1.72,29.65,2.54],[-.66,30.51,2.99],[3,-5,3],"hair_tip"),
    ("rear crown ridge middle",[-.58,29.62,2.62],[.49,30.66,3.10],[0,0,-4],"hair_glint"),
    ("rear crown ridge right lower",[.6,29.71,2.53],[1.571,30.56,2.994],[4,6,-1],"hair_tip"),
    ("crown rise left",[-1.57,30.58,1.78],[-.535,31.18,2.39],[-3,0,-4],"hair_glint"),
    ("crown rise middle",[-.53,30.735,1.64],[.44,31.49,2.33],[-5,3,1],"hair_tip"),
    ("crown rise right",[.479,30.44,1.68],[1.43,31.23,2.37],[-4,5,-3],"hair"),
    ("short nape texture left",[-1.405,27.41,2.39],[-.61,28.64,2.897],[-6,0,4],"hair_tip"),
    ("short nape texture right",[.54,27.46,2.41],[1.32,28.63,2.916],[-5,4,-3],"hair"),
):
    setbox(add("rear crown mass",name),lo,hi,rotation,role=role)


# Five abutting cloth cross-sections give the rear knot a stepped round outline.
for name,width,y0,y1,z1 in (
    ("cloth knot crown crease",.28,29.270,29.458,3.87),
    ("left cloth knot bevel",.421,29.08,29.270,3.977),
    ("rolled cloth knot oval",.478,28.86,29.08,4.091),
    ("right cloth knot bevel",.403,28.65,28.86,3.965),
    ("knotted cloth lower fold",.241,28.48,28.65,3.852),
):
    # Keep the already-authored face UVs while changing only these section bounds.
    setbox(parts[name],[-width,y0,3.34],[width,y1,z1])

for side,label in ((-1,"L"),(1,"R")):
    for name,start,end in (
        ("ear stepped rim",2.12,2.39),("ear concha",2.29,2.45),
        ("forward helix step",2.13,2.428),("curved upper ear helix",2.135,2.425)):
        c=parts[f"{name} {label}"]
        c["from"][0],c["to"][0]=flank(side,start,end)
        c["origin"][0]=side*.5*(start+end)


buf=io.BytesIO()
atlas.save(buf,format="PNG",optimize=True)
texture["source"]="data:image/png;base64,"+base64.b64encode(buf.getvalue()).decode("ascii")
assert len({e["uuid"] for e in m["elements"]})==len(m["elements"])
dst.write_text(json.dumps(m,ensure_ascii=False,separators=(",",":")),encoding="utf-8")
