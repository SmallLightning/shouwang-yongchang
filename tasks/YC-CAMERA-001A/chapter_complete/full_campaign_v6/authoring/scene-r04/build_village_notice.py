"""Build the public notice and give the family memorial its own inscription."""
import argparse
from collections import Counter
import json
from pathlib import Path

import numpy as np
from PIL import Image,ImageDraw

from build_props import Asset,beam_between,finish,maps,surface,write_bbmodel
from build_masonry_stacks import brick
from build_heritage_wayfinding import font,material_maps,paint_role


BOARD="village-notice"
PATHS={BOARD:"v3models/board.glb"}
MEMORY_PATH="stages/memory-stele.glb"
JOBS=(("河畔家书","拾回吹落的旧信"),("铁匠试刀","铺前试过握柄"),("护送族谱","送谱册到宗祠"))
surface.MATERIALS.update({
    "notice-oak":((118,86,55),.88,"wood"),
    "notice-rear":((93,69,48),.90,"wood"),
    "notice-facade":((105,76,50),.91,"wood"),
    "notice-tile":((66,90,88),.90,"tile"),
    "notice-edge":((80,98,93),.88,"tile"),
    "notice-footing":((126,128,117),.96,"stone"),
    "notice-pin":((99,75,48),.90,"wood"),
    "notice-title":((83,64,50),.91,"wood"),
    "notice-sheet-0":((218,198,158),.95,"cloth"),
    "notice-sheet-1":((222,206,169),.95,"cloth"),
    "notice-sheet-2":((214,198,156),.95,"cloth"),
})


def notice():
    asset=Asset(BOARD,(1.74,1.73,.43))
    for sign in (-1,1):
        x=sign*.682
        brick(asset,f"Dressed ground socket {sign}",x-.108,x+.108,0,0,.142,.262,.020,"notice-footing")
        asset.box(f"Mortised upright {sign}",(x,.819,0),(.144,1.428,.158),"notice-oak")
        asset.box(f"Post shoulder block {sign}",(x,1.484,0),(.180,.147,.198),"notice-rear")
        for z in (-.105,.105):
            beam_between(asset,f"Diagonal bracing {sign} {z}",(x,.643,z),(x-sign*.241,.883,z),
                         .047,.038,"notice-oak")
        for y in (.832,1.429):
            asset.box(f"Exposed mortise pin {sign} {y}",(x,y,.091),(.043,.033,.026),"notice-pin")
    for j in range(7):
        x=(j-3)*.179
        asset.box(f"Back board shiplap {j+1}",(x,1.125,-.010),(.175,.610,.083),"notice-facade")
    asset.box("Sill bearing the timber notice panel",(0,.816,-.008),(1.30,.068,.152),"notice-oak")
    asset.box("Double bevel frame upper bar",(0,1.460,0),(1.32,.071,.153),"notice-oak")
    for y in (.866,1.333):
        asset.box(f"Rear tie {y}",(0,y,-.068),(1.29,.063,.052),"notice-rear")
    for j in range(3):
        x=(j-1)*.369
        z=.037+(.002 if j==1 else 0)
        asset.box(f"Rice-paper notice {j+1}",(x,1.119,z),(.318,.484,.011),f"notice-sheet-{j}")
        for side in (-1,1):
            asset.box(f"Four sheet tabs {j} {side}",(x+side*.111,1.359,z+.008),(.030,.042,.017),"notice-pin")
    asset.box("Header board",(0,1.492,.034),(.99,.085,.101),"notice-title")
    for j in range(8):
        l=-.869+j*.21725
        asset.strip(f"Rain roof tile bay {j+1}",l+.002,l+.21525,
                    [(-.214,1.557),(-.003,1.715),(.214,1.557)],.028,
                    "notice-tile" if j not in (1,6) else "notice-edge")
    asset.box("Rain cap ridge",(0,1.715,0),(1.74,.036,.055),"notice-edge")
    for t in (-1,1):
        asset.box(f"Weathered drip guard {t}",(0,1.548,t*.204),(1.74,.051,.043),"notice-oak")
    return asset


def white(work):
    folder=work/BOARD
    folder.mkdir(parents=True,exist_ok=True)
    loc=work.parent/"white-assets"/PATHS[BOARD]
    loc.parent.mkdir(parents=True,exist_ok=True)
    asset=notice()
    for part in asset.parts:
        edges=Counter(tuple(sorted((f[i-1],v))) for f in part["faces"] for i,v in enumerate(f))
        if any(n!=2 for n in edges.values()):
            raise ValueError(f"Open component: {part['name']}")
    write_bbmodel(asset,folder/"white.bbmodel")
    data={"id":BOARD,"size":asset.size,"parts":asset.parts,"bakeProfile":(.006,.0017,.026,.011,.024)}
    (folder/"white-mesh.json").write_text(json.dumps(data),encoding="utf-8")


def sheet(front,index):
    if not front:
        return None
    title,subtitle=JOBS[index]
    colors=((218,198,158),(225,208,174),(216,198,159))
    img=Image.new("RGB",(304,458),colors[index])
    draw=ImageDraw.Draw(img)
    draw.rectangle((12,11,291,445),outline=(153,118,74),width=3)
    draw.rectangle((24,24,279,81),fill=(152,92,63))
    draw.text((152,49),"乡里揭帖",font=font(30),fill=(244,223,183),anchor="mm")
    for i,letter in enumerate(title):
        draw.text((158,122+i*65),letter,font=font(52),fill=(76,53,38),anchor="mm")
    draw.line((58,404,248,404),fill=(161,126,84),width=2)
    draw.text((151,423),subtitle,font=font(25),fill=(86,65,44),anchor="mm")
    draw.rectangle((44,354,69,382),outline=(163,81,64),width=3)
    return img


def heading(front):
    if not front:
        return None
    img=Image.new("RGB",(412,52),(87,64,47))
    draw=ImageDraw.Draw(img)
    draw.line((9,12,401,12),fill=(156,119,75),width=1)
    draw.text((206,28),"水乡告示",font=font(33),fill=(222,186,131),anchor="mm")
    return img


def notice_art(source,base):
    for i,_ in enumerate(JOBS):
        paint_role(source,base,f"notice-sheet-{i}",lambda front,index=i:sheet(front,index),.24,.36)
    paint_role(source,base,"notice-title",heading,.70,.06)


def memory_art(front):
    img=Image.new("RGB",(352,448),(133,137,129))
    draw=ImageDraw.Draw(img)
    draw.rectangle((11,12,340,437),outline=(90,102,94),width=2)
    draw.rectangle((22,23,329,425),outline=(157,158,145),width=1)
    letters="水乡记忆" if front else "邻里相扶"
    for i,letter in enumerate(letters):
        x,y=176,83+81*i
        draw.text((x+1,y-1),letter,font=font(57),fill=(156,159,143),anchor="mm")
        draw.text((x,y),letter,font=font(57),fill=(63,70,61),anchor="mm")
    draw.text((176,388),"家风手札",font=font(27),fill=(70,78,67),anchor="mm")
    return img


def memorial(work):
    root=work.parent
    source=root.parent/"quality-r12/work/heritage-stele"
    data=json.loads((source/"mesh.json").read_text(encoding="utf-8"))
    read=lambda f:np.asarray(Image.open(source/f"{f}.png").convert("RGB"))
    image=read("basecolor").copy()
    paint_role(data,image,"inscription",memory_art,.45,.25)
    (work/"memory-stele").mkdir(parents=True,exist_ok=True)
    Image.fromarray(image).save(work/"memory-stele/basecolor.png")
    geom=surface.attributes(surface.prop_faces(data))
    dest=root/"candidate-assets"/MEMORY_PATH
    dest.parent.mkdir(parents=True,exist_ok=True)
    surface.export(dest,[(geom,(image,*material_maps(source)))])
    check=root/"white-assets"/MEMORY_PATH
    check.parent.mkdir(parents=True,exist_ok=True)
    checker=read("checker")
    surface.export(check,[(geom,(checker,read("orm"),np.full_like(checker,(128,128,255))))])


if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("stage",choices=("white","maps","finish"))
    p.add_argument("--work",type=Path,required=True)
    args=p.parse_args()
    if args.stage=="white":
        white(args.work)
    elif args.stage=="maps":
        maps(args.work,(BOARD,),PATHS,{BOARD:(1024,(220,190,160,140,120,96,68,55,45))},notice_art)
    else:
        finish(args.work,(BOARD,),PATHS)
        folder=args.work/BOARD
        source=json.loads((folder/"mesh.json").read_text(encoding="utf-8"))
        geometry=surface.attributes(surface.prop_faces(source))
        base=np.asarray(Image.open(folder/"basecolor.png").convert("RGB"))
        surface.export(args.work.parent/"candidate-assets"/PATHS[BOARD],[(geometry,(base,*material_maps(folder)))])
        memorial(args.work)
