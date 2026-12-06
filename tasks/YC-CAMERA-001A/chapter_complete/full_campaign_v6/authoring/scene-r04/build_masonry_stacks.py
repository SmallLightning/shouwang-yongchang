"""Build and batch the dressed stone loads in the two worksite stages."""
import argparse
from collections import Counter
import json
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw

from build_props import Asset, finish, maps, surface, write_bbmodel


ID="worksite-dressed-stone"
PATHS={ID:"scene_new/worksite-dressed-stone.glb"}
CENTRES=((27.83,87.01),(31.33,89.11))
STAGES=("works","raised")
surface.MATERIALS.update({
    "ashlar-honey":((153,147,130),.95,"stone"),
    "ashlar-cool":((146,145,132),.94,"stone"),
    "ashlar-warm":((152,144,126),.95,"stone"),
    "ashlar-dark":((143,138,125),.95,"stone"),
    "pallet-oak":((105,80,55),.93,"wood"),
})


def brick(asset,name,xmin,xmax,z,y,height,width,corner,role):
    x=(xmax+xmin)/2
    a=(xmax-xmin)/2
    b=width/2
    # Unequal corner cuts across courses keep each hand-dressed piece distinct.
    c,d=corner,corner*.66
    ring=[(-a+c,-b),(a-d,-b),(a,-b+d),(a,b-c),(a-c,b),(-a+d,b),(-a,b-d),(-a,-b+c)]
    levels=((y,.958),(y+.017,1.0),(y+height-.019,1.0),(y+height,.942))
    points=[(x+u*s,h,z+v*s) for h,s in levels for u,v in ring]
    faces=[tuple(range(8)),tuple(reversed(range(24,32)))]
    for row in range(3):
        l=row*8
        for j in range(8):
            k=(j+1)%8
            faces.append((l+j,l+j+8,l+k+8,l+k))
    asset.add(name,points,faces,role)


def model():
    asset=Asset(ID,(1.86,.62,.83))
    for i,z in enumerate((-.307,0,.307)):
        asset.box(f"Longitudinal sleeper {i+1}",(0,.023,z),(1.82,.046,.092),"pallet-oak")
    roles=("ashlar-honey","ashlar-cool","ashlar-warm","ashlar-dark")
    edges=(
        ((-.924,-.301,.298,.923),(-.923,-.324,.314,.917)),
        ((-.905,-.263,.330,.913),(-.912,-.338,.268,.918)),
    )
    for layer in range(2):
        base,height=(.046,.274) if not layer else (.320,.298)
        for row,z in enumerate((-.205,.205)):
            for c in range(3):
                x0,x1=edges[layer][row][c:c+2]
                brick(asset,f"Course {layer+1} row {row+1} ashlar {c+1}",x0+.004,x1-.004,z,
                      base,height,.402 if not layer else .394,.022+.003*((2*c+row+layer)%4),
                      roles[(c+2*row+layer)%len(roles)])
    return asset


def white(work):
    asset=model()
    folder=work/ID
    folder.mkdir(parents=True,exist_ok=True)
    (work.parent/"white-assets"/PATHS[ID]).parent.mkdir(parents=True,exist_ok=True)
    for part in asset.parts:
        edges=Counter(tuple(sorted((face[i-1],v))) for face in part["faces"] for i,v in enumerate(face))
        if any(n!=2 for n in edges.values()):
            raise ValueError(f"Open masonry component: {part['name']}")
    write_bbmodel(asset,folder/"white.bbmodel")
    data={"id":ID,"size":asset.size,"parts":asset.parts,"bakeProfile":(.009,.0026,.024,.016,.035)}
    (folder/"white-mesh.json").write_text(json.dumps(data),encoding="utf-8")


def paint_dresser_marks(source,base):
    mask=Image.new("L",(base.shape[1],base.shape[0]))
    draw=ImageDraw.Draw(mask)
    for i,part in enumerate(source["parts"]):
        if not part["role"].startswith("ashlar"):
            continue
        for j,(face,uv) in enumerate(zip(part["faces"],part["uvs"])):
            points=np.asarray([part["vertices"][k] for k in face])
            if len(face)!=4 or np.ptp(points[:,1])<.21 or (i+2*j)%4>1:
                continue
            a,b,c,d=np.asarray(uv)*mask.size
            for mark in range(3):
                v=.21+mark*.061
                left,right=a*(1-v)+b*v,d*(1-v)+c*v
                start=left+(right-left)*(.11+.023*((i+mark)%3))
                end=start+(right-left)*(.13+mark*.03)
                draw.line((tuple(start),tuple(end)),fill=151,width=1)
    relief=np.asarray(mask,dtype=np.float32)/255
    base[:]=np.rint(base*(1-.22*relief[:,:,None])).astype(np.uint8)


def remove_original(glb):
    primitive,=glb.d["meshes"][0]["primitives"]
    index=glb.d["accessors"][primitive["indices"]]
    view=glb.d["bufferViews"][index["bufferView"]]
    ids=glb.read(primitive["indices"]).reshape(-1,3)
    positions=glb.read(primitive["attributes"]["POSITION"])[ids]
    lo,hi=positions.min(1),positions.max(1)
    selected=np.zeros(len(ids),dtype=bool)
    counts=[]
    for x,z in CENTRES:
        mask=((lo>=(x-.931,-.0002,z-.416))&(hi<=(x+.931,.621,z+.416))).all(1)
        counts.append(int(mask.sum()))
        selected|=mask
    if counts!=[336,336] or index.get("byteOffset",0) or view.get("byteStride") or view["byteLength"]!=ids.nbytes:
        raise ValueError(f"Construction batch layout changed: {counts}")
    keep=ids[~selected].flatten()
    start=view.get("byteOffset",0)
    glb.buf[start:start+keep.nbytes]=keep.tobytes()
    view["byteLength"]=keep.nbytes
    index.update(count=len(keep),min=[int(keep.min())],max=[int(keep.max())])
    return counts


def pack(work,mode):
    root=work.parent
    output=root/mode
    material_folder=work/ID
    mesh=surface.GLB(output/PATHS[ID])
    primitive,=mesh.d["meshes"][0]["primitives"]
    attributes={}
    for key,acc in primitive["attributes"].items():
        a=mesh.read(acc)
        if key=="POSITION":
            attributes[key]=np.concatenate([a+[x,0,z] for x,z in CENTRES])
        else:
            attributes[key]=np.tile(a,(len(CENTRES),1))
    orm=np.asarray(Image.open(material_folder/"orm.png").convert("RGB"))
    if mode=="white-assets":
        color=np.asarray(Image.open(material_folder/"checker.png").convert("RGB"))
        normal=np.full_like(color,(128,128,255))
    else:
        color,normal=[np.asarray(Image.open(material_folder/f"{tag}.png").convert("RGB"))
                      for tag in ("basecolor","normal")]
    report={}
    for phase in STAGES:
        path=f"stages/{phase}.glb"
        stage=surface.GLB(root/"before-assets"/path)
        report[phase]=remove_original(stage)
        previous_samplers=stage.d.get("samplers",[])
        first_texture=len(stage.d.get("textures",[]))
        material=surface.material(stage,(color,orm,normal))
        stage.d["samplers"]=previous_samplers+stage.d["samplers"]
        for t in stage.d["textures"][first_texture:]:
            t["sampler"]+=len(previous_samplers)
        stage.d["meshes"][0]["primitives"].append({"attributes":{
            key:stage.acc(a,f"VEC{a.shape[1]}") for key,a in attributes.items()},"material":material})
        target=output/path
        target.parent.mkdir(parents=True,exist_ok=True)
        stage.save(target)
    (root/f"{mode}-detachment.json").write_text(json.dumps(report,indent=2),encoding="utf-8")


if __name__=="__main__":
    cli=argparse.ArgumentParser(description=__doc__)
    cli.add_argument("stage",choices=("white","maps","finish"))
    cli.add_argument("--work",type=Path,required=True)
    args=cli.parse_args()
    if args.stage=="white":
        white(args.work)
    elif args.stage=="maps":
        maps(args.work,(ID,),PATHS,{ID:(768,(135,120,100,90,75,60,48))},paint_dresser_marks)
        pack(args.work,"white-assets")
    else:
        finish(args.work,(ID,),PATHS)
        pack(args.work,"candidate-assets")
