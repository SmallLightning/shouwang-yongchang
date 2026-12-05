
import base64
from copy import deepcopy
import io
import json
from pathlib import Path
import re
import sys
import uuid

from PIL import Image

src, dest = map(Path, sys.argv[1:3])
model = json.loads(src.read_bytes())
elements = model["elements"]
groups = {group["uuid"]:group for group in model["groups"]}
owners = {}

def walk(nodes, parent=None):
    for node in nodes:
        if isinstance(node,str):
            owners[node] = parent
        else:
            walk(node["children"],node)

walk(model["outliner"])
texture = model["textures"][0]
atlas = Image.open(io.BytesIO(base64.b64decode(texture["source"].split(",")[1]))).convert("RGBA")
assert atlas.size == (256,1024)
faces = ("north","east","south","west","up","down")
shades = (1.0,.90,.88,.94,1.09,.77)
palette = {
    "cloth": (102, 78, 72),
    "warm_fold": (116,91,83),
    "soft_shadow": (84,65,62),
    "wrap": (141,124,102),
    "wrap_high": (158,139,116),
    "linen": (180,158,136),
    "linen_fold": (162,140,119),
    "collar": (145,131,116),
    "band": (64,55,59),
    "band_light": (81,69,73),
    "hair": (66,47,41),
    "skin": (185,137,101),
    "joint": (110,87,76),
}
uv = {}
assert max(max(e["faces"][face]["uv"][1::2]) for e in elements for face in faces) < 600
for i,(name,rgb) in enumerate(palette.items()):
    y=600+10*i
    for j,(face,shade) in enumerate(zip(faces,shades)):
        x=8+10*j
        for dy in range(8):
            for dx in range(8):
                noise=(dx+3*dy+i)%5-2
                c=tuple(min(255,max(0,round(v*shade)+noise)) for v in rgb)
                atlas.putpixel((x+dx,y+dy),(*c,255))
        uv[name,face]=[x+1,y+1,x+7,y+7]

def paint(cube, name):
    for face in faces:
        cube["faces"][face]["uv"]=uv[name,face]

def shift(cube, scale=(1,1,1), pivot=(0,0,0), offset=(0,0,0)):
    for key in ("from","to","origin"):
        cube[key]=[round(p+(v-p)*f+d,5) for p,v,f,d in zip(pivot,cube[key],scale,offset)]

def stretch(cube, axis, before=0, after=0):
    cube["from"][axis]-=before
    cube["to"][axis]+=after

def attach_cube(source, name, lo, hi, material, rotation=None):
    new=deepcopy(source)
    new.update(name=name,uuid=str(uuid.uuid5(uuid.NAMESPACE_URL,"yongchang/enm004/v04/"+name)),
               origin=[(a+b)*.5 for a,b in zip(lo,hi)],rotation=rotation or [0,0,0])
    new["from"],new["to"]=lo,hi
    paint(new,material)
    elements.append(new)
    owners[source["uuid"]]["children"].append(new["uuid"])
    return new

byname={e["name"]:e for e in elements}
for cube in elements[:]:
    name=cube["name"]
    group=groups[owners[cube["uuid"]]["uuid"]]["name"]
    if group.startswith(("enm004_head~","enm004_headband~")):
        # Shorter head, thinner side profile. Keep the face attached at the same neck pivot.
        shift(cube,(.82,.78,.86),(0,25.18,0))
        if "ribbon" in name:
            stretch(cube,1,before=1.25)
            stretch(cube,2,after=.37)
            side=-1 if "left" in name else 1
            shift(cube,(1,1,1),offset=(side*.18,0,.091))
            paint(cube,"band_light")
        elif "band" in name or "knot" in name or "front binding" in name:
            paint(cube,"band" if "binding" not in name else "band_light")
        elif "hair" in name or "crown" in name:
            paint(cube,"hair")
        continue
    if name == "neck":
        shift(cube,(1.15,1,1.11))
        stretch(cube,1,before=.54,after=.18)
    elif name in {"ash inner stand collar","short ash inner lapel","long ash lapel"}:
        shift(cube,(1.65,1.10,1),(0,23,0),(0,.19,-.05))
        paint(cube,"collar")
        if name == "ash inner stand collar":
            stretch(cube,1,after=.5)
    elif name in {"main chest wrap","upper shoulder drape","shoulder join left","shoulder join right","rear shoulder break","waist coat base","rear cloth rise","front low cladding","wrapped coat waist bridge","long inner overlap"}:
        paint(cube,"cloth" if name!="long inner overlap" else "warm_fold")
        if name == "upper shoulder drape":
            shift(cube,(1.07,1,1.12))
            stretch(cube,1,before=.33,after=.34)
        elif name in {"shoulder join left","shoulder join right"}:
            stretch(cube,0,before=.20,after=.20)
    elif group.startswith("enm004_outfit~") and re.match(r"^(forearm volume|brown wrist|wide folded|upper short sleeve|sleeve side|sleeve folded|sloped ochre)",name):
        side=-1 if name.endswith(" L") else 1
        center=(side*4.65,18,0)
        shift(cube,(1.16,1,1.13),center)
        paint(cube,"cloth" if name.startswith(("forearm volume","upper short")) else "warm_fold")
        if name.startswith("forearm volume"):
            stretch(cube,1,after=1.02)
        elif name.startswith("upper short"):
            stretch(cube,1,before=.35,after=.32)
    elif name in {"slanted front sash","slanted rear sash","sash side return L","sash side return R"}:
        stretch(cube,1,before=.16,after=.21)
        paint(cube,"wrap")
    elif name.startswith("overlap line"):
        paint(cube,"wrap_high")
    elif name in {"inner long plain hanging strip","outer short overlapping strip"}:
        shift(cube,(1.42,1,1.08),(cube["origin"][0],0,0))
        shift(cube,offset=((-0.18 if name.startswith("outer") else .06),0,.10))
        paint(cube,"linen" if name.startswith("inner") else "linen_fold")
    elif name in {"flat left front knot","fold tucked under left front sash"}:
        paint(cube,"wrap_high")
    elif "~long_coat~" in group:
        if "main panel" in name:
            side=-1 if " L " in name else 1
            # Widen the coat away from the leg cavity and preserve the inner faces.
            stretch(cube,0,before=.36 if side<0 else 0,after=.36 if side>0 else 0)
            paint(cube,"cloth")
        elif "side long cloth" in name:
            side=-1 if name.endswith(" L") else 1
            shift(cube,offset=(side*.29,0,0))
            paint(cube,"soft_shadow")
        else:
            paint(cube,"warm_fold" if "fold 2" in name else "soft_shadow")
    elif name.startswith("two tone trouser end"):
        paint(cube,"joint")

nape = byname["rear crown mass"]
attach_cube(nape,"lower rear nape",[-1.93,26.55,2.11],[1.93,28.26,2.86],"hair")
attach_cube(nape,"left stepped nape",[-2.18,27.11,1.96],[-1.60,28.65,2.76],"hair")
attach_cube(nape,"right stepped nape",[1.60,27.11,1.96],[2.18,28.65,2.76],"hair")
tuck = byname["fold tucked under left front sash"]
attach_cube(tuck,"liner tucked into sash",[-2.55,14.82,-2.82],[-1.79,15.62,-2.47],"linen_fold",[0,0,-7])
for palm in [e for e in elements if e["name"]=="palm"]:
    side="L" if palm["origin"][0]<0 else "R"
    # Leave the original hand joint and thumb. Three slight steps shape the closed hand.
    lo,hi=palm["from"],palm["to"]
    distance=(hi[0]-lo[0])/3
    for i,drop in enumerate((.18,.25,.13)):
        x=lo[0]+distance*i+.018
        attach_cube(palm,f"relaxed fingertips {side} {i+1}",
                    [x,lo[1]-drop,lo[2]+.12],
                    [x+distance-.036,lo[1]+.30,hi[2]-.26],"skin")

for side,label in ((-1,"L"),(1,"R")):
    x0,x1=sorted((side*1.83,side*3.56))
    for face,z0,z1 in (("front",-2.53,-2.32),("rear",2.11,2.49)):
        panel=byname[f"{face} {label} main panel"]
        gore=attach_cube(panel,f"{face} tapered robe side {label}",
                         [x0,4.29,z0],[x1,14.38,z1],"cloth" if face=="front" else "warm_fold",[0,0,side*9])
        gore["origin"]=[side*2.81,14.35,(z0+z1)/2]
    inside=byname[f"front {label} main panel"]
    x=min(side*.65,side*.045)
    X=max(side*.65,side*.045)
    attach_cube(inside,f"front overlap underlayer {label}",[x,4.85,-2.57],
                [X,11.75,-2.42],"soft_shadow")
    shoulder=byname[f"upper short sleeve {label}"]
    x=min(side*2.94,side*5.07)
    X=max(side*2.94,side*5.07)
    patch=attach_cube(shoulder,f"bridging shoulder cloth {label}",[x,21.63,-1.12],
                      [X,23.04,1.31],"cloth",[0,0,side*8])
    patch["origin"]=[side*3.43,22.81,0]
    forearm=byname[f"forearm volume {label}"]
    x=side*4.85
    sleeve=attach_cube(forearm,f"deep overlapping cuff {label}",[x-1.17,14.66,-1.68],
                       [x+1.17,16.03,1.42],"warm_fold",[0,0,side*3])
    sleeve["origin"]=list(forearm["origin"])
buf=io.BytesIO()
atlas.save(buf,format="PNG",optimize=True)
texture["source"]="data:image/png;base64,"+base64.b64encode(buf.getvalue()).decode("ascii")
dest.write_text(json.dumps(model,ensure_ascii=False,separators=(",",":")),encoding="utf-8")
