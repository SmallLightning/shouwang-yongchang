"""One bamboo processional standard with a ground base and a measured grip."""

import argparse
import json
import math
from pathlib import Path

import numpy as np

from build_props import Asset, beam_between, finish, maps, surface, write_bbmodel
from build_quality_props import pin


ID="procession-standard"
PATHS={ID:"stages/standard.glb"}
UV={ID:(512,(250,225,194,168,144,120,96,80))}
GRIP_HEIGHT=.287
surface.MATERIALS.update({
    "flag-crimson": ((138,50,42),.91,"cloth"),
    "flag-dye": ((101,36,39),.94,"cloth"),
    "flag-rim": ((63,62,56),.94,"cloth"),
    "bamboo-pole": ((128,92,52),.88,"wood"),
    "dark-bamboo": ((101,76,51),.9,"wood"),
    "flag-binding": ((85,59,44),.95,"cloth"),
})


def sail(asset):
    xs=(.032,.101,.157,.251,.307,.416,.493,.549)
    fold=(.0,.012,-.002,-.036,-.030,.013,.041,.037)
    hem=(1.095,1.074,1.070,1.171,1.175,1.058,1.063,1.162)
    top=(1.662,1.655,1.651,1.645,1.645,1.645,1.653,1.659)
    n=len(xs)
    vertices=[]
    for sign in (-1,1):
        for row,t in enumerate((0,.22,.59,1)):
            for i,x in enumerate(xs):
                vertices.append((x-.29-.014*(1-t)*(i/(n-1)),hem[i]*(1-t)+top[i]*t,
                                 fold[i]*(.44+.56*(1-t))+.006*math.sin(t*math.pi)-sign*.003))
    faces=[]
    side_size=n*4
    for side in range(2):
        for row in range(3):
            for col in range(n-1):
                a=side*side_size+row*n+col
                indices=(a,a+1,a+1+n,a+n)
                if side:
                    indices=tuple(reversed(indices))
                faces.extend((indices[:3],(indices[0],indices[2],indices[3])))
    edge=list(range(n))+[j*n+n-1 for j in range(1,4)]
    edge+=list(range(4*n-2,3*n-1,-1))+[2*n,n]
    for i,j in zip(edge,edge[1:]+edge[:1]):
        faces.extend(((j,i,i+side_size),(j,i+side_size,j+side_size)))
    asset.add("Continuous dyed sailcloth",vertices,faces,"flag-crimson")


def build():
    asset=Asset(ID,(.584,1.844,.104))
    for i,(floor,top,radius) in enumerate(((0,.175,.021),(.175,.625,.018),(.625,1.133,.016),
                                           (1.133,1.641,.014),(1.641,1.800,.012))):
        pin(asset,f"Bamboo section {i+1}",(0,(floor+top)/2,0),radius,top-floor,"bamboo-pole",8)
        if i:
            pin(asset,f"Bamboo collar {i+1}",(0,floor,0),radius+.005,.025,"dark-bamboo",8)
    pin(asset,"Bound hand grip",(0,GRIP_HEIGHT,0),.027,.145,"flag-binding",8)
    pin(asset,"Capped pole toe",(0,.038,0),.030,.076,"dark-bamboo",8)
    pin(asset,"Round bronze finial",(0,1.805,0),.021,.061,"bronze",10)
    pin(asset,"Bronze finial collar",(0,1.767,0),.023,.023,"bronze",10)
    asset.box("Slim transverse flag rail",(0,1.669,.0),(.563,.027,.031),"dark-bamboo")
    for sign in (-1,1):
        beam_between(asset,f"Diagonal suspension cord {sign}",(0,1.752,0),
                     (sign*.26,1.669,0),.009,.009,"flag-binding")
    for i,x in enumerate((.052,.212,.399,.526)):
        asset.box(f"Flag tie {i+1}",(x-.29,1.663,0),(.015,.032,.041),"flag-binding")
    sail(asset)
    return asset


def paint_flag(source,base):
    size=source["atlasSize"]
    for part in source["parts"]:
        if part["role"]!="flag-crimson":
            continue
        for indices,island in zip(part["faces"],part["uvs"]):
            xy=np.array(part["vertices"])[list(indices),:2]
            if np.ptp(xy[:,0])<.014:
                continue
            uv=np.array(island)*size
            begin=np.maximum(np.floor(uv.min(0)).astype(int)-3,0)
            end=np.minimum(np.ceil(uv.max(0)).astype(int)+4,size)
            x0,y0=begin
            x1,y1=end
            dy,dx=np.indices((y1-y0,x1-x0))
            try:
                transform=np.linalg.solve(np.column_stack((uv,np.ones(3))),xy)
            except np.linalg.LinAlgError:
                continue
            x,y=(
                np.stack((dx+x0+.5,dy+y0+.5,np.ones(dx.shape)),axis=-1)@transform
            ).transpose(2,0,1)
            x+=.29
            stripe=(x<.060)|(x>.516)|(y>1.624)
            wave=(abs(y-(1.27+.020*np.cos((x-.043)*35)))<.010)
            thin=(abs(y-(1.305+.018*np.cos((x-.025)*35)))<.006)
            colors=base[y0:y1,x0:x1].astype(np.float32)
            colors[stripe]=colors[stripe]*.32+np.array([62,60,53])*.68
            colors[wave]=colors[wave]*.38+np.array([168,125,74])*.62
            colors[thin]=colors[thin]*.50+np.array([178,133,82])*.50
            base[y0:y1,x0:x1]=colors.astype(np.uint8)


if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("stage",choices=("white","maps","finish"))
    parser.add_argument("--work",type=Path,required=True)
    args=parser.parse_args()
    if args.stage=="white":
        folder=args.work/ID
        folder.mkdir(parents=True,exist_ok=True)
        art=build()
        write_bbmodel(art,folder/"white.bbmodel")
        obj=surface.Geometry()
        for part in art.parts:
            for indices in part["faces"]:
                obj.face([part["vertices"][i] for i in indices],"bfb9ae")
        model=args.work.parent/"white-assets"/PATHS[ID]
        model.parent.mkdir(parents=True,exist_ok=True)
        obj.export(model)
        (folder/"white-mesh.json").write_text(json.dumps({"id":ID,"parts":art.parts,"size":art.size,
            "bakeProfile":[.0014,.00044,.026,.0025,.007]}),encoding="utf-8")
    elif args.stage=="maps":
        maps(args.work,(ID,),PATHS,UV,paint_flag)
    else:
        finish(args.work,(ID,),PATHS)
