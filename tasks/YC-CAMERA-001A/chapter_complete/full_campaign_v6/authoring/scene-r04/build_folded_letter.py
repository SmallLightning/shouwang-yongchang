"""Build the folded paper quest prop and its baked material."""

import argparse
from collections import Counter
import json
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw

from build_props import Asset, finish, maps, surface, write_bbmodel
from build_heritage_wayfinding import material_maps
from build_village_notice import notice_art


KEY = "folded-letter"
PATHS = {KEY: "v3models/folded-letter.glb"}
surface.MATERIALS.update({
    "paper-damp": ((149, 113, 71), .98, "stone"),
    "paper-fold": ((177, 143, 99), .96, "cloth"),
    "paper-cover": ((206, 177, 127), .95, "cloth"),
    "paper-flap": ((214, 186, 139), .94, "cloth"),
    "paper-band": ((229, 203, 153), .96, "cloth"),
})


def page(asset, name, outline, bottom, top, material, tilt=0):
    count = len(outline)
    lower = list(range(count))
    upper = list(range(count, count * 2))
    vertices = [(x, y + tilt * x, z) for y in (bottom, top) for x, z in outline]
    faces = [tuple(lower), tuple(reversed(upper))]
    faces.extend((lower[i], upper[i], upper[(i+1)%count], lower[(i+1)%count]) for i in lower)
    asset.add(name, vertices, faces, material)


def band(asset):
    # Octagonal section of the continuous band, in the YZ plane.
    outer = [(0,-.108),(.003,-.117),(.024,-.117),(.031,-.108),
             (.031,.108),(.024,.117),(.003,.117),(0,.108)]
    inner = [(y*.90+.00155,z*.984) for y,z in outer]
    vertices = [(x,y,z) for x in (-.066,-.038) for ring in (outer,inner) for y,z in ring]
    faces = []
    for i in range(8):
        j=(i+1)%8
        faces.extend(((i,16+i,16+j,j),(8+i,8+j,24+j,24+i),
                      (i,j,8+j,8+i),(16+i,24+i,24+j,16+j)))
    asset.add("Continuous creased paper band", vertices, [f[::-1] for f in faces], "paper-band")


def white(work):
    item = Asset(KEY, (.333,.041,.234))
    outline=[(-.162,-.092),(-.143,-.112),(.138,-.112),(.158,-.088),
             (.162,.089),(.141,.112),(-.153,.112),(-.166,.090)]
    for j, (dy, material) in enumerate(((.001,"paper-damp"),(.006,"paper-fold"),
                                       (.011,"paper-fold"),(.017,"paper-cover"))):
        jitter=(-.002,.003,-.003,.001)[j]
        leaf=[(x*(1-.012*j)+jitter,z*(1-.008*j)) for x,z in outline]
        page(item,f"Clipped folded paper edge {j+1}",leaf,dy,dy+.006,material, .017 if j else 0)
    flap=[(-.151,-.105),(.120,-.105),(.145,-.085),(.134,.058),(-.138,-.041),(-.151,-.063)]
    page(item,"Diagonal turn and stamped outer flap",flap,.021,.027,"paper-flap",.021)
    band(item)
    for part in item.parts:
        edges=Counter(tuple(sorted((face[i-1],vertex)))
                      for face in part["faces"] for i,vertex in enumerate(face))
        assert all(n==2 for n in edges.values()),part["name"]
    folder=work/KEY
    folder.mkdir(parents=True,exist_ok=True)
    (work.parent/"white-assets/v3models").mkdir(parents=True,exist_ok=True)
    write_bbmodel(item,folder/"white.bbmodel")
    data={"id":KEY,"size":item.size,"parts":item.parts,
          "bakeProfile":(.0012,.00085,.016,.0030,.0065)}
    (folder/"white-mesh.json").write_text(json.dumps(data),encoding="utf-8")


def paper_texture(stamped):
    w,h=400,300
    random=np.random.default_rng(46 if stamped else 172)
    y,x=np.indices((h,w))
    tide=np.clip((y-249-5*np.sin(x*.062)-4*np.sin(x*.101))/28,0,1)
    edge=np.clip((7-np.minimum.reduce([x,w-1-x,y,h-1-y]))/8,0,1)
    fibers=random.normal(0,1.8,(h,w))
    tone=2*np.sin(x*.055)*np.sin(y*.082)+fibers-10*tide-9*edge
    color=(216,187,140) if stamped else (202,171,121)
    img=Image.fromarray(np.clip(np.array(color)+tone[:,:,None],0,255).astype(np.uint8))
    draw=ImageDraw.Draw(img)
    for _ in range(650):
        a,b=random.integers((0,0),(w-10,h-7))
        length,length_y=random.integers((2,-2),(10,6))
        shade=tuple(int(q) for q in np.clip(np.asarray(img.getpixel((int(a),int(b))))+random.choice((-8,-6,8,11)),0,255))
        draw.line((a,b,a+length,b+length_y),fill=shade,width=1)
    if stamped:
        draw.polygon(((210,61),(226,57),(304,62),(279,67),(212,65)),fill=(108,77,48))
        draw.polygon(((268,91),(303,86),(328,87),(306,92),(267,94)),fill=(121,86,51))
        draw.line(((329,151),(365,148),(364,185),(331,188),(329,151)),fill=(159,83,60),width=4)
        draw.line(((334,154),(359,152),(358,181),(335,184)),fill=(187,115,81),width=1)
    return img


def print_cover(source, base):
    textures={role:paper_texture(role=="paper-flap") for role in ("paper-cover","paper-flap")}
    size=source["atlasSize"]
    for part in source["parts"]:
        paper=textures.get(part["role"])
        if paper is None:
            continue
        face=part["faces"][1]
        uv=np.asarray(part["uvs"][1])*size
        points=np.asarray(part["vertices"])[list(face)][:,[0,2]]
        pixels=(points+[.166,.113])/[.333,.226]*(np.asarray(paper.size)-1)
        start=np.maximum(np.floor(uv.min(0)).astype(int)-2,0)
        stop=np.minimum(np.ceil(uv.max(0)).astype(int)+3,size)
        fit=np.linalg.lstsq(np.column_stack((uv-start,np.ones(len(uv)))),pixels,rcond=None)[0]
        chart=paper.transform(tuple(stop-start),Image.Transform.AFFINE,fit.T.ravel(),
                              Image.Resampling.BICUBIC,fillcolor=paper.getpixel((0,0)))
        x,y=start
        a,b=stop
        base[y:b,x:a]=np.asarray(chart)


def update_notice(work):
    """Reprint the job on the installed notice's original mesh, UV and maps."""
    original=work.parent.parent/"quality-r13/work/village-notice"
    data=json.loads((original/"mesh.json").read_text(encoding="utf-8"))
    base=np.asarray(Image.open(original/"basecolor.png").convert("RGB")).copy()
    notice_art(data,base)
    Image.fromarray(base).save(work/"notice-basecolor.png")
    path=work.parent/"candidate-assets/v3models/board.glb"
    mesh=surface.attributes(surface.prop_faces(data))
    surface.export(path,[(mesh,(base,*material_maps(original)))])


if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("stage",choices=("white","maps","finish"))
    parser.add_argument("--work",type=Path,required=True)
    args=parser.parse_args()
    if args.stage=="white":
        white(args.work)
    elif args.stage=="maps":
        maps(args.work,(KEY,),PATHS,{KEY:(512,(580,540,500,460,400,350,300))},print_cover)
    else:
        finish(args.work,(KEY,),PATHS)
        folder=args.work/KEY
        data=json.loads((folder/"mesh.json").read_text(encoding="utf-8"))
        base=np.asarray(Image.open(folder/"basecolor.png").convert("RGB"))
        mesh=surface.attributes(surface.prop_faces(data))
        output=args.work.parent/"candidate-assets"/PATHS[KEY]
        surface.export(output,[(mesh,(base,*material_maps(folder,256)))])
        update_notice(args.work)
