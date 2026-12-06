"""Replace three surveyed ashlar gate assemblies without moving the wall or doors."""

import argparse
from collections import deque
import json
import math
from pathlib import Path

import numpy as np

from build_props import Asset, finish, maps, surface, write_bbmodel


GATES = {
    "main-land-gate": (148.3265,25.12364,76.53885,2.87334,2),
    "side-land-gate": (34.65847,101.78217,-103.37134,2.95547,1),
    "western-land-gate": (17.32923,55.07172,176.0,3.4,1),
}
PATHS = {key:f"scene_new/land_gates/{key}.glb" for key in GATES}
ATLAS = {key:(1536,(148,132,120,108,100,92,85,76,68,60,52,45)) for key in GATES}
SURFACES = {
    "portal-ashlar": ((151,141,123),.90,"stone"),
    "portal-cool": ((139,136,123),.93,"stone"),
    "portal-warm": ((158,144,122),.93,"stone"),
    "portal-weathered": ((146,131,113),.95,"stone"),
    "portal-base": ((125,123,106),.96,"stone"),
    "portal-joint": ((111,106,92),.98,"stone"),
    "portal-lintel": ((154,143,124),.89,"stone"),
    "portal-hammered": ((142,134,114),.94,"stone"),
    "portal-cap": ((112,115,110),.90,"stone"),
    "portal-cap-light": ((124,125,114),.91,"stone"),
}
surface.MATERIALS.update(SURFACES)
stock_paint=surface.paint


def rough_stone(role,w,h,density,seed):
    rgb,orm,relief=stock_paint(role,w,h,density,seed)
    y,x=np.indices((h,w),dtype=np.float32)/density
    rng=np.random.default_rng(seed+500)
    crags=np.sin(x*33+2*np.sin(y*21))*np.cos(y*38+np.sin(x*18+seed))
    flecks=rng.random((h,w))<.082
    mineral=np.sin(x*12+y*11+np.sin(y*8))*np.sin(y*5-x*5)
    rgb=np.clip(rgb.astype(np.float32)+(crags*3.7+mineral*4.3-flecks*7)[:,:,None],0,255)
    relief+=(crags*.23-flecks*.11).astype(np.float32)
    return rgb.astype(np.uint8),orm,relief


surface.paint=rough_stone


def connected_in_window(local,width):
    within=(abs(local[:,:,0]).max(1)<1.62)&(abs(local[:,:,2]).max(1)<width/2+1.28)
    points={}
    faces={}
    for index in np.flatnonzero(within):
        corners=[tuple(v) for v in np.round(local[index],4)]
        faces[index]=corners
        for key in corners:
            points.setdefault(key,[]).append(index)
    seen=set()
    for index in faces:
        if index in seen:
            continue
        group=[]
        scan=deque([index])
        seen.add(index)
        while scan:
            current=scan.popleft()
            group.append(current)
            for vertex in faces[current]:
                for other in points[vertex]:
                    if other not in seen:
                        seen.add(other)
                        scan.append(other)
        yield group


def to_local(corners,gate):
    x,z,yaw,_,_=gate
    delta=corners-[x,0,z]
    sn,cs=math.sin(math.radians(yaw)),math.cos(math.radians(yaw))
    return np.stack((cs*delta[...,0]-sn*delta[...,2],delta[...,1],
                     sn*delta[...,0]+cs*delta[...,2]),axis=-1)


def component_profiles(mesh):
    result={}
    for name,gate in GATES.items():
        _,_,_,width,material=gate
        matches=[]
        for primitive in mesh.d["meshes"][0]["primitives"]:
            if primitive["material"]!=material:
                continue
            indices=mesh.read(primitive["indices"]).reshape(-1,3)
            local=to_local(mesh.read(primitive["attributes"]["POSITION"])[indices],gate)
            parts={}
            for group in connected_in_window(local,width):
                if len(group)!=36:
                    continue
                part=local[group].reshape(-1,3)
                min_y,max_y=part[:,1].min(),part[:,1].max()
                centre_z=part[:,2].mean()
                if min_y<.005 and 2.695<max_y<2.71 and abs(centre_z)>width/2:
                    kind="jamb-negative" if centre_z<0 else "jamb-positive"
                elif 2.64<min_y<2.66 and 3.04<max_y<3.06:
                    kind="lintel"
                elif 3.072<min_y<3.09 and 3.41<max_y<3.43:
                    kind="coping"
                else:
                    continue
                if kind in parts:
                    raise ValueError(f"{name}: multiple matches for {kind}")
                parts[kind]=(group,part)
            matches.append((primitive,parts))
        if len(matches)!=1 or set(matches[0][1])!={"jamb-negative","jamb-positive","lintel","coping"}:
            raise ValueError(f"{name}: source masonry components changed")
        result[name]=matches[0]
    return result


def footprint(vertices):
    # Recover the actual orthogonal stone axes from the top ring.
    section=vertices[vertices[:,1]>vertices[:,1].max()-.012][:,[0,2]]
    points=np.unique(np.round(section,4),axis=0)
    directions=[]
    for i,a in enumerate(points):
        for b in points[i+1:]:
            delta=b-a
            length=np.linalg.norm(delta)
            if length>.13:
                angle=math.atan2(delta[1],delta[0])%(math.pi*.5)
                directions.append(angle)
    basis=[]
    for angle in directions:
        if angle>math.pi*.25:
            angle-=math.pi*.5
        front=np.array([math.cos(angle),math.sin(angle)])
        across=np.array([-front[1],front[0]])
        projected=vertices[:,[0,2]]@np.array([front,across]).T
        lo,hi=projected.min(0),projected.max(0)
        basis.append((np.prod(hi-lo),angle,lo,hi,front,across))
    _,angle,lo,hi,front,across=min(basis,key=lambda item:item[0])
    return front,across,lo,hi,angle


def build_portal(name,parts):
    cap=parts["coping"][1]
    asset=Asset(name,(float(np.ptp(cap[:,0])),3.42,float(np.ptp(cap[:,2]))))
    palette=("portal-ashlar","portal-cool","portal-warm","portal-ashlar","portal-weathered")
    blocks={}

    def add(label,kind,base,top,share_x=(0.,1.),share_z=(0.,1.),inset=.0,role="portal-ashlar",joint=0.):
        front,across,lo,hi,_=blocks[kind]
        width=hi-lo
        x0=lo[0]+share_x[0]*width[0]+inset+joint
        x1=lo[0]+share_x[1]*width[0]-inset-joint
        z0=lo[1]+share_z[0]*width[1]+inset+joint
        z1=lo[1]+share_z[1]*width[1]-inset-joint
        temp=Asset(label,())
        temp.box(label,((x0+x1)/2,(base+top)/2,(z0+z1)/2),(x1-x0,top-base,z1-z0),role)
        part=temp.parts[0]
        points=[]
        for x,y,z in part["vertices"]:
            pair=x*front+z*across
            points.append((float(pair[0]),y,float(pair[1])))
        asset.add(label,points,part["faces"],role)

    for kind,(_,vertices) in parts.items():
        blocks[kind]=footprint(vertices)
    for k,kind in enumerate(("jamb-negative","jamb-positive")):
        add(f"Bonded core {k}",kind,.0,2.67,inset=.025,role="portal-joint")
        for row,(y,h) in enumerate(((0,.265),(.265,.328),(.593,.356),(.949,.332),
                                    (1.281,.365),(1.646,.343),(1.989,.352),(2.341,.359))):
            runs=(0,.54,1) if row%2==0 else (0,.33,.69,1)
            cross=(0,.42,1) if row%2==0 else (0,.60,1)
            for i,x in enumerate(zip(runs,runs[1:])):
                for j,z in enumerate(zip(cross,cross[1:])):
                    role="portal-base" if row==0 else palette[(k*2+row+i*2+j)%len(palette)]
                    add(f"Pier {k+1} course {row+1} stone {i+1}.{j+1}",kind,
                        y+(.003 if row else 0),y+h-.003,x,z,joint=.004,role=role)
        add(f"Lintel seat {k}",kind,2.681,2.701,inset=.01,role="portal-hammered")
    add("Set lintel body","lintel",2.65,3.081,inset=.027,role="portal-lintel")
    add("Lintel soffit edge","lintel",2.65,2.715,inset=.005,role="portal-hammered")
    add("Lintel upper bearing","lintel",3.009,3.082,inset=.003,role="portal-hammered")
    add("Deep cap mortar backing","coping",3.075,3.400,inset=.027,role="portal-joint")
    for lo,hi,label,inset,roles in (
        (3.075,3.146,"Lower sloping drip course",.008,("portal-cap","portal-cap-light")),
        (3.148,3.318,"Cap bed course",.037,("portal-cap","portal-cool","portal-cap")),
        (3.321,3.419,"Upper coping slabs",.002,("portal-cap-light","portal-cap","portal-cool")),
    ):
        cuts=(0,.18,.34,.51,.71,.86,1) if lo<3.2 else (0,.14,.283,.46,.64,.815,1)
        for i,z in enumerate(zip(cuts,cuts[1:])):
            add(f"{label} {i+1} face A","coping",lo,hi,(0,.47),z,inset,roles[i%len(roles)],.005)
            add(f"{label} {i+1} face B","coping",lo,hi,(.47,1),z,inset,roles[(i+1)%len(roles)],.005)
    return asset


def prepare(source,work):
    original=surface.GLB(source)
    profiles=component_profiles(original)
    removed={}
    masks={}
    for key,(primitive,parts) in profiles.items():
        folder=work/key
        folder.mkdir(parents=True,exist_ok=True)
        asset=build_portal(key,parts)
        write_bbmodel(asset,folder/"white.bbmodel")
        geometry=surface.Geometry()
        for part in asset.parts:
            for face in part["faces"]:
                geometry.face([part["vertices"][i] for i in face],"bfb9ae")
        output=work.parent/"white-assets"/PATHS[key]
        output.parent.mkdir(parents=True,exist_ok=True)
        geometry.export(output)
        (folder/"white-mesh.json").write_text(json.dumps({"id":key,"parts":asset.parts,
            "size":asset.size,"bakeProfile":[.012,.0044,.085,.027,.049]}),encoding="utf-8")
        ids={i for group,_ in parts.values() for i in group}
        detached=masks.setdefault(primitive["material"],set())
        if len(ids)!=144 or detached & ids:
            raise ValueError(f"{key}: invalid detachment")
        detached.update(ids)
        removed[key]={kind:{"triangles":len(group),
                            "extent":[p.min(0).tolist(),p.max(0).tolist()],
                            "orientation_deg_relative_to_leaf":math.degrees(footprint(p)[-1])}
                      for kind,(group,p) in parts.items()}
    destination=work.parent/"candidate-assets/stages/fort.glb"
    destination.parent.mkdir(parents=True,exist_ok=True)
    for primitive in original.d["meshes"][0]["primitives"]:
        remove=masks.get(primitive["material"])
        if remove:
            indices=original.read(primitive["indices"]).reshape(-1,3)
            selected=np.ones(len(indices),dtype=bool)
            selected[list(remove)]=False
            keep=indices[selected].ravel()
            accessor=original.acc(keep,"SCALAR",5125 if keep.max()>65535 else 5123)
            primitive["indices"]=accessor
            original.d["bufferViews"][original.d["accessors"][accessor]["bufferView"]]["target"]=34963
    original.save(destination)
    (work.parent/"detachment.json").write_text(json.dumps(removed,indent=2),encoding="utf-8")


if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("stage",choices=("white","maps","finish"))
    parser.add_argument("--work",type=Path,required=True)
    parser.add_argument("--source",type=Path)
    args=parser.parse_args()
    if args.stage=="white":
        if args.source is None:
            parser.error("--source is required for white")
        prepare(args.source,args.work)
    elif args.stage=="maps":
        maps(args.work,tuple(PATHS),PATHS,ATLAS,lambda _source,_base:None)
    else:
        finish(args.work,tuple(PATHS),PATHS)
