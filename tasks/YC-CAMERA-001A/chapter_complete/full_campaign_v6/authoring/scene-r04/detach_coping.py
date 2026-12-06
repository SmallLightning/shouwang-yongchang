"""Remove the two verified water-gate arch assemblies from the detailed fort."""

import argparse
import math
from pathlib import Path
import sys

import numpy as np

sys.path.insert(0,str(Path(__file__).resolve().parents[5]/"YC-012A/tools"))
from glb import GLB


GATES=((13.68992,77.78034,177.37359,14.88215),(162.05495,53.27433,19.48614,14.64855))


def arch_boxes(across,height,along,width):
    select=np.zeros(len(across),dtype=bool)
    swell=.009
    for i in range(16):
        u,v=math.pi*i/16,math.pi*(i+1)/16
        a,b=-(width+.30)*math.cos(u)/2,-(width+.30)*math.cos(v)/2
        ya,yb=.42+2.24*math.sin(u),.42+2.24*math.sin(v)
        run,rise=b-a,yb-ya
        heading=math.atan2(rise,run)
        d=along-(a+b)/2
        y=height-(ya+yb)/2
        w=math.hypot(run,rise)
        for box,half in (
            ((d*math.cos(heading)+y*math.sin(heading),-d*math.sin(heading)+y*math.cos(heading),across),
             ((w+.03)/2,.19,.925)),
            ((d,height-(3.06+max(ya,yb))/2,across),
             ((run+.02)/2,(3.06-max(ya,yb))/2,.805)),
        ):
            delta=np.abs(np.stack(box,axis=-1))-half
            select|=np.all(delta<=swell,axis=(1,2))&np.any(np.all(np.abs(delta)<swell,axis=1),axis=1)
    return select


def detach(source,destination):
    mesh=GLB(source)
    counts=np.zeros(len(GATES),dtype=np.int32)
    arch_counts=np.zeros(len(GATES),dtype=np.int32)
    for primitive in mesh.d["meshes"][0]["primitives"]:
        indices=mesh.read(primitive["indices"]).reshape(-1,3)
        position=mesh.read(primitive["attributes"]["POSITION"])
        corners=position[indices]
        remove=np.zeros(len(indices),dtype=bool)
        for i,(x,z,angle,width) in enumerate(GATES):
            local=corners-[x,0,z]
            yaw=np.deg2rad(angle)
            x_local=np.cos(yaw)*local[:,:,0]-np.sin(yaw)*local[:,:,2]
            z_local=np.sin(yaw)*local[:,:,0]+np.cos(yaw)*local[:,:,2]
            matches=(abs(x_local).max(1)<=1.105)&(abs(z_local).max(1)<=width/2+1.13)
            matches&=(corners[:,:,1].min(1)>=3.076)&(corners[:,:,1].max(1)<=3.424)
            counts[i]+=matches.sum()
            arches=arch_boxes(x_local,corners[:,:,1],z_local,width)
            arch_counts[i]+=arches.sum()
            remove|=matches|arches
        if remove.any():
            keep=indices[~remove].ravel()
            accessor=mesh.acc(keep,"SCALAR",5125 if keep.max()>65535 else 5123)
            primitive["indices"]=accessor
            mesh.d["bufferViews"][mesh.d["accessors"][accessor]["bufferView"]]["target"]=34963
    if counts.tolist()!=[36,36]:
        raise ValueError(f"Expected two known 36-triangle coping blocks, found {counts.tolist()}")
    if arch_counts.tolist()!=[1136,1136]:
        raise ValueError(f"Expected two known 1136-triangle arches, found {arch_counts.tolist()}")
    destination.parent.mkdir(parents=True,exist_ok=True)
    mesh.save(destination)


if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source",type=Path)
    parser.add_argument("destination",type=Path)
    options=parser.parse_args()
    detach(options.source,options.destination)
