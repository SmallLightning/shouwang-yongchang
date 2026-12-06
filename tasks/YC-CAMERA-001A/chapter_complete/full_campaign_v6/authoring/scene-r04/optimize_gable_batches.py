"""Project the restored gable details onto fitted, low-cost distant panels."""
import argparse
import json
from pathlib import Path

import numpy as np
from PIL import Image

from restore_gable_panels import GAME, GLB, GROUPS, IMAGE_KEYS, MAP_FIXTURE, STRUCTURES, RoofAtlas, compact, indices, surface


BATCHES = ("tactical-scene", *GROUPS)
PADDING = 3


def area(a,b):
    return a[...,0]*b[...,1]-a[...,1]*b[...,0]


def sample(images,uv):
    """Bilinear interpolation in the same top-left UV convention as the runtime."""
    w,h=images[0].size
    xy=np.clip(uv*[w,h]-.5,0,[w-1,h-1])
    start=xy.astype(int)
    end=np.minimum(start+1,[w-1,h-1])
    tx,ty=(xy-start).T[:,:,None]
    x0,y0=start.T
    x1,y1=end.T
    result=[]
    for image in images:
        p=np.asarray(image,dtype=np.float32)
        a=p[y0,x0]*(1-tx)+p[y0,x1]*tx
        b=p[y1,x0]*(1-tx)+p[y1,x1]*tx
        result.append(a*(1-ty)+b*ty)
    return result


def fill_edges(tiles,covered):
    """Fill the texels nearest the outline before the batch atlas adds its gutter."""
    for _ in range(2*PADDING):
        for dy,dx in ((0,1),(0,-1),(1,0),(-1,0)):
            shift=np.roll(covered,(dy,dx),axis=(0,1))
            if dy==1:
                shift[0]=False
            elif dy==-1:
                shift[-1]=False
            if dx==1:
                shift[:,0]=False
            elif dx==-1:
                shift[:,-1]=False
            take=shift & ~covered
            for tile in tiles:
                tile[take]=np.roll(tile,(dy,dx),axis=(0,1))[take]
            covered |= take


def project(side,axis,across,stations,model,images,size):
    width,height=size,size//2
    x0,x1=stations[:,0].min(),stations[:,0].max()
    y0,y1=stations[:,1].min(),stations[:,1].max()
    y,x=np.indices((height,width),dtype=float)
    screen=np.stack((x0+(x+.5-PADDING)/(width-2*PADDING)*(x1-x0),
                     y1-(y+.5-PADDING)/(height-2*PADDING)*(y1-y0)),axis=2)
    positions=model["POSITION"].reshape(-1,3,3)
    inward=positions[:,:,axis]*side
    active=np.nonzero(inward.min(axis=1)>0)[0]
    visible=np.full((height,width),-np.inf)
    uv=np.zeros((height,width,2))
    chosen=np.zeros((height,width),dtype=int)
    for i in active:
        tri=positions[i][:,[across,1]]
        e1,e2=tri[1:]-tri[0]
        determinant=area(e1,e2)
        if abs(determinant)<1e-10:
            continue
        local=screen-tri[0]
        s=area(local,e2)/determinant
        t=area(e1,local)/determinant
        depth=inward[i,0]+s*(inward[i,1]-inward[i,0])+t*(inward[i,2]-inward[i,0])
        hit=(np.minimum(s,t)>=-1e-8)&(s+t<=1+1e-8)&(depth>visible)
        if hit.any():
            visible[hit]=depth[hit]
            chosen[hit]=i
            a,b,c=model["TEXCOORD_0"].reshape(-1,3,2)[i]
            uv[hit]=a+s[hit,None]*(b-a)+t[hit,None]*(c-a)

    valid=np.isfinite(visible)
    assert valid.any()
    colour,orm,tangent_normal=sample(images,uv[valid])
    triangle=chosen[valid]
    normal=model["NORMAL"].reshape(-1,3,3)[triangle,0]
    tangent=model["TANGENT"].reshape(-1,3,4)[triangle,0]
    bitangent=np.cross(normal,tangent[:,:3])*tangent[:,3:4]
    tangent_normal=tangent_normal/127.5-1
    local_normal=(tangent_normal[:,0:1]*tangent[:,:3]+
                  tangent_normal[:,1:2]*bitangent+tangent_normal[:,2:3]*normal)
    relative=np.column_stack((local_normal[:,across],-local_normal[:,1],local_normal[:,axis]*side))
    relative/=np.maximum(.0001,np.linalg.norm(relative,axis=1,keepdims=True))
    tiles=[]
    for data,default in ((colour,(145,121,93)),(orm,(255,245,0)),((relative+1)*127.5,(128,128,255))):
        image=np.empty((height,width,3),dtype=np.uint8)
        image[:]=default
        image[valid]=np.clip(np.rint(data),0,255).astype(np.uint8)
        tiles.append(image)
    fill_edges(tiles,valid.copy())
    return tiles, int(valid.sum())


def envelope(record,axis,across,side):
    shape, = [np.asarray(part["vertices"],dtype=float)
              for part in record["parts"]
              if part["name"].endswith("shaped infill") and part["vertices"][0][axis]*side>0]
    baseline=float(shape[:,1].min())
    outward=float(max(shape[:,axis]*side))*side
    profile=shape[np.isclose(shape[:,axis],outward)&(shape[:,1]>baseline+.001)]
    points=profile[:,[across,1]]
    points=points[np.argsort(points[:,0])]
    return points,baseline,outward


def section(record,spec,size,model,images):
    axis=0 if spec["ridgeAxis"]=="across" else 2
    across=2-axis
    panels={"POSITION":[],"NORMAL":[],"TEXCOORD_0":[],"TANGENT":[]}
    textures=[[],[],[]]
    coverage=[]
    for band,side in enumerate((-1,1)):
        top,base,gable=envelope(record,axis,across,side)
        x0,x1=top[:,0].min(),top[:,0].max()
        peak=top[:,1].max()
        projected=np.concatenate((top,[[x0,base],[x1,base]]))
        bitmaps,hits=project(side,axis,across,projected,model,images,size)
        coverage.append(hits)
        for group,bitmap in zip(textures,bitmaps,strict=True):
            group.append(bitmap)
        normal=np.eye(3)[axis]*side
        tangent=np.eye(3)[across]
        handed=float(np.dot(np.cross(normal,tangent),[0,-1,0]))
        for a,b in zip(top,top[1:]):
            anchors=np.array(((a[0],base),a,b,(b[0],base)))
            points=np.empty((4,3))
            points[:,across]=anchors[:,0]
            points[:,1]=anchors[:,1]
            points[:,axis]=gable
            texels=np.column_stack((
                PADDING+(anchors[:,0]-x0)/(x1-x0)*(size-2*PADDING),
                band*(size//2)+PADDING+(peak-anchors[:,1])/(peak-base)*(size//2-2*PADDING)))
            winding=np.dot(np.cross(points[1]-points[0],points[2]-points[0]),normal)
            faces=(0,1,2,0,2,3) if winding>0 else (0,2,1,0,3,2)
            for i in faces:
                panels["POSITION"].append(points[i])
                panels["NORMAL"].append(normal)
                panels["TEXCOORD_0"].append(texels[i]/size)
                panels["TANGENT"].append(np.r_[tangent,handed])
    pictures=[Image.fromarray(np.concatenate(group,axis=0)) for group in textures]
    return {key:np.array(value,dtype=np.float32) for key,value in panels.items()},pictures,coverage


def model_sources(work):
    info={}
    for spec in STRUCTURES:
        key=spec["id"]
        folder=work/key
        record=json.loads((folder/"mesh.json").read_bytes())
        data={name:np.asarray(value,dtype=np.float32)
              for name,value in surface.attributes(surface.prop_faces(record)).items()}
        images=[Image.open(folder/(name+".png")).convert("RGB") for name in IMAGE_KEYS]
        info[key]=(record,spec,data,images)
    return info


def update(batch, name, data, placement):
    extras=batch.d["asset"]["extras"]
    keys=extras.get("ycGablePanels")
    assert keys and len(keys)==len(set(keys))
    if extras.get("ycGablePanelsLod"):
        raise ValueError(f"{name} already has the projected roof panels")
    lod_size=96 if name=="tactical-scene" else 112
    primitive=batch.d["meshes"][0]["primitives"][-1]
    atlas=RoofAtlas(batch,primitive)
    dimensions=np.array([atlas.w,atlas.h])
    original={key:batch.read(i) for key,i in primitive["attributes"].items()}
    count=len(original["POSITION"])
    heavy=sum(len(data[key][2]["POSITION"]) for key in keys)
    first=count-heavy
    old_ids=indices(batch,primitive,count)
    np.testing.assert_array_equal(old_ids[-heavy:],np.arange(first,count))
    assert not (old_ids[:-heavy]>=first).any()
    combined={key:[value[:first]] for key,value in original.items()}
    used=first
    by_site={}
    for key in keys:
        record,spec,source,images=data[key]
        sites=placement[key+"_roof"]
        angle=np.radians(sites["yaw"])
        c,s=np.cos(angle),np.sin(angle)
        transform=np.array(((c,0,-s),(0,1,0),(s,0,c)))
        end=first+len(source["POSITION"])
        expected=source["POSITION"]@transform+sites["position"]
        np.testing.assert_allclose(expected,original["POSITION"][first:end],atol=2e-5,rtol=0)
        xy=original["TEXCOORD_0"][first:end]*dimensions-source["TEXCOORD_0"]*lod_size
        origin=np.rint(xy[0]).astype(int)
        np.testing.assert_allclose(xy,np.broadcast_to(origin,xy.shape),atol=.001,rtol=0)
        first=end
        low,pictures,coverage=section(record,spec,lod_size,source,images)
        atlas.paste(pictures,origin,lod_size,16)
        low["POSITION"]=low["POSITION"]@transform+sites["position"]
        low["NORMAL"]=low["NORMAL"]@transform
        low["TANGENT"][:,:3]=low["TANGENT"][:,:3]@transform
        low["TEXCOORD_0"]=(low["TEXCOORD_0"]*lod_size+origin)/dimensions
        n=len(low["POSITION"])
        for attr in combined:
            values=low[attr] if attr!="COLOR_0" else np.ones((n,original[attr].shape[1]))
            combined[attr].append(values)
        used+=n
        by_site[key]={"triangles_before":len(source["POSITION"])//3,
                      "triangles_after":n//3,"surface_texels":coverage}
    primitive["attributes"]={key:batch.acc(np.concatenate(a),f"VEC{a[0].shape[1]}") for key,a in combined.items()}
    primitive["indices"]=batch.acc(np.r_[old_ids[:-heavy],np.arange(count-heavy,used)],"SCALAR",5125 if used>65535 else 5123)
    atlas.embed()
    compact(batch)
    extras["ycGablePanelsLod"]=True
    return {"triangles_removed":(count-used)//3,"sites":by_site}


def build(work,root,output):
    data=model_sources(work)
    contract=json.loads((MAP_FIXTURE/"ASSET_CONTRACT.json").read_bytes())
    placements={item["id"]:item for item in contract["instances"]}
    reports={}
    for name in BATCHES:
        rel=Path("scene_new")/(name+".glb")
        batch=GLB(root/rel)
        reports[name]=update(batch,name,data,placements)
        path=output/rel
        path.parent.mkdir(parents=True,exist_ok=True)
        batch.save(path)
    (output.parent/"lod-geometry.json").write_text(json.dumps(reports,indent=2)+"\n",encoding="utf-8")
    print({name:row["triangles_removed"] for name,row in reports.items()})


if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--baseline",type=Path,default=GAME)
    parser.add_argument("--work",type=Path,required=True)
    parser.add_argument("--output",type=Path,required=True)
    options=parser.parse_args()
    build(options.work,options.baseline,options.output)
