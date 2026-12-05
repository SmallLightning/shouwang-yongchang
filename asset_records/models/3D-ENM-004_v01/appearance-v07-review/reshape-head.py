
from copy import deepcopy
import base64
import io
import json
from pathlib import Path
import sys
import uuid
from PIL import Image

source, output = map(Path,sys.argv[1:])
model = json.loads(source.read_bytes())
elements = {item["name"]:item for item in model["elements"]}
parents = {}

def visit(nodes,parent=None):
    for node in nodes:
        if isinstance(node,str):
            parents[node]=parent
        else:
            visit(node["children"],node)
visit(model["outliner"])

texture=model["textures"][0]
atlas=Image.open(io.BytesIO(base64.b64decode(texture["source"].split(",",1)[1]))).convert("RGBA")
assert atlas.size==(256,1024)
directions=("north","east","south","west","up","down")
shade=(1,.80,.79,.94,1.07,.70)
role={
 "skin":(192,145,108),"light":(206,158,119),"warm":(178,126,94),
 "darkskin":(142,96,73),"hair":(62,44,37),"hairlight":(76,55,47),
 "band":(62,54,61),"bandedge":(79,68,75),"banddeep":(49,43,50),
 "mouth":(112,71,55)
}
index=0
assert max(max(e["faces"][f]["uv"][1::2]) for e in model["elements"] for f in directions)<750
def color(cube,material):
    global index
    for direction,value in zip(directions,shade):
        x=8+(index%30)*8
        y=760+(index//30)*8
        index+=1
        assert y+7 < atlas.height
        rgb=role[material]
        for v in range(8):
            for u in range(8):
                offset=3 if v==1 and u<5 else -2 if v==6 else 0
                c=tuple(min(255,max(0,round(k*value)+offset)) for k in rgb)
                atlas.putpixel((x+u,y+v),(*c,255))
        cube["faces"][direction]["uv"]=[x+1,y+1,x+7,y+7]

def geometry(cube,lo,hi,rot=(0,0,0),pivot=None):
    assert all(a<b for a,b in zip(lo,hi)),cube["name"]
    cube["from"]=list(lo)
    cube["to"]=list(hi)
    cube["origin"]=pivot or [(a+b)/2 for a,b in zip(lo,hi)]
    cube["rotation"]=list(rot)

def edit(name,lo,hi,material,rot=(0,0,0),pivot=None):
    cube=elements[name]
    geometry(cube,lo,hi,rot,pivot)
    color(cube,material)
    return cube

def piece(parent,name,lo,hi,material,rot=(0,0,0),pivot=None):
    seed=elements[parent]
    cube=deepcopy(seed)
    cube.update(name=name,uuid=str(uuid.uuid5(uuid.NAMESPACE_URL,"yongchang/enm004/v07/"+name)))
    geometry(cube,lo,hi,rot,pivot)
    color(cube,material)
    model["elements"].append(cube)
    parents[seed["uuid"]]["children"].append(cube["uuid"])
    return cube

def flank(side,a,b):
    return sorted([a*side,b*side])

edit("sculpted face",[-1.74,26.43,-2.417],[1.74,29.84,1.95],"skin")
edit("lower cheek",[-1.54,25.58,-2.395],[1.54,26.54,1.80],"skin")
edit("chin block",[-1.18,25.16,-2.393],[1.18,25.85,1.62],"skin")
edit("nose",[-.24,26.79,-2.965],[.25,27.18,-2.31],"light")
piece("nose","sloped nose bridge",[-.175,27.05,-2.78],[.181,28.01,-2.29],"light",[15,0,0],[0,27.73,-2.465])
edit("mouth",[-.45,26.17,-2.57],[.41,26.264,-2.31],"mouth")
piece("mouth","lower lip and chin highlight",[-.32,25.91,-2.494],[.329,26.10,-2.382],"light")

for side,label,word in ((-1,"L","left"),(1,"R","right")):
    elements[f"brow {label}"]["rotation"]=[0,0,side*7]
    a,b=flank(side,1.57,2.05)
    piece("sculpted face",f"cheekbone {label}",[a,26.52,-2.30],[b,28.75,1.74],"warm",
          [0,0,-side*5],[side*1.71,28.4,0])
    a,b=flank(side,1.16,1.73)
    piece("lower cheek",f"tapered jaw edge {label}",[a,25.75,-2.221],[b,26.69,1.50],"skin",
          [0,0,-side*13],[side*1.60,26.57,0])
    a,b=flank(side,1.95,2.21)
    edit(f"ear {word}",[a,26.64,-.49],[b,27.62,.37],"skin")
    a,b=flank(side,2.18,2.335)
    piece(f"ear {word}",f"ear stepped rim {label}",[a,26.76,-.31],[b,27.43,.26],"warm")
    a,b=flank(side,1.78,2.19)
    edit(f"side band {word}",[a,29.073,-2.38],[b,29.84,2.54],"band",
         [3 if side>0 else 2.5,0,0],[side*2.0,29.37,0])

edit("cloth band across brow",[-2.17,29.013,-2.74],[2.20,29.945,-2.30],"bandedge")
edit("dark narrow front binding",[-2.075,28.91,-2.77],[2.09,29.065,-2.32],"banddeep")
edit("cloth band across nape",[-2.04,29.045,2.42],[2.06,29.64,2.96],"band")
edit("rear cloth knot",[-.59,28.51,2.73],[.58,29.50,3.44],"bandedge",[0,0,7],[0,29.10,3.06])
edit("rear left ribbon",[-.84,27.3,2.92],[-.31,29.044,3.51],"band",[-39,0,14],[-.43,28.98,3.12])
edit("rear right ribbon",[.39,27.55,3.28],[.91,29.038,3.905],"banddeep",[-43,0,-12],[.52,28.99,3.25])
edit("folded hanging headband end L",[-1.027,25.96,3.80],[-.36,27.92,4.42],"band",[-9,0,4],[-.70,27.74,4.01])
edit("folded hanging headband end R",[.46,26.43,4.40],[1.065,28.08,4.92],"bandedge",[-3,0,-5],[.73,27.91,4.60])
for name,lo,hi,material in (
 ("crown front steps L",[-1.93,30.37,-1.66],[-.56,31.08,-.76],"hair"),
 ("crown front steps R",[.43,30.42,-1.60],[1.93,31.14,-.74],"hairlight"),
 ("crown central front",[-.60,30.46,-1.513],[.52,31.36,-.603],"hair"),
 ("crown back ridge L",[-1.95,30.21,.63],[-.67,31.11,1.92],"hairlight"),
 ("crown back ridge R",[.57,30.19,.62],[1.84,31.09,1.94],"hair"),
):
    piece("upper hair tier",name,lo,hi,material)

buf=io.BytesIO()
atlas.save(buf,format="PNG",optimize=True)
texture["source"]="data:image/png;base64,"+base64.b64encode(buf.getvalue()).decode("ascii")
output.write_text(json.dumps(model,ensure_ascii=False,separators=(",",":")),encoding="utf-8")
