"""Fitted timber villa shell and open-front veranda, with shared fade materials."""
import argparse
from copy import deepcopy
import io
import json
from pathlib import Path

import numpy as np
from PIL import Image

from build_estate_pond_walk import fields, write_closed_white
from build_props import Asset, GAME, beam_between, finish, maps, surface
from build_road_props import pack_charts

VILLA,VERANDA="estate-villa-shell","estate-veranda"
PATHS={key:f"scene_new/garden/{key}.glb" for key in (VILLA,VERANDA)}
GROUPS={VILLA:("base","front","left","right","rear"),VERANDA:("frame","awning")}
PACK={
    VILLA:(1280,(112,100,90,80,72,64,56,48,40)),
    VERANDA:(1024,(120,104,91,80,70,60,50,44,38)),
}
BAKE={VILLA:(.005,.0028,.052,.013,.030),VERANDA:(.004,.002,.040,.010,.026)}
SURFACES={
    "house-lime":((157,147,128),.94,"stone"),
    "house-stone":((115,111,98),.95,"stone"),
    "house-floor":((124,119,104),.94,"stone"),
    "house-elm":((114,80,53),.90,"wood"),
    "house-elm-end":((99,72,50),.92,"wood"),
    "house-lattice":((111,77,47),.91,"wood"),
    "house-paper":((166,133,86),.95,"cloth"),
    "porch-tile":((74,89,94),.85,"tile"),
    "porch-wood":((125,87,57),.91,"wood"),
    "porch-stone":((131,124,109),.94,"stone"),
}
surface.MATERIALS.update(SURFACES)


def board(asset,key,bounds,role):
    x0,x1,y0,y1,z0,z1=bounds
    asset.box(key,((x0+x1)*.5,(y0+y1)*.5,(z0+z1)*.5),
              (x1-x0,y1-y0,z1-z0),role)


def standing(asset,group,tag,x,y0,y1,along,depth,z_mid,side=0,role="house-elm"):
    if side:
        limits=(side*z_mid-depth*.5,side*z_mid+depth*.5,y0,y1,x-along*.5,x+along*.5)
    else:
        limits=(x-along*.5,x+along*.5,y0,y1,z_mid-depth*.5,z_mid+depth*.5)
    board(asset,f"{group}::{tag}",limits,role)


def return_face(asset,group,frame_z,start,end,height,window=None,side=0,z_depth=.16):
    stone_top=.254
    def rail(tag,a,b,y0,y1,depth=z_depth,z=frame_z,role="house-lime"):
        standing(asset,group,tag,(a+b)*.5,y0,y1,b-a,depth,z,side,role)

    # The wall apertures consist of four genuine, closed masonry pieces.
    rail("Stone base course",start,end,0,stone_top,role="house-stone")
    if window:
        center,span,bottom,head=window
        left,right=center-span*.5,center+span*.5
        rail("Lime plaster before actual opening",start,left,stone_top,height-.10)
        rail("Lime plaster after actual opening",right,end,stone_top,height-.10)
        rail("Lime plaster below sill",left,right,stone_top,bottom)
        rail("Lime plaster above window",left,right,head,height-.10)
        rail("Pegged window sill",left,right,bottom,bottom+.065,.233,frame_z,"house-stone")
        rail("Window head beam",left,right,head-.074,head,.187,frame_z,"house-elm")
        for edge in (-1,1):
            a=edge*(span*.5-.039)+center
            rail(f"Sunken jamb {edge}",a-.039,a+.039,bottom+.066,head-.074,.184,frame_z,"house-elm")
        opening=span-.156
        paper_bottom,paper_top=bottom+.065,head-.073
        rail("Oiled paper backing in wall recess",center-opening*.5,center+opening*.5,paper_bottom,paper_top,
             .016,frame_z,"house-paper")
        for face in (-1,1):
            face_z=frame_z+face*.044
            for j in range(1,7):
                a=center-opening*.5+opening*j/7
                rail(f"Lattice {face} upright {j}",a-.013,a+.013,paper_bottom,paper_top,.033,face_z,"house-lattice")
            for j,rise in enumerate((.08,.28,.50,.72,.91)):
                y=paper_bottom+(paper_top-paper_bottom)*rise
                rail(f"Lattice {face} crossbar {j}",center-opening*.5,center+opening*.5,y-.011,y+.011,
                     .027,face_z,"house-lattice")
    else:
        for i in range(3):
            a,b=start+(end-start)*i/3,start+(end-start)*(i+1)/3
            rail(f"Continuous plaster panel {i+1}",a,b,stone_top,height-.10)
    rail("Carrying top rail",start,end,height-.10,height,.171,frame_z,"house-elm")


def villa(layout):
    dims=fields(layout,"villa")
    gallery=fields(layout,"gallery")
    w,d,floor=dims["halfWidth"],dims["halfDepth"],dims["floor"]
    wall_top=dims["wallTop"]
    limit=gallery["near"]-dims["z"]
    asset=Asset(VILLA,(2*(w+.11),wall_top,2*(d+.116)))
    for i in range(4):
        a=-w-.08+(w+.08)*i/2
        b=a+(w+.08)*.50
        for j in range(2):
            z0=-d-.08+(limit+d+.08)*j*.50
            z1=z0+(limit+d+.08)*.50
            board(asset,f"base::Floor panel {i+1}:{j+1}",(a,b,0,floor,z0,z1),"house-floor")
    for side in (-1,1):
        a,b=(-w-.08,-dims["opening"]) if side<0 else (dims["opening"],w+.08)
        # A separate bay on the right and left ends at the same doorway plane.
        group="front"
        mark=len(asset.parts)
        return_face(asset,group,d,a,b,wall_top,(side*2.93,1.34,1.10,1.93))
        for part in asset.parts[mark:]:
            part["name"]+=f" wing {side}"
        for j,center in enumerate((side*(w-.032),side*(dims["opening"]+.078))):
            standing(asset,group,f"Facade stone foot {side}:{j}",center,.150,.281,.156,.170,d,role="house-stone")
            standing(asset,group,f"Facade timber upright {side}:{j}",center,.281,wall_top-.094,.132,.181,d+.010)
    board(asset,"front::Structural doorway header",
          (-dims["opening"],dims["opening"],dims["doorHead"],wall_top,d-.091,d+.091),"house-elm")
    for key,side in (("left",-1),("right",1)):
        return_face(asset,key,w,-d+.08,d-.08,wall_top,(.02,1.11,1.04,1.87),side)
        for i,station in enumerate((-2.42,2.42)):
            standing(asset,key,f"End timber {i+1}",station,.238,wall_top-.09,.11,.171,w,side)
    return_face(asset,"rear",-d,-w-.08,w+.08,wall_top)
    for i,station in enumerate((-4.70,-1.62,1.62,4.70)):
        standing(asset,"rear",f"Timber post {i+1}",station,.24,wall_top-.09,.140,.180,-d+.008)
    return asset


def porch(layout):
    gallery=fields(layout,"gallery")
    dims=fields(layout,"villa")
    origin=dims["z"]+dims["halfDepth"]
    near,far=gallery["near"]-origin,gallery["far"]-origin
    top=gallery["top"]
    w=gallery["right"]
    half=gallery["coverHalf"]
    cap_near,cap_far=gallery["coverNear"],gallery["coverFar"]
    cap_high,cap_low=gallery["coverHigh"],gallery["coverLow"]
    asset=Asset(VERANDA,(2*half,cap_high,cap_far-cap_near))
    for i in range(5):
        a=-w+i*2*w/5
        b=a+2*w/5
        board(asset,f"frame::Porch stones {i+1}",(a,b,0,top,near,far),"porch-stone")
    pz=.60
    for i,x in enumerate((-4.50,-2.72,-1.05,1.05,2.72,4.50)):
        board(asset,f"frame::Granite socket {i+1}",(x-.070,x+.070,top,top+.062,pz-.070,pz+.070),"house-stone")
        board(asset,f"frame::Dressed post {i+1}",(x-.053,x+.053,top+.062,2.36,pz-.053,pz+.053),"porch-wood")
        board(asset,f"frame::Mortise collar {i+1}",(x-.066,x+.066,2.222,2.349,pz-.064,pz+.064),"house-elm-end")
        direction=-1 if x<0 else 1
        beam_between(asset,f"frame::Knee brace {i+1}",(x,2.129,pz),(x+direction*.285,2.312,pz),.054,.055,"porch-wood")
    board(asset,"frame::Long mortised carrying beam",(-4.94,4.94,2.307,2.369,.512,.688),"house-elm")
    board(asset,"awning::Ledger seated into front top rail",(-4.97,4.97,2.439,2.509,-.12,.064),"house-elm-end")
    for i in range(20):
        x=-4.94+i*(9.88/19)
        beam_between(asset,f"awning::Sloping rafter {i+1}",(x,2.469,-.105),(x,2.235,1.220),.046,.054,"porch-wood")
    # Continuous pitched skin shuts out the former gaps between flat rafters.
    for i in range(5):
        span=half*2/5
        a=-half+i*span
        asset.strip(f"awning::Continuous tile bay {i+1}",a,a+span,[(cap_near,cap_high),(cap_far,cap_low)],
                    .057,"porch-tile")
    board(asset,"awning::Continuous drip board",(-5.07,5.07,2.224,2.284,1.203,1.278),"house-elm-end")
    return asset


def export_grouped(path,asset,source,pictures,white=False,group_names=None):
    output=surface.GLB()
    output.d["asset"]["generator"]="Yongchang fitted courtyard architecture"
    surface.material(output,pictures)
    original=deepcopy(output.d["materials"][0])
    output.d["materials"]=[]
    nodes=[]
    geometries=[]
    for index,name in enumerate(group_names if group_names is not None else GROUPS[asset]):
        parts=[part for part in source["parts"] if part["name"].startswith(name+"::")]
        if white:
            for part in parts:
                xyz=np.asarray(part["vertices"])
                uv=[]
                for face in part["faces"]:
                    coords=surface.local_projection(xyz[list(face)])
                    uv.append((.1+.75*coords/max(coords.max(),.001)).tolist())
                part["uvs"]=uv
        data=surface.attributes(surface.prop_faces({"parts":parts}))
        attrs={key:output.acc(values,f"VEC{len(values[0])}") for key,values in data.items()}
        output.d["materials"].append(dict(original,name=name))
        geometries.append({"name":name,"primitives":[{"attributes":attrs,"material":index}]})
        nodes.append({"name":name,"mesh":index})
    output.d["meshes"]=geometries
    output.d["nodes"]=nodes
    output.d["scenes"][0]["nodes"]=list(range(len(nodes)))
    path.parent.mkdir(parents=True,exist_ok=True)
    output.save(path)


def white_stage(work):
    layout=(GAME/"HomeLayout.lua").read_text(encoding="utf-8")
    for asset in (villa(layout),porch(layout)):
        rel=PATHS[asset.name]
        write_closed_white(asset,work,rel,BAKE[asset.name])
        picture=tuple(np.tile(rgb,(8,8,1)).astype(np.uint8) for rgb in
                      ((192,184,170),(255,230,0),(128,128,255)))
        export_grouped(work.parent/"white-assets"/rel,asset.name,{"parts":asset.parts},picture,True)


def paint_details(source,base):
    for part in source["parts"]:
        role=part["role"]
        if role not in ("house-floor","house-lime","porch-stone","porch-tile"):
            continue
        for face,uv in zip(part["faces"],part["uvs"]):
            xyz=np.asarray(part["vertices"])[list(face)]
            along=np.ptp(xyz,axis=0)
            if role=="house-lime":
                if along[1]<.40:
                    continue
                axes=(np.argmax(along[[0,2]])*2,1)
            else:
                if along[0]<.17 or along[2]<.18:
                    continue
                axes=(0,2)
            uv=np.array(uv)*source["atlasSize"]
            a,b=np.linalg.lstsq(np.column_stack((uv,np.ones(len(uv)))),xyz[:,axes],rcond=None)[0].T
            x0,y0=np.floor(uv.min(0)).astype(int)-3
            x1,y1=np.ceil(uv.max(0)).astype(int)+4
            vy,vx=np.mgrid[y0:y1,x0:x1]
            u=a[0]*vx+a[1]*vy+a[2]
            v=b[0]*vx+b[1]*vy+b[2]
            broad=np.sin(u*15+np.cos(v*12))*np.cos(v*10-u*4)
            if role=="house-lime":
                splash=np.exp(-np.maximum(v-.21,0)*5.8)
                tone=splash[...,None]*np.array((-14,-12,-6))+broad[...,None]*3.7
            else:
                su,sv=(.154,.298) if role=="porch-tile" else (.51,.39)
                xline=np.minimum(u%su,su-u%su)
                zshift=np.floor(u/su)%2*sv*.5
                zline=np.minimum((v+zshift)%sv,sv-(v+zshift)%sv)
                joints=np.maximum(np.exp(-xline*85),np.exp(-zline*91)*.76)
                depth=18 if role=="porch-tile" else 28
                tone=(broad*3.2-joints*depth)[...,None]
            base[y0:y1,x0:x1]=np.clip(base[y0:y1,x0:x1].astype(float)+tone,0,255).astype(np.uint8)


def unwrap(work):
    for name,rel in PATHS.items():
        white=work.parent/"white-assets"/rel
        previous=white.read_bytes()
        maps(work,(name,),PATHS,PACK,details=paint_details,packer=pack_charts)
        model=work/name
        maps_to_use=("checker.png","orm.png")
        color,orm=[np.asarray(Image.open(model/n).convert("RGB")) for n in maps_to_use]
        normal=np.tile(np.array((128,128,255),dtype=np.uint8),(color.shape[0],color.shape[1],1))
        source=json.loads((model/"mesh.json").read_text(encoding="utf-8"))
        export_grouped(work.parent/"checker-assets"/rel,name,source,(color,orm,normal))
        white.write_bytes(previous)


def finish_stage(work):
    for name,rel in PATHS.items():
        finish(work,(name,),PATHS,(896,512,640))
        path=work.parent/"candidate-assets"/rel
        flattened=surface.GLB(path)
        images=[]
        for image in flattened.d["images"]:
            view=flattened.d["bufferViews"][image["bufferView"]]
            offset=view.get("byteOffset",0)
            raw=flattened.buf[offset:offset+view["byteLength"]]
            images.append(np.asarray(Image.open(io.BytesIO(raw)).convert("RGB")))
        source=json.loads((work/name/"mesh.json").read_text(encoding="utf-8"))
        export_grouped(path,name,source,images)


if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("stage",choices=("white","maps","finish"))
    parser.add_argument("--work",type=Path,required=True)
    args=parser.parse_args()
    {"white":white_stage,"maps":unwrap,"finish":finish_stage}[args.stage](args.work)
