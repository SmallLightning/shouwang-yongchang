"""Rebuild the visual normal field shared by the two north-edge terrain meshes."""
import argparse
import json
from pathlib import Path

import numpy as np

from blend_horizon_ground import smooth, surface
from install_farm_terraces import compact
from refit_outlying_fields import image_bytes, primitive, unit

PATHS = (Path("quality_models/land.glb"), Path("landscape.glb"))
STEP = .5
ORIGIN = np.array((-2., -17.))
SIZE = np.array((336, 58))
WEIGHT_X = (1.5, 12., 147., 159.)
WEIGHT_Z = (-14., -7., 4., 8.)
XZ = [0, 2]


def cross(a, b):
    return a[..., 0]*b[..., 1] - a[..., 1]*b[..., 0]


def rasterize(triangles):
    grid = np.full((SIZE[1], SIZE[0]), -np.inf)
    lows = np.floor((triangles[:, :, XZ].min(1)-ORIGIN)/STEP).astype(int)
    highs = np.ceil((triangles[:, :, XZ].max(1)-ORIGIN)/STEP).astype(int)
    selected = (highs >= 0).all(1) & (lows < SIZE).all(1)
    for triangle, low, high in zip(triangles[selected], lows[selected], highs[selected], strict=True):
        low = np.maximum(low, 0)
        high = np.minimum(high, SIZE-1)
        a, b, c = triangle[:, XZ]
        u, v = b-a, c-a
        denom = cross(u, v)
        if abs(denom) < 1e-9:
            continue
        x, z = np.meshgrid(np.arange(low[0],high[0]+1),np.arange(low[1],high[1]+1))
        q = np.stack((x,z),axis=-1)*STEP+ORIGIN-a
        w1,w2 = cross(q,v)/denom,cross(u,q)/denom
        inside = (w1>=-1e-7)&(w2>=-1e-7)&(w1+w2<=1+1e-7)
        height = triangle[0,1]+w1*(triangle[1,1]-triangle[0,1])+w2*(triangle[2,1]-triangle[0,1])
        view = grid[low[1]:high[1]+1, low[0]:high[0]+1]
        np.maximum(view, np.where(inside,height,-np.inf), out=view)
    assert np.isfinite(grid).all(), "The surveyed north-edge surface has an uncovered sample"
    return grid


def smooth_axis(field, sigma, axis):
    width = int(np.ceil(3*sigma/STEP))
    s = np.arange(-width,width+1)*STEP
    weights = np.exp(-.5*(s/sigma)**2)
    weights /= weights.sum()
    padding = [(0,0)]*field.ndim
    padding[axis] = (width,width)
    extended = np.pad(field,padding,mode="edge")
    return np.apply_along_axis(lambda row:np.convolve(row,weights,mode="valid"),axis,extended)


def sample(field, xz):
    grid = np.clip((xz-ORIGIN)/STEP,0,SIZE-1.001)
    x,z = np.floor(grid).astype(int).T
    fx,fz = (grid-np.floor(grid)).T
    return ((1-fz)*((1-fx)*field[z,x]+fx*field[z,x+1])
            +fz*((1-fx)*field[z+1,x]+fx*field[z+1,x+1]))


def influence(points):
    x,y,z=points.T
    left,rise,fall,right=WEIGHT_X
    a,b,c,d=WEIGHT_Z
    return (smooth(left,rise,x)*(1-smooth(fall,right,x))
            *smooth(a,b,z)*(1-smooth(c,d,z))*smooth(-.12,-.035,y))


def textures(model, primitive):
    material=model.d["materials"][primitive["material"]]
    pbr=material.get("pbrMetallicRoughness",{})
    return {slot:image_bytes(model, group, slot)
            for group in (material,pbr) for slot in group if slot.endswith("Texture")}


def revise(model, output, dz, dx):
    surfaces=model.d["meshes"][0]["primitives"]
    ground=surfaces[0]
    base, indices=primitive(model,ground)
    xz=base["POSITION"][:,XZ]
    strength=influence(base["POSITION"])
    gradient=.72*np.column_stack((-sample(dx,xz),-sample(dz,xz)))
    target=unit(np.column_stack((gradient[:,0],np.ones(len(xz)),gradient[:,1])))
    old=base["NORMAL"]
    normals=old.copy()
    active=strength>0
    normals[active]=unit(old[active]+strength[active,None]*(target[active]-old[active]))
    other=[primitive(model,p) for p in surfaces[1:]]
    images=[textures(model,p) for p in surfaces]
    ground["attributes"]["NORMAL"]=model.acc(normals,"VEC3")
    model.d["asset"].setdefault("extras",{})["ycNorthEdgeVisualNormals"]=1
    compact(model)
    output.parent.mkdir(parents=True,exist_ok=True)
    model.save(output)
    result=surface.GLB(output)
    final=result.d["meshes"][0]["primitives"]
    after, faces=primitive(result,final[0])
    assert np.array_equal(indices,faces)
    assert all(np.array_equal(values,after[key]) for key,values in base.items() if key!="NORMAL")
    assert np.array_equal(old[~active],after["NORMAL"][~active])
    for (a,idx),p in zip(other,final[1:],strict=True):
        b,idb=primitive(result,p)
        assert np.array_equal(idx,idb) and all(np.array_equal(values,b[key]) for key,values in a.items())
    assert images==[textures(result,p) for p in final]
    return {"triangles":len(indices),"normal_vertices_changed":int(np.any(old!=normals,axis=1).sum()),
            "max_normal_delta":float(np.max(np.linalg.norm(old-normals,axis=1)))}


def build(source,output):
    models=[surface.GLB(source/path) for path in PATHS]
    triangles=[]
    for model in models:
        p=model.d["meshes"][0]["primitives"][0]
        a,idx=primitive(model,p)
        triangles.append(a["POSITION"][idx])
    height=rasterize(np.concatenate(triangles))
    profile=smooth_axis(smooth_axis(height,2.3,1),3.5,0)
    dz,dx=np.gradient(profile,STEP,STEP)
    report=[revise(model,output/path,dz,dx) for path,model in zip(PATHS,models,strict=True)]
    return {"grid_samples":int(height.size),"grid_step_H":STEP,"field_smoothing_H":[2.3,3.5],
            "files":dict(zip((x.as_posix() for x in PATHS),report,strict=True))}


if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source",type=Path)
    parser.add_argument("output",type=Path)
    options=parser.parse_args()
    assert options.source.resolve()!=options.output.resolve()
    print(json.dumps(build(options.source,options.output),indent=2))
