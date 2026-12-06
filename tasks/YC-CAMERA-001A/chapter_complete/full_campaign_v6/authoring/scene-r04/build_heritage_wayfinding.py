"""Build and label the modern heritage fixtures from fitted geometry."""
import argparse
from collections import Counter
import json
import shutil
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFont

from build_props import Asset, beam_between, exhibit, finish, maps, surface, write_bbmodel
from build_masonry_stacks import brick


STELE,BOARD,SIGN="heritage-stele","heritage-exhibit","modern-wayfinding"
PATHS={STELE:"stages/stele.glb",BOARD:"stages/exhibit.glb",SIGN:"scene_new/77-modern-sign-color.glb"}
SITES={
    "dock":("河埠旧渡","河埠与水巷","沿河往石桥，渡口在水边。"),
    "bridge":("石桥两岸","石桥与两岸","石桥连着河埠和两岸街巷。"),
    "temple":("祠堂纪事","祠堂与族名","祠堂保存着旧日的人名。"),
    "gate":("永昌堡门","城门与城墙","从主堡门看城墙与旧街。"),
}
TOPICS=("河埠","石桥","祠堂","堡门")
LOCATIONS=((46.75,63.25),(81.00,71.25),(112.75,40.00),(150.58,28.02))
CONTRACT=Path(__file__).resolve().parents[5]/"YC-012A/ASSET_CONTRACT.json"
MAP=json.loads(CONTRACT.read_text(encoding="utf-8"))["mapBindings"]
FONT=Path(__file__).resolve().parents[7]/"dora-ssr-v1.10.2-windows-x64/Font/sarasa-mono-sc-regular.ttf"
COLORS=(238,226,192)
surface.MATERIALS.update({
    "stele-gray":((124,128,124),.94,"stone"),
    "stele-cut":((135,139,136),.89,"stone"),
    "stele-trim":((98,103,98),.92,"stone"),
    "inscription":((128,133,131),.89,"stone"),
    "plaque-bronze":((106,83,53),.78,"stone"),
    "wayfinding-walnut":((91,68,48),.88,"wood"),
    "wayfinding-oak":((121,92,61),.90,"wood"),
    "wayfinding-copper":((81,92,79),.78,"stone"),
    "wayfinding-face":((218,204,169),.84,"stone"),
    "heritage-map":((218,203,169),.88,"stone"),
})


def monument():
    asset=Asset(STELE,(1.60,1.80,.70))
    brick(asset,"Chamfered grounded plinth",-.799,.799,0,0,.108,.700,.042,"stele-gray")
    brick(asset,"Stepped dressed base",-.718,.718,0,.100,.097,.570,.038,"stele-cut")
    brick(asset,"Raised collar",-.645,.645,0,.191,.073,.449,.024,"stele-trim")
    brick(asset,"Dressed granite tablet",-.581,.581,0,.247,1.407,.346,.040,"stele-gray")
    for z in (-.173,.173):
        direction=1 if z>0 else -1
        asset.box(f"Inset rubbed inscription {direction}",(0,.963,z),(.930,1.130,.009),"inscription")
        for x in (-.482,.482):
            asset.box(f"Narrow perimeter bead {x} {direction}",(x,.955,z),(.022,1.176,.022),"stele-trim")
        for y in (.359,1.551):
            asset.box(f"Cut inscription lintel {y} {direction}",(0,y,z),(.974,.021,.021),"stele-trim")
        asset.box(f"Survey datum plate {direction}",(0,.218,direction*.221),(.198,.064,.013),"plaque-bronze")
    brick(asset,"Slightly projecting drip moulding",-.642,.642,0,1.625,.072,.432,.033,"stele-cut")
    brick(asset,"Weathered coping",-.669,.669,0,1.690,.110,.462,.046,"stele-gray")
    return asset


def panel():
    asset=exhibit()
    for part in asset.parts:
        if part["role"]=="sign-face":
            part["role"]="heritage-map"
    return asset


def wayfinding():
    asset=Asset(SIGN,(.760,1.250,.25))
    for sign in (-1,1):
        x=sign*.286
        brick(asset,f"Stone socket footing {sign}",x-.081,x+.081,0,0,.105,.172,.016,"stele-gray")
        asset.box(f"Sealed wooden upright {sign}",(x,.605,0),(.083,1.024,.096),"wayfinding-walnut")
        beam_between(asset,f"Concealed board brace {sign}",(x,.452,.015),(x-sign*.169,.686,.019),
                     .038,.041,"wayfinding-oak")
        asset.box(f"Footing collar {sign}",(x,.122,0),(.104,.031,.114),"wayfinding-copper")
    asset.box("Solid orientation board", (0,.854,0),(.620,.542,.092),"wayfinding-walnut")
    for z in (-.046,.046):
        asset.box(f"Inset enamel plate {z}",(0,.852,z),(.566,.494,.011),"wayfinding-face")
    for y in (.573,1.135):
        asset.box(f"Frame stretcher {y}",(0,y,0),(.663,.051,.101),"wayfinding-oak")
    for x in (-.309,.309):
        asset.box(f"Enamel edge trim {x}",(x,.854,0),(.026,.519,.105),"wayfinding-copper")
        for y in (.634,1.067):
            for z in (-.052,.052):
                asset.box(f"Flush fastener {x} {y} {z}",(x,y,z),(.012,.018,.010),"plaque-bronze")
    asset.strip("Overhanging pitched rain cap",-.380,.380,[(-.124,1.191),(0,1.25),(.124,1.191)],.023,
                "wayfinding-copper")
    return asset


def white(work):
    for asset in (monument(),panel(),wayfinding()):
        folder=work/asset.name
        folder.mkdir(parents=True,exist_ok=True)
        (work.parent/"white-assets"/PATHS[asset.name]).parent.mkdir(parents=True,exist_ok=True)
        for part in asset.parts:
            edges=Counter(tuple(sorted((f[i-1],v))) for f in part["faces"] for i,v in enumerate(f))
            if any(n!=2 for n in edges.values()):
                raise ValueError(f"Open component: {part['name']}")
        data={"id":asset.name,"size":asset.size,"parts":asset.parts,"bakeProfile":(.007,.0019,.039,.013,.029)}
        write_bbmodel(asset,folder/"white.bbmodel")
        (folder/"white-mesh.json").write_text(json.dumps(data),encoding="utf-8")


def font(size):
    return ImageFont.truetype(str(FONT),size)


def route_chart(image,rect,active):
    x,y,w,h=rect
    plot=Image.new("RGB",(w,h),(220,209,176))
    draw=ImageDraw.Draw(plot)
    at=lambda p:((p[0]-33)*w/128,(p[1]-16)*h/67)
    draw.polygon([at(p) for p in MAP["water"]["coordinates"][0]],fill=(108,147,141))
    for key in ("dock_walk","market_walk","north_road","hall_road","yard_road","out_road"):
        draw.polygon([at(p) for p in MAP["roadBands"][key]["coordinates"][0]],fill=(166,139,92))
    draw.polygon([at(p) for p in MAP["bridges"]["main_bridge"]["coordinates"][0]],fill=(106,104,94))
    for i,point in enumerate(LOCATIONS):
        px,py=at(point)
        chosen=i==active
        r=7 if chosen else 4
        draw.ellipse((px-r,py-r,px+r,py+r),fill=(160,67,46) if chosen else (67,88,83),
                     outline=COLORS,width=2)
        draw.text((px+(0 if i in (0,2) else 5),py+(17 if i in (0,2) else -15)),TOPICS[i],
                  font=font(17),fill=(62,68,56),anchor="mm")
    draw.line((w-18,25,w-18,7),fill=(75,80,64),width=2)
    draw.polygon(((w-22,11),(w-14,11),(w-18,5)),fill=(75,80,64))
    image.paste(plot,(x,y))


def artwork(kind,site,front):
    title,heading,subtitle=SITES[site]
    if kind==STELE:
        im=Image.new("RGB",(352,448),(135,140,136))
        draw=ImageDraw.Draw(im)
        draw.rectangle((11,12,340,437),outline=(95,104,101),width=2)
        draw.rectangle((22,23,329,425),outline=(158,160,152),width=1)
        if front:
            for i,letter in enumerate(title):
                centre=(176,83+83*i)
                draw.text((centre[0]+1,centre[1]-1),letter,font=font(59),fill=(157,159,149),anchor="mm")
                draw.text(centre,letter,font=font(59),fill=(55,66,61),anchor="mm")
        else:
            draw.text((176,106),"永昌堡",font=font(51),fill=(56,65,61),anchor="mm")
            draw.text((176,246),title,font=font(37),fill=(67,77,70),anchor="mm")
        draw.text((176,395),"永昌堡导览",font=font(23),fill=(65,79,72),anchor="mm")
        return im
    if kind==SIGN:
        im=Image.new("RGB",(448,384),(226,214,179))
        draw=ImageDraw.Draw(im)
        draw.rectangle((8,8,440,376),outline=(86,104,86),width=3)
        draw.rectangle((14,14,434,89),fill=(50,76,63))
        draw.text((31,32),"永昌堡导览",font=font(45),fill=(238,225,185))
        draw.text((30,105),"河埠入口" if front else "永昌堡 · 河埠路",font=font(34),fill=(57,72,55))
        route_chart(im,(33,156,377,171),0)
        draw.text((33,346),"河埠  ·  石桥  ·  祠堂  ·  堡门",font=font(19),fill=(68,78,62))
        return im
    im=Image.new("RGB",(600,288),(229,216,183))
    draw=ImageDraw.Draw(im)
    draw.rectangle((8,8,591,279),outline=(145,117,76),width=3)
    draw.rectangle((15,15,584,78),fill=(75,95,73))
    draw.text((30,23),heading,font=font(38),fill=(243,227,187))
    draw.text((38,88),subtitle,font=font(23),fill=(64,71,55))
    route_chart(im,(37,135,522,118),list(SITES).index(site))
    return im


def paint_role(source,base,role,design,width_min,height_min):
    h,w=base.shape[:2]
    for part in source["parts"]:
        if part["role"]!=role:
            continue
        for face,uv in zip(part["faces"],part["uvs"]):
            xyz=np.asarray([part["vertices"][i] for i in face])
            if np.ptp(xyz[:,0])<width_min or np.ptp(xyz[:,1])<height_min:
                continue
            n=np.cross(xyz[1]-xyz[0],xyz[2]-xyz[0])
            front=n[2]>0
            uvs=np.asarray(uv)*[w,h]
            start=np.ceil(uvs.min(0)).astype(int)
            stop=np.floor(uvs.max(0)).astype(int)+1
            width,height=stop-start
            picture=design(front)
            if picture is None:
                continue
            x=(xyz[:,0]-xyz[:,0].min())/np.ptp(xyz[:,0])
            y=(xyz[:,1].max()-xyz[:,1])/np.ptp(xyz[:,1])
            pixels=np.column_stack([x if front else 1-x,y])*np.asarray(picture.size)
            affine=np.linalg.lstsq(np.column_stack((uvs-start,np.ones(len(face)))),pixels,rcond=None)[0]
            chart=picture.transform((int(width),int(height)),Image.Transform.AFFINE,
                                    affine.T.ravel(),Image.Resampling.BICUBIC)
            u,v=start
            base[v:v+height,u:u+width]=np.asarray(chart)


def paint(source,base,kind,site):
    role={STELE:"inscription",BOARD:"heritage-map",SIGN:"wayfinding-face"}[kind]
    paint_role(source,base,role,lambda front:artwork(kind,site,front),.45,.25)


def material_maps(folder,size=512):
    def filtered(name):
        return Image.open(folder/f"{name}.png").convert("RGB").resize((size,size),Image.Resampling.LANCZOS)
    orm=np.asarray(filtered("orm"))
    vectors=np.asarray(filtered("normal"),dtype=np.float32)/127.5-1
    vectors/=np.maximum(np.linalg.norm(vectors,axis=2,keepdims=True),1e-6)
    normal=np.rint((vectors+1)*127.5).clip(0,255).astype(np.uint8)
    return orm,normal


def variants(work,mode):
    root=work.parent
    for kind in (STELE,BOARD,SIGN):
        target=root/mode/PATHS[kind]
        if mode=="white-assets":
            if kind!=SIGN:
                for site in tuple(SITES)[1:]:
                    path=root/mode/"stages/heritage"/f"{kind}-{site}.glb"
                    path.parent.mkdir(parents=True,exist_ok=True)
                    shutil.copyfile(target,path)
            continue
        folder=work/kind
        data=json.loads((folder/"mesh.json").read_text(encoding="utf-8"))
        picture=lambda name:np.asarray(Image.open(folder/f"{name}.png").convert("RGB"))
        geom=surface.attributes(surface.prop_faces(data))
        orm,normal=material_maps(folder)
        base=picture("basecolor")
        for site in (("dock",) if kind==SIGN else SITES):
            pixels=base.copy()
            paint(data,pixels,kind,site)
            output=target if site=="dock" else root/mode/"stages/heritage"/f"{kind}-{site}.glb"
            output.parent.mkdir(parents=True,exist_ok=True)
            surface.export(output,[(geom,(pixels,orm,normal))])
            Image.fromarray(pixels).save(folder/f"basecolor-{site}.png")


if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("stage",choices=("white","maps","finish"))
    parser.add_argument("--work",type=Path,required=True)
    args=parser.parse_args()
    if args.stage=="white":
        white(args.work)
    elif args.stage=="maps":
        settings={key:(1024,(230,200,174,150,132,110,96,80,68,56,48)) for key in PATHS}
        maps(args.work,tuple(PATHS),PATHS,settings,lambda data,base: None)
        variants(args.work,"white-assets")
    else:
        finish(args.work,tuple(PATHS),PATHS)
        variants(args.work,"candidate-assets")
