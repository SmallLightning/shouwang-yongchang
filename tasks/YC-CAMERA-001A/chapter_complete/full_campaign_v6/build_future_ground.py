"""Finish the existing fort apron and fill the apron-to-backdrop seam."""
import argparse
import json
from pathlib import Path

import numpy as np
from PIL import Image

from build_future_fort import GLB, ROOT
from build_surface_details import encoded


LIMITS=(-91.,-91.,91.,68.)
IMAGE_SIZE=(1536,1024)


def smooth(lo,hi,values):
    t=np.clip((values-lo)/(hi-lo),0.,1.)
    return t*t*(3-2*t)


def noise(rng,columns,rows):
    values=rng.normal(0,1,(rows,columns)).astype(np.float32)
    return np.asarray(Image.fromarray(values).resize(IMAGE_SIZE,Image.Resampling.BICUBIC))


def height(x,z):
    # No change to the traversed floor. The new earth surface is below the sills.
    outside=1-smooth(-4.35,-4.20,z)
    support=outside*.010*(1-smooth(32,50,abs(x)))*smooth(-43,-32,z)
    far=1-(1-smooth(38,83,abs(x)))*(1-smooth(27,60,z))*(1-smooth(46,88,-z))
    return -.023+support - .047*far + .10*far*np.sin(x*.12+z*.049)


def grid():
    left,near,right,far=LIMITS
    # A small structured grid keeps the distance transitions out of the cut.
    x=np.unique(np.r_[np.linspace(left,right,33),-34,-32,-12,12,32,34])
    z=np.unique(np.r_[np.linspace(near,far,33),-43,-36,-32,-4.35,-4.20,8.69,23.94,24.84])
    gx,gz=np.meshgrid(x,z)
    y=height(gx,gz)
    dz,dx=np.gradient(y,z,x)
    normal=np.stack((-dx,np.ones_like(y),-dz),axis=-1)
    normal/=np.linalg.norm(normal,axis=-1,keepdims=True)
    uv=np.stack(((gx-left)/(right-left),(gz-near)/(far-near)),axis=-1)
    index=np.arange(y.size).reshape(y.shape)
    a,b,c,d=index[:-1,:-1],index[:-1,1:],index[1:,:-1],index[1:,1:]
    faces=np.stack((a,c,b,b,c,d),axis=-1).ravel()
    xyz=np.stack((gx,y,gz),axis=-1).reshape(-1,3)
    tangent=np.stack((np.ones_like(dx),dx,np.zeros_like(dx)),axis=-1)
    tangent/=np.linalg.norm(tangent,axis=-1,keepdims=True)
    tangent=np.concatenate((tangent,-np.ones((*dx.shape,1))),axis=-1)
    return xyz,normal.reshape(-1,3),uv.reshape(-1,2),tangent.reshape(-1,4),faces


def material_maps():
    left,near,right,far=LIMITS
    w,h=IMAGE_SIZE
    x,z=np.meshgrid(left+(np.arange(w)+.5)*(right-left)/w,near+(np.arange(h)+.5)*(far-near)/h)
    rng=np.random.default_rng(1556)
    broad=noise(rng,29,27)*.85+noise(rng,65,52)*.27
    granules=noise(rng,513,381)*.46+noise(rng,233,189)*.35
    wear_shift=.56*np.sin((z+5)*.174)+.68*np.sin((z+5)*.071)+.31*broad
    half_width=1.68+.058*np.clip(-z-4.35,0,27)
    worn=1-smooth(.48,1.44,abs(x-wear_shift)/half_width)
    worn*=smooth(-44,-36,z)*(1-smooth(-4.48,-4.23,z))
    damp=np.exp(-abs(z+4.37)/2.6)*smooth(1.25,3.1,abs(x))
    dirt=broad*2.4+granules*4.9-damp*3.7
    grass=smooth(-.45,.82,broad)*(1-worn)*.88
    fog=1-(1-smooth(30,88,abs(x)))*(1-smooth(12,61,z))*(1-smooth(27,78,-z))
    coarse=np.zeros((*x.shape,3),dtype=float)
    coarse[:]=(106,104,83)
    coarse+=grass[:,:,None]*(-1,6,-3)
    coarse+=worn[:,:,None]*(11,6,2)
    coarse+=dirt[:,:,None]
    tone=coarse*(1-fog[:,:,None]*.52)+np.array((100,110,110))*fog[:,:,None]*.52
    base=Image.fromarray(np.clip(tone,0,255).round().astype(np.uint8))
    relief=.0009*broad+.0082*granules*(1-.68*worn)
    relief=np.asarray(Image.fromarray(relief.astype(np.float32)).resize((768,512),Image.Resampling.BOX))
    ny,nx=np.gradient(relief,(far-near)/512,(right-left)/768)
    normal=np.stack((-nx,-ny,np.ones_like(nx)),axis=-1)
    normal/=np.linalg.norm(normal,axis=-1,keepdims=True)
    packed=np.rint((normal*.5+.5)*255).astype(np.uint8)
    return base,packed


def build(target):
    xyz,n,uv,tan,faces=grid()
    base,normal=material_maps()
    glb=GLB()
    glb.d["asset"]["generator"]="Yongchang future-fort earth"
    glb.texture(base)
    glb.d["samplers"][0].update(magFilter=9729,minFilter=9987,wrapS=33071,wrapT=33071)
    glb.d["images"].append(encoded(normal,glb))
    glb.d["textures"].append({"source":1,"sampler":0})
    mat=glb.d["materials"][0]
    mat["doubleSided"]=False
    mat["pbrMetallicRoughness"].update(roughnessFactor=.95,metallicFactor=0)
    mat["normalTexture"]={"index":1,"scale":.83}
    glb.d["nodes"]=[{"mesh":0,"name":"Earth apron and backdrop infill"}]
    glb.d["meshes"]=[{"primitives":[{"attributes":{
        "POSITION":glb.acc(xyz,"VEC3"),"NORMAL":glb.acc(n,"VEC3"),
        "TEXCOORD_0":glb.acc(uv,"VEC2"),"TANGENT":glb.acc(tan,"VEC4")},
        "indices":glb.acc(faces,"SCALAR",5123),"material":0}]}]
    target.parent.mkdir(parents=True,exist_ok=True)
    glb.save(target)
    assert height(0,-6)<0 and height(0,-6)>-.018
    assert height(0,0)<-.018 and height(0,3)<-.018
    result={"bounds":[xyz.min(0).tolist(),xyz.max(0).tolist()],
            "triangles":len(faces)//3,"base_texture":list(base.size),
            "normal_texture":list(normal.shape[:2][::-1]),"mesh_primitives":1,
            "level_at_siege_actor_feet_H":float(height(0,-6))}
    (target.parent.parent.parent/"ground-check.json").write_text(json.dumps(result,indent=2)+"\n",encoding="utf-8")
    print(result)


if __name__=="__main__":
    cli=argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--output",type=Path,required=True)
    build(cli.parse_args().output)
