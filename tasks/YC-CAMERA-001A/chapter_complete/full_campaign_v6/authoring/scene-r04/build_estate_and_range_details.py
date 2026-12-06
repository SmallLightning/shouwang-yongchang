"""Build the shop canopy, outdoor cookstove and freestanding training target."""

import argparse
import base64
from collections import Counter
import io
import json
from pathlib import Path
from uuid import NAMESPACE_URL, uuid5

import numpy as np
from PIL import Image

from build_props import Asset, beam_between, finish, maps, surface, write_bbmodel
from build_quality_props import pin
from build_road_props import pack_charts


STOVE, AWNING, TARGET = "restaurant-stove", "storefront-awning", "training-target"
PATHS = {
    STOVE: "v2models/stove.glb",
    AWNING: "v2models/shop-awning.glb",
    TARGET: "scene_new/55-yard-target.glb",
}
PROFILES = {
    STOVE: (.0062,.0020,.034,.013,.025),
    AWNING: (.0039,.0014,.028,.010,.018),
    TARGET: (.0044,.0017,.039,.010,.018),
}
PACK = {
    STOVE: (768,(165,148,135,120,108,96,86,74,64,56,48)),
    AWNING: (768,(135,120,104,94,85,76,68,60,52,44)),
    TARGET: (512,(200,180,160,142,127,115,102,90)),
}
surface.MATERIALS.update({
    "stove-brick": ((137,91,67),.95,"stone"),
    "stove-clay": ((151,101,72),.96,"stone"),
    "stove-muted": ((126,85,67),.96,"stone"),
    "stove-binder": ((111,82,66),.98,"stone"),
    "stove-limestone": ((153,144,121),.91,"stone"),
    "stove-cooktop": ((177,162,141),.89,"stone"),
    "stove-firebrick": ((73,59,51),.98,"stone"),
    "stove-cast": ((69,66,62),.74,"stone"),
    "stove-lid": ((81,78,72),.75,"stone"),
    "shop-frame": ((123,93,64),.91,"wood"),
    "shop-peg": ((102,75,51),.93,"wood"),
    "shop-shoe": ((67,62,52),.82,"stone"),
    "shop-canvas": ((79,102,109),.96,"cloth"),
    "shop-canvas-edge": ((66,88,97),.95,"cloth"),
    "shop-lashing": ((152,129,91),.97,"cloth"),
    "target-oak": ((126,94,65),.90,"wood"),
    "target-endgrain": ((113,80,50),.93,"wood"),
    "target-board": ((177,147,105),.91,"wood"),
    "target-board-light": ((185,155,113),.91,"wood"),
})

BOX = ((0,1,2,3),(4,7,6,5),(0,4,5,1),(1,5,6,2),(2,6,7,3),(3,7,4,0))


def stove():
    asset = Asset(STOVE,(.76,.775,.64))
    asset.box("Dressed stone plinth",(0,.038,.015),(.760,.076,.640),"stove-limestone")
    asset.box("Firebrick bed",(0,.085,.078),(.425,.046,.480),"stove-firebrick")
    asset.box("Solid firebox back",(0,.342,-.248),(.706,.535,.104),"stove-binder")
    asset.box("Recessed sooted chamber back",(0,.276,-.183),(.421,.354,.052),"stove-firebrick")
    for sign in (-1,1):
        asset.box(f"Load-bearing firebox return {sign}",(sign*.280,.334,.012),(.152,.522,.525),"stove-binder")
        asset.box(f"Stone jamb {sign}",(sign*.220,.259,.261),(.081,.369,.111),"stove-limestone")
        for i in range(6):
            colors=("stove-brick","stove-muted","stove-clay")
            y=.120+i*.078
            cuts=(-.299,-.12,.083,.306) if i%2 else (-.299,-.214,-.011,.19,.306)
            for j,(lo,hi) in enumerate(zip(cuts,cuts[1:])):
                asset.box(f"Worked side brick {sign}:{i}:{j}",(sign*.353,y,(lo+hi)/2),
                          (.034,.071,hi-lo-.005),colors[(i+j+sign)%3])
            asset.box(f"Outer jamb brick {sign}:{i}",(sign*.302,y,.301),(.116,.072,.044),colors[(i+sign)%3])
    for i in range(6):
        cuts=(-.354,-.18,.015,.212,.354) if i%2 else (-.354,-.245,-.042,.15,.354)
        for j,(lo,hi) in enumerate(zip(cuts,cuts[1:])):
            asset.box(f"Rear running bond {i}:{j}",((lo+hi)/2,.120+i*.078,-.284),
                      (hi-lo-.005,.071,.041),("stove-muted","stove-brick","stove-clay")[(i+2*j)%3])
    asset.box("Firebox load lintel",(0,.458,.270),(.500,.077,.115),"stove-limestone")
    asset.box("Dark undersurface",(0,.393,.198),(.412,.046,.236),"stove-firebrick")
    asset.box("Brick course above lintel",(0,.541,.263),(.710,.083,.103),"stove-brick")
    asset.box("Stone cooktop",(0,.612,.015),(.752,.075,.624),"stove-cooktop")
    for i,(lo,hi) in enumerate(zip((-.348,-.116,.128),(-.116,.128,.348))):
        asset.box(f"Back heat curb {i}",((lo+hi)*.5,.712,-.250),(hi-lo-.005,.125,.096),
                  ("stove-brick","stove-muted","stove-clay")[i])
    pin(asset,"Cast iron pot seat",(0,.652,.053),.207,.028,"stove-cast",24)
    pin(asset,"Seated iron lid",(0,.674,.053),.178,.016,"stove-lid",24)
    pin(asset,"Lid inner ridge",(0,.688,.053),.145,.013,"stove-lid",24)
    asset.box("Flat wrought lid handle",(0,.712,.053),(.081,.029,.040),"stove-cast")
    return asset


def slope_prism(asset,name,x0,x1,z0,z1,y0,y1,depth,role):
    face=[(x0,y0,z0),(x1,y0,z0),(x1,y1,z1),(x0,y1,z1)]
    asset.add(name,[(x,y-depth,z) for x,y,z in face]+face,BOX,role)


def awning():
    asset = Asset(AWNING,(3.46,2.035,.94))
    for sign in (-1,1):
        x=sign*1.545
        for z,y in ((.110,2.035),(.745,1.845)):
            suffix=f"{sign}:{z:.2f}"
            asset.box("Grounded squared plinth "+suffix,(x,.037,z),(.174,.074,.174),"stove-limestone")
            asset.box("Worn timber upright "+suffix,(x,(y+.074)*.5,z),(.105,y-.074,.105),"shop-frame")
            asset.box("Reinforced post shoe "+suffix,(x,.132,z),(.121,.116,.121),"shop-shoe")
            asset.box("Square front-visible peg "+suffix,(x,y-.119,z+.052),(.029,.030,.021),"shop-peg")
            beam_between(asset,"Corner shoulder brace "+suffix,(x,y-.370,z),(x-sign*.266,y-.108,z),.056,.068,"shop-frame")
        beam_between(asset,f"Sloped outer rafter {sign}",(x,1.986,.049),(x,1.803,.868),.073,.082,"shop-frame")
        beam_between(asset,f"Side knee brace {sign}",(x,1.588,.123),(x,1.837,.352),.058,.057,"shop-frame")
    asset.box("Continuous rear ledger",(0,1.986,.064),(3.445,.090,.088),"shop-frame")
    asset.box("Front transverse tie",(0,1.803,.858),(3.460,.076,.104),"shop-frame")
    for x in (-1.014,-.507,0,.507,1.014):
        beam_between(asset,f"Canvas supporting batten {x:+.3f}",(x,1.966,.066),(x,1.793,.858),.036,.045,"shop-frame")
    span=np.linspace(-1.679,1.679,8)
    for j,(lo,hi) in enumerate(zip(span,span[1:])):
        slope_prism(asset,f"Stretched canvas bay {j+1}",lo+.0015,hi-.0015,.053,.905,2.026,1.851,.025,"shop-canvas")
        if j:
            slope_prism(asset,f"Double folded seam {j}",lo-.0055,lo+.0055,.059,.899,2.032,1.860,.019,"shop-canvas-edge")
    for j,(lo,hi) in enumerate(zip(np.linspace(-1.674,1.674,13)[:-1],np.linspace(-1.674,1.674,13)[1:])):
        mid=(lo+hi)/2
        outline=[(lo+.006,1.800),(hi-.006,1.800),(hi-.010,1.749),
                 (mid+(hi-lo)*.31,1.723),(mid-(hi-lo)*.31,1.723),(lo+.010,1.749)]
        front=[(x,y,.925) for x,y in outline]
        back=[(x,y,.914) for x,y in outline]
        faces=[tuple(reversed(range(6))),tuple(range(6,12))]
        faces.extend((i,(i+1)%6,6+(i+1)%6,i+6) for i in range(6))
        asset.add(f"Scalloped short canvas drop {j+1}",front+back,faces,"shop-canvas-edge")
    for x in (-1.536,-1.014,-.507,0,.507,1.014,1.536):
        for offset in (-.015,0,.015):
            asset.box(f"Folded cord turn {x:+.3f}:{offset:+.3f}",(x+offset,1.825,.851),
                      (.008,.086,.106),"shop-lashing")
    return asset


def target():
    asset = Asset(TARGET,(.73,1.67,.48))
    for sign in (-1,1):
        x=sign*.287
        asset.box(f"Wooden sled foot {sign}",(x,.038,-.035),(.156,.076,.480),"target-oak")
        asset.box(f"Mortised upright {sign}",(x,.733,.038),(.075,1.330,.070),"target-endgrain")
        beam_between(asset,f"Rear raking brace {sign}",(x,.096,-.229),(x,.828,.012),.072,.066,"target-oak")
        for y in (.702,1.381):
            asset.box(f"Wedged peg {sign}:{y}",(x,y,.084),(.033,.034,.022),"shop-peg")
    for y in (.760,1.389):
        asset.box(f"Pinned rear rail {y}",(0,y,.019),(.625,.071,.064),"target-oak")
    cuts=(-.302,-.199,-.096,.006,.105,.209,.302)
    for i,(lo,hi) in enumerate(zip(cuts,cuts[1:])):
        top=(1.670,1.649,1.664,1.654,1.660,1.670)[i]
        bottom=(.654,.647,.658,.651,.652,.656)[i]
        asset.box(f"Target plank {i+1}",((lo+hi)/2,(top+bottom)/2,.077),
                  (hi-lo-.002,top-bottom,.056),("target-board","target-board-light")[i%2])
    return asset


def paint_details(source,base):
    if source["id"]!=TARGET:
        return
    for part in source["parts"]:
        if not part["role"].startswith("target-board"):
            continue
        for face,chart in zip(part["faces"],part["uvs"],strict=True):
            vertices=np.array(part["vertices"])[face,:]
            if np.min(vertices[:,2])<.1:
                continue
            uv=np.asarray(chart)*source["atlasSize"]
            low=np.maximum(np.floor(uv.min(0)).astype(int)-2,0)
            high=np.minimum(np.ceil(uv.max(0)).astype(int)+2,source["atlasSize"])
            xx,yy=np.meshgrid(np.arange(low[0],high[0])+.5,np.arange(low[1],high[1])+.5)
            fit=np.linalg.lstsq(np.column_stack((uv,np.ones(len(uv)))),vertices[:,:2],rcond=None)[0]
            xy=np.stack((xx,yy,np.ones_like(xx)),axis=-1)@fit
            radius=np.hypot(xy[:,:,0],xy[:,:,1]-1.217)
            rings=np.min([abs(radius-r) for r in (.082,.164,.260)],axis=0)
            gain=np.clip((.018-rings)*180,0,1)*(.72+.22*np.sin(xx*2.8)*np.cos(yy*1.7))
            region=base[low[1]:high[1],low[0]:high[0]]
            ink=np.array((148,73,51))+(.28*(region.mean(axis=2)-112))[:,:,None]
            region[:]=np.round(region*(1-gain[:,:,None])+ink*gain[:,:,None]).clip(0,255).astype(np.uint8)


def blockbench_white(item,path):
    write_bbmodel(item,path)
    model=json.loads(path.read_text(encoding="utf-8"))
    swatch=io.BytesIO()
    Image.new("RGB",(16,16),(202,194,179)).save(swatch,format="PNG")
    texture_id=str(uuid5(NAMESPACE_URL,item.name+"/white-swatch"))
    model["textures"]=[{
        "name":"Warm-white.png","uuid":texture_id,"id":"0","mode":"bitmap",
        "source":"data:image/png;base64,"+base64.b64encode(swatch.getvalue()).decode("ascii"),
        "uv_width":16,"uv_height":16,"width":16,"height":16,"visible":True,
    }]
    for element in model["elements"]:
        for face in element["faces"].values():
            # A white model uses one intentional swatch. Null cube faces
            # would be absent in Blockbench, even when their bounds load.
            face["texture"]=0
    path.write_text(json.dumps(model,ensure_ascii=False),encoding="utf-8")


def white(work):
    for item in (stove(),awning(),target()):
        folder=work/item.name
        folder.mkdir(parents=True,exist_ok=True)
        blockbench_white(item,folder/"white.bbmodel")
        model=surface.Geometry()
        for part in item.parts:
            edges=Counter(tuple(sorted((face[i-1],v))) for face in part["faces"] for i,v in enumerate(face))
            assert all(value==2 for value in edges.values()),part["name"]
            for face in part["faces"]:
                model.face([part["vertices"][i] for i in face],"bdb6a9")
        path=work.parent/"white-assets"/PATHS[item.name]
        path.parent.mkdir(parents=True,exist_ok=True)
        model.export(path)
        source={"id":item.name,"size":item.size,"parts":item.parts,"bakeProfile":PROFILES[item.name]}
        (folder/"white-mesh.json").write_text(json.dumps(source),encoding="utf-8")


def unwrap(work):
    for key,relative in PATHS.items():
        preview=work.parent/"white-assets"/relative
        original=preview.read_bytes()
        maps(work,(key,),PATHS,PACK,paint_details,pack_charts)
        checker=work.parent/"checker-assets"/relative
        checker.parent.mkdir(parents=True,exist_ok=True)
        preview.replace(checker)
        preview.write_bytes(original)


if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("stage",choices=("white","maps","finish"))
    parser.add_argument("--work",required=True,type=Path)
    options=parser.parse_args()
    if options.stage=="white":
        white(options.work)
    elif options.stage=="maps":
        unwrap(options.work)
    else:
        # Keep source atlases at bake resolution. These props are small on screen.
        for key in PATHS:
            resolution=(384,256,384) if key==TARGET else (512,256,384)
            finish(options.work,(key,),PATHS,resolution)
