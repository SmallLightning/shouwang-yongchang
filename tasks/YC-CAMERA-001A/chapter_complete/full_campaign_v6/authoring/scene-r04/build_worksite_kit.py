"""Build the fitted canvas, stone cart and smith's stock rack."""
import argparse
from collections import Counter
import json
import math
from pathlib import Path

import numpy as np
from PIL import Image

from build_props import Asset, beam_between, finish, maps, surface, write_bbmodel
from build_quality_props import pin
from build_workshop_assets import axle, rect_frames


CANVAS="survey-canvas"
CART="stone-cart"
WHEEL="stone-cart-wheel"
RACK="smith-stock-rack"
PATHS={CANVAS:"quality_models/survey-canvas.glb",CART:"stages/stonecart.glb",
       WHEEL:"stages/stonecart-wheel.glb",RACK:"models/smith-main-stock.glb"}
CANVAS_ORIGIN=(29.94,0,86.72)
SETTINGS={name:(size,(210,180,150,132,110,96,80,68,56,48,40,32))
          for name,size in ((CANVAS,768),(CART,768),(WHEEL,512),(RACK,512))}
surface.MATERIALS.update({
    "cart-oak":((130,99,66),.91,"wood"),
    "cart-endgrain":((103,75,52),.94,"wood"),
    "cart-rim":((74,76,79),.76,"stone"),
    "hauled-stone":((149,141,126),.94,"stone"),
    "thick-hemp":((157,125,78),.94,"cloth"),
    "canvas-hemp":((179,157,115),.97,"cloth"),
    "canvas-border":((141,113,73),.95,"cloth"),
    "charcoal-basket":((130,94,56),.94,"wood"),
    "black-iron-stock":((77,78,76),.82,"stone"),
})


def tether(asset,name,points,width,role="thick-hemp"):
    for i,(a,b) in enumerate(zip(points,points[1:])):
        beam_between(asset,f"{name} segment {i+1}",a,b,width,width,role)


def sheet(asset,name,bottom,top,role,thickness=.018):
    vertices=[*bottom,*top]
    vertices += [(x,y-thickness,z) for x,y,z in vertices]
    n=len(bottom)
    layers=2*n
    faces=[]
    for i in range(n-1):
        faces.extend(((i,i+1,n+i+1,n+i),(i+layers,n+i+layers,n+i+1+layers,i+1+layers),
                      (i,i+layers,i+1+layers,i+1),(n+i,n+i+1,n+i+1+layers,n+i+layers)))
    faces.extend(((0,n,n+layers,layers),(n-1,n-1+layers,layers+2*n-1,2*n-1)))
    asset.add(name,vertices,[tuple(reversed(face)) for face in faces],role)


def canvas():
    asset=Asset(CANVAS,(1.68,1.34,1.52))
    for z in (-.612,.612):
        for side in (-1,1):
            foot=(side*.699,.074,z)
            asset.box(f"Square ground stone {side} {z}",(foot[0],.039,z),(.202,.078,.178),"stone-gray")
            beam_between(asset,f"Crossed A-frame brace {side} {z}",foot,
                         (-side*.103,1.328,z),.058,.065,"cart-endgrain")
        for n in range(3):
            pin(asset,f"Ridge binding {z} {n}",(0,1.188+.028*n,z),.086,.024,"thick-hemp",8)
    asset.box("Ridge pole",(0,1.221,0),(.072,.074,1.489),"cart-endgrain")
    for side in (-1,1):
        cuts=(-.76,-.52,-.265,0,.265,.52,.76)
        sag=(0,.019,.034,.040,.034,.019,0)
        top=[(side*.025,1.246,z) for z in cuts]
        slope=(1.246-.277)/(.790-.025)
        bottom=[(side*(.790+s/slope),.277-s,z) for z,s in zip(cuts,sag)]
        if side<0:
            top,bottom=top[::-1],bottom[::-1]
        sheet(asset,f"Stretched hemp side {side}",bottom,top,"canvas-hemp")
        for i in range(len(bottom)-1):
            a,b=bottom[i],bottom[i+1]
            shift=lambda p:(p[0]-side*.006,p[1]+.012,p[2])
            beam_between(asset,f"Rolled hem {side} {i}",shift(a),shift(b),.038,.024,"canvas-border")
        for z in (-.505,-.255,0,.255,.505):
            tether(asset,f"Ridge tie {side} {z}",[(side*.115,1.141,z),(side*.051,1.263,z),
                                                 (side*.024,1.282,z)],.021)
    for j,z in enumerate((.25,.45)):
        asset.box(f"Packed survey box runner {j}",(.293,.020,z),(.264,.040,.047),"cart-endgrain")
    asset.box("Low survey box",(.293,.115,.35),(.253,.157,.244),"cart-oak")
    asset.box("Survey box fitted lid",(.293,.205,.35),(.268,.029,.257),"cart-endgrain")
    asset.box("Closed iron hasp",(.292,.170,.217),(.038,.065,.019),"iron-cheek")
    return asset


def cart_body():
    asset=Asset(CART,(.80,.70,1.89))
    for x in (-.232,.232):
        asset.box(f"Undercarriage rail {x}",(x,.327,.101),(.095,.085,.970),"cart-endgrain")
        beam_between(asset,f"Long operator grip {x}",(x,.367,-.230),(x*.82,.548,-1.233),
                     .065,.061,"cart-oak")
        beam_between(asset,f"Worn grip wrap {x}",(x*.85,.522,-1.087),(x*.82,.548,-1.229),
                     .072,.066,"cart-endgrain")
        asset.box(f"Axle saddle {x}",(x,.292,.208),(.115,.123,.175),"cart-endgrain")
    axle(asset,"Cross axle with visible ends",-.397,.397,.28,.208,.029,.029,"iron-cheek")
    for z in (-.329,.525):
        asset.box(f"Mortised crossmember {z}",(0,.333,z),(.582,.089,.104),"cart-endgrain")
        for x in (-.211,.211):
            asset.box(f"Through-pegged joint {x} {z}",(x,.391,z),(.043,.036,.036),"cart-oak")
    for j in range(5):
        x=(j-2)*.104
        asset.box(f"Cargo bed plank {j+1}",(x,.401,.102),(.100,.059,.942),"cart-oak")
    for x in (-.248,.248):
        asset.box(f"Raised load stop {x}",(x,.467,.108),(.069,.082,.726),"cart-endgrain")
    for z in (-.215,.455):
        asset.box(f"Cargo cleat {z}",(0,.457,z),(.465,.059,.063),"cart-endgrain")
    asset.box("Dressed limestone lower arris",(0,.450,.124),(.383,.041,.567),"hauled-stone")
    asset.box("Dressed limestone body",(0,.550,.124),(.420,.205,.605),"hauled-stone")
    asset.box("Dressed limestone upper arris",(0,.656,.124),(.382,.038,.567),"hauled-stone")
    for z in (-.049,.301):
        tether(asset,f"Stone load binding {z}",
               [(-.250,.463,z),(-.221,.610,z),(-.193,.682,z),(.193,.682,z),
                (.222,.609,z),(.250,.463,z)],.025)
    return asset


def annulus(asset,name,r0,r1,width,role,n=16):
    points=[(x,r*math.cos(math.tau*j/n),r*math.sin(math.tau*j/n))
            for x,r in ((-width/2,r0),(-width/2,r1),(width/2,r0),(width/2,r1)) for j in range(n)]
    faces=[]
    for i in range(n):
        j=(i+1)%n
        faces.extend(((i,j,n+j,n+i),(n+i,n+j,3*n+j,3*n+i),
                      (3*n+i,3*n+j,2*n+j,2*n+i),(2*n+i,2*n+j,j,i)))
    asset.add(name,points,faces,role)


def cart_wheel():
    asset=Asset(WHEEL,(.107,.56,.56))
    annulus(asset,"Jointed oak felloe",.212,.269,.065,"cart-oak")
    annulus(asset,"Forged iron tire",.265,.280,.073,"cart-rim")
    axle(asset,"Octagonal oak hub",-.052,.052,0,0,.064,.064,"cart-endgrain")
    for sign in (-1,1):
        a,b=sorted((sign*.052,sign*.061))
        axle(asset,f"Axle end washer {sign}",a,b,0,0,.039,.039,"cart-rim")
    for j in range(8):
        a=math.tau*j/8
        beam_between(asset,f"Mortised wheel spoke {j+1}",(0,.047*math.cos(a),.047*math.sin(a)),
                     (0,.225*math.cos(a),.225*math.sin(a)),.035,.036,"cart-oak")
    return asset


def rack():
    asset=Asset(RACK,(.56,.58,.82))
    for x in (-.237,.237):
        for z in (-.358,.358):
            asset.box(f"Load post {x} {z}",(x,.269,z),(.078,.538,.083),"cart-endgrain")
            asset.box(f"Visible mortise pin {x} {z}",(x,.189,z),(.094,.028,.028),"cart-oak")
    for sign in (-1,1):
        for y in (.130,.430):
            asset.box(f"Rack long rail {sign} {y}",(sign*.221,y,0),(.067,.070,.719),"cart-oak")
        asset.box(f"Rack end rail {sign}",(0,.142,sign*.356),(.472,.082,.060),"cart-endgrain")
    for j in range(4):
        asset.box(f"Load platform slat {j+1}",((j-1.5)*.108,.171,0),(.102,.055,.700),"cart-oak")
    asset.box("Stock and charcoal divider",(0,.312,.073),(.419,.269,.039),"cart-endgrain")
    for x in (-.137,-.047,.047,.137):
        for i in range(3):
            asset.box(f"Iron billet {x} {i}",(x,.225+.051*i,-.128),(.074,.047,.343),"black-iron-stock")
    for z in (-.245,-.030):
        tether(asset,f"Billet bundle strap {z}",[(-.184,.195,z),(-.184,.351,z),
                                                  (.184,.351,z),(.184,.195,z)],.022)
    asset.box("Charcoal basket",(.003,.306,.242),(.326,.216,.237),"charcoal-basket")
    rect_frames(asset,"Woven basket rim",.003,.412,.242,.346,.258,.041,.024,"thick-hemp")
    asset.box("Woven basket lid",(.003,.431,.242),(.349,.031,.263),"charcoal-basket")
    beam_between(asset,"Basket lid loop",(-.046,.476,.242),(.047,.476,.242),.025,.026,"thick-hemp")
    for x in (-.049,.049):
        asset.box(f"Lid loop stem {x}",(x,.456,.242),(.023,.041,.024),"thick-hemp")
    return asset


def white(work):
    for asset in (canvas(),cart_body(),cart_wheel(),rack()):
        folder=work/asset.name
        folder.mkdir(parents=True,exist_ok=True)
        (work.parent/"white-assets"/PATHS[asset.name]).parent.mkdir(parents=True,exist_ok=True)
        write_bbmodel(asset,folder/"white.bbmodel")
        for part in asset.parts:
            edges=Counter(tuple(sorted((face[i-1],v))) for face in part["faces"] for i,v in enumerate(face))
            if any(count!=2 for count in edges.values()):
                raise ValueError(f"{asset.name}: open topology in {part['name']}")
        data={"id":asset.name,"parts":asset.parts,"size":asset.size,
              "bakeProfile":(.007,.0016,.032,.012,.026)}
        (folder/"white-mesh.json").write_text(json.dumps(data),encoding="utf-8")


def paint(data,base):
    if data["id"]!=CANVAS:
        return
    # Fade mud into the fold valleys and hems in the UVs of the two cloth panels.
    from PIL import ImageDraw
    image=Image.fromarray(base)
    layer=Image.new("L",image.size)
    draw=ImageDraw.Draw(layer)
    h,w=base.shape[:2]
    for panel in data["parts"]:
        if panel["role"]!="canvas-hemp":
            continue
        for face,uvs in zip(panel["faces"],panel["uvs"]):
            points=np.asarray([panel["vertices"][v] for v in face])
            if len(face)!=4 or points[:,1].min()>.4 or points[:,1].max()<.8:
                continue
            uv=np.asarray(uvs)*[w,h]
            lo=np.argsort(points[:,1])[:2]
            hi=np.argsort(points[:,1])[2:]
            for a in lo:
                b=int(hi[np.argmin(np.linalg.norm(points[hi,2:]-points[a,2:],axis=1))])
                strip=uv[a]+.076*(uv[b]-uv[a])
                draw.line((tuple(uv[a]),tuple(strip)),fill=126,width=5)
    grime=np.asarray(layer,dtype=np.float32)/255
    base[:]=np.round(base*(1-.24*grime[:,:,None])).astype(np.uint8)


def translated_canvas(file):
    canvas=surface.GLB(file)
    primitive=canvas.d["meshes"][0]["primitives"][0]
    position=primitive["attributes"]["POSITION"]
    points=canvas.read(position)
    points+=CANVAS_ORIGIN
    accessor=canvas.d["accessors"][position]
    view=canvas.d["bufferViews"][accessor["bufferView"]]
    start=view["byteOffset"]
    canvas.buf[start:start+points.nbytes]=points.tobytes()
    accessor.update(min=points.min(0).tolist(),max=points.max(0).tolist())
    canvas.save(file)
    return canvas


def canvas_in_scene(work):
    root=work.parent
    output=root/"candidate-assets"
    canvas=translated_canvas(output/PATHS[CANVAS])
    fixed=surface.GLB(root/"before-assets/scene_new/static-decor.glb")
    previous=surface.GLB(root/"before-assets"/PATHS[CANVAS])
    old_primitive=previous.d["meshes"][0]["primitives"][0]
    old_xyz=previous.read(old_primitive["attributes"]["POSITION"])
    targets=[(mesh["primitives"],i) for mesh in fixed.d["meshes"]
             for i,p in enumerate(mesh["primitives"])
             if np.array_equal(fixed.read(p["attributes"]["POSITION"]),old_xyz)]
    if len(targets)!=1:
        raise ValueError("Expected exactly one old canvas component in the decor batch")
    primitive=canvas.d["meshes"][0]["primitives"][0]
    data={key:canvas.read(value) for key,value in primitive["attributes"].items()}
    folder=work/CANVAS
    pictures=[np.asarray(Image.open(folder/f"{key}.png").convert("RGB"))
              for key in ("basecolor","orm","normal")]
    original_samplers=fixed.d["samplers"]
    texture_index=len(fixed.d["textures"])
    material=surface.material(fixed,pictures)
    new_samplers=fixed.d["samplers"]
    fixed.d["samplers"]=original_samplers+new_samplers
    for texture in fixed.d["textures"][texture_index:]:
        texture["sampler"]+=len(original_samplers)
    primitives,index=targets[0]
    primitives[index]={"attributes":{key:fixed.acc(values,f"VEC{values.shape[1]}")
                                     for key,values in data.items()},"material":material}
    target=output/"scene_new/static-decor.glb"
    target.parent.mkdir(parents=True,exist_ok=True)
    fixed.save(target)


if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("stage",choices=("white","maps","finish"))
    parser.add_argument("--work",type=Path,required=True)
    args=parser.parse_args()
    if args.stage=="white":
        white(args.work)
    elif args.stage=="maps":
        maps(args.work,tuple(PATHS),PATHS,SETTINGS,paint)
        translated_canvas(args.work.parent/"white-assets"/PATHS[CANVAS])
    else:
        finish(args.work,tuple(PATHS),PATHS)
        canvas_in_scene(args.work)
