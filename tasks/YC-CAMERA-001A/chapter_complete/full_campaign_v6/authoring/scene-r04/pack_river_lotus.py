"""Replace the floating legacy lotus geometry and retain the rest of the river batch."""
import argparse
from copy import deepcopy
import json
import math
from pathlib import Path
import re
import sys

import numpy as np

from finish_riverbank_transition import RiverProfile, surface, GAME
from pack_shore_stones import attach_material, attribute_ids, indices, vertices

RELATIVE=Path("v6models/river-far.glb")
VESSEL=Path("v2models/MIL-ENEMY-BOAT-01.glb")
RIVER=Path("quality_models/river.glb")
XZ=[0,2]


def srgb(hex_color):
    a=np.frombuffer(bytes.fromhex(hex_color),dtype="u1")/255.
    return ((a+.055)/1.055)**2.4


def legacy_lotus(model, primitive):
    attrs=vertices(model,primitive)
    faces=indices(model,primitive)
    colors=attrs["COLOR_0"][faces]
    leaf=np.isclose(colors,srgb("679573"),atol=2.e-6).all(axis=(1,2))
    flower=np.isclose(colors,srgb("dec1ae"),atol=2.e-6).all(axis=(1,2))
    tip=attrs["POSITION"][faces[leaf,0]]
    centers,counts=np.unique(tip,axis=0,return_counts=True)
    assert len(centers)==26 and np.all(counts==6) and int(flower.sum())==26*60
    assert np.allclose(centers[:,1],.10,atol=1.e-7)
    kept=faces[~(leaf|flower)]
    used, compact=np.unique(kept,return_inverse=True)
    return centers, {k:v[used] for k,v in attrs.items()}, compact.reshape(-1,3)


def library_parts(model):
    data={}
    for node in model.d["nodes"]:
        assert "matrix" not in node and "translation" not in node and "rotation" not in node
        part,=model.d["meshes"][node["mesh"]]["primitives"]
        data[node["name"]]=(vertices(model,part),indices(model,part))
    assert set(data)=={"leaf_main","leaf_small","petals","pod","stem_flower","bud","stem_bud"}
    return data


def centerline():
    text=(GAME/"RiverTrack.lua").read_text(encoding="utf8")
    coords=re.findall(r"\{(-?\d+(?:\.\d+)?),(-?\d+(?:\.\d+)?)\}",text)
    xyz=np.asarray(coords,dtype=float)
    assert len(xyz)>240
    return xyz


def straight_track(track):
    yaw=np.arctan2(np.diff(track[:,0]),np.diff(track[:,1]))
    progression=np.arange(11)/11.
    xyz=(track[:-1,None]+np.diff(track,axis=0)[:,None]*progression[None,:,None]).reshape(-1,2)
    forward=np.column_stack((xyz,np.repeat(yaw,len(progression))))
    return np.concatenate((forward,forward+[0,0,math.pi]))


def hull_box(asset_path):
    model=surface.GLB(asset_path)
    positions=np.concatenate([vertices(model,p)["POSITION"] for m in model.d["meshes"] for p in m["primitives"]])
    return positions.min(0)[XZ],positions.max(0)[XZ]


def swept_clearance(points, poses, lo, hi):
    relative=points[None,:,:]-poses[:,None,:2]
    cos=np.cos(poses[:,2])[:,None]
    sin=np.sin(poses[:,2])[:,None]
    x,z=relative.transpose(2,0,1)
    lx,lz=cos*x-sin*z,sin*x+cos*z
    # Each projected plant is contained by these extrema. This is a conservative bound.
    approach_low=np.column_stack((lx.min(1),lz.min(1)))
    approach_high=np.column_stack((lx.max(1),lz.max(1)))
    gaps=np.maximum(lo-approach_high,approach_low-hi)
    distance=np.linalg.norm(np.maximum(gaps,0),axis=1)
    overlap=gaps.max(1)<0
    distance[overlap]=gaps.max(1)[overlap]
    return float(distance.min())


def nearest_track(center,track):
    ends=np.diff(track,axis=0)
    location=center-track[:-1]
    u=np.clip(np.sum(location*ends,axis=1)/(ends**2).sum(1),0,1)
    line=track[:-1]+ends*u[:,None]
    return line[np.argmin(np.linalg.norm(line-center,axis=1))]


FLOWERS={0,6,10,15,20,23}
BUDS={0,4,7,12,18,25}


def arrangement(i):
    names=["leaf_main"]
    if i%3==0 or i in (6,25):
        names.append("leaf_small")
    if i in FLOWERS:
        names+=["stem_flower","petals","pod"]
    if i in BUDS:
        names+=["stem_bud","bud"]
    return names


def grow(centers, parts, water, poses):
    channel=centerline()
    routes=straight_track(channel)
    lo,hi=hull_box(GAME/VESSEL)
    skiff_lo,skiff_hi=hull_box(GAME/"quality_models/moored-skiff.glb")
    # The native DockBerth positions the landing boat at yaw zero.
    skiff=np.array([[49.8,51.18,0.]])
    profile=RiverProfile(GAME/RIVER)
    rng=np.random.default_rng(1556)
    chunks,faces,log=[],[],[]
    total=0
    for i,original in enumerate(centers):
        center=original[XZ]
        away=center-nearest_track(center,channel)
        angle=-math.atan2(away[1],away[0])+rng.uniform(-.42,.42)
        scale=rng.uniform(.87,1.04)
        if i==0: scale=1.02
        co,si=math.cos(angle),math.sin(angle)
        basis=np.array(((co,0,si),(0,1,0),(-si,0,co)))
        names=arrangement(i)
        local=np.concatenate([parts[key][0]["POSITION"] for key in names])
        height=water+.0016
        offset=np.zeros(2)
        local=local @ basis.T*scale
        direction=away/np.linalg.norm(away)
        for step in range(29):
            offset=direction*(step*.06)
            root=center+offset
            assembled=local+np.array([root[0],height,root[1]])
            min_channel=-float(profile.edge(assembled[:,0],assembled[:,2]).max())
            moving=swept_clearance(assembled[:,XZ],routes,lo,hi)
            dock=swept_clearance(assembled[:,XZ],skiff,skiff_lo,skiff_hi)
            live_clearance=(min(moving,dock) if poses is None
                            else swept_clearance(assembled[:,XZ],poses,lo,hi))
            if min_channel>.06 and moving>.09 and dock>.09 and live_clearance>.08:
                break
        else:
            raise ValueError(f"No navigable planting position near group {i}: {moving:.3f}, {dock:.3f}, {live_clearance:.3f}")
        record={"group":i,"x":float(root[0]),"z":float(root[1]),"members":names,
                "scale":round(scale,5),"angle":round(math.degrees(angle),5),
                "planting_shift_H":round(float(np.linalg.norm(offset)),5),
                "channel_margin_H":round(min_channel,5),"route_corridor_H":round(moving,5),"skiff_H":round(dock,5)}
        if poses is not None:
            record["native_hull_margin_H"]=round(live_clearance,5)
        log.append(record)
        for name in names:
            data,tri=parts[name]
            v=data["POSITION"] @ basis.T*scale + [root[0],height,root[1]]
            if name=="leaf_main":
                assert v[:,1].min()<water and v[:,1].max()>water+.01
                record["blade_min_H"]=round(float(v[:,1].min()-water),5)
                record["blade_max_H"]=round(float(v[:,1].max()-water),5)
            if name.startswith("stem"):
                assert v[:,1].min()<water and v[:,1].max()>water+.1
            tint=np.clip(rng.uniform(.88,1.03),0,1)
            tangent=np.column_stack((data["TANGENT"][:,:3] @ basis.T,data["TANGENT"][:,3]))
            chunks.append({"POSITION":v,"NORMAL":data["NORMAL"] @ basis.T,
                           "TANGENT":tangent,"TEXCOORD_0":data["TEXCOORD_0"],
                           "COLOR_0":np.tile((tint,tint,tint),(len(v),1))})
            faces.append(tri+total)
            total+=len(v)
    return {key:np.concatenate([v[key] for v in chunks]) for key in chunks[0]},np.concatenate(faces),log


def pack(source, library, output, poses):
    original=surface.GLB(source)
    mesh,=original.d["meshes"]
    primitive,=mesh["primitives"]
    centers, preserved, keep=legacy_lotus(original,primitive)
    glb=surface.GLB(library)
    water_model=surface.GLB(GAME/RIVER)
    water_face,=water_model.d["meshes"][0]["primitives"]
    water=vertices(water_model,water_face)["POSITION"][:,1]
    assert np.ptp(water)<1.e-7
    water=float(water[0])
    lotus, planted, placements=grow(centers,library_parts(glb),water,poses)
    packed=surface.GLB()
    packed.d["extensionsUsed"]=deepcopy(original.d["extensionsUsed"])
    packed.d["materials"]=deepcopy(original.d["materials"])
    packed.d["nodes"]=deepcopy(original.d["nodes"])
    material=attach_material(packed,glb)
    packed.d["meshes"]=[{"primitives":[
        {"material":0,"attributes":attribute_ids(packed,preserved),"indices":packed.acc(keep,"SCALAR",5123)},
        {"material":material,"attributes":attribute_ids(packed,lotus),"indices":packed.acc(planted,"SCALAR",5123)}
    ]}]
    output.parent.mkdir(parents=True,exist_ok=True)
    packed.save(output)
    check=surface.GLB(output)
    old,new=check.d["meshes"][0]["primitives"]
    assert np.array_equal(indices(check,old),keep)
    assert np.array_equal(indices(check,new),planted)
    for key,val in vertices(check,old).items(): assert np.array_equal(val,preserved[key])
    assert check.d["materials"][0]==original.d["materials"][0]
    return {"groups":len(placements),"original_river_dressing_triangles":len(indices(original,primitive)),
            "original_lotus_triangles":len(indices(original,primitive))-len(keep),"new_lotus_triangles":len(planted),
            "preserved_dressing_triangles":len(keep),"draws":2,"water_Y_H":water,"placements":placements}


def load_poses(path):
    data=np.loadtxt(path,delimiter="\t",skiprows=1,usecols=(1,2,3))
    data[:,2]=np.radians(data[:,2])
    return data


if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--source",type=Path,default=GAME/RELATIVE)
    parser.add_argument("--library",type=Path,required=True)
    parser.add_argument("--output",type=Path,required=True)
    parser.add_argument("--poses",type=Path)
    args=parser.parse_args()
    assert args.source.resolve()!=args.output.resolve()
    proof=pack(args.source,args.library,args.output,load_poses(args.poses) if args.poses else None)
    (args.output.parent.parent.parent/"lotus-placement.json").write_text(json.dumps(proof,indent=2)+"\n",encoding="utf8")
    print({key:v for key,v in proof.items() if key!="placements"})
    print("Minimum XZ bank, route and skiff margins:",
          *(min(i[key] for i in proof["placements"]) for key in ("channel_margin_H","route_corridor_H","skiff_H")))
