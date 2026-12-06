"""Refit the old hillside plots while retaining the exact hillside boundary."""
import argparse
from collections import Counter
import io
import json
from pathlib import Path

import numpy as np
from PIL import Image

from blend_horizon_ground import rgb_linear, smooth, surface
from install_farm_terraces import compact

XZ = (0, 2)
TILE = 144
GUTTER = 8
COLS = 4
SIZE = np.array((TILE * COLS, TILE * 3))
STEPS = 6


def unit(values):
    return values / np.maximum(np.linalg.norm(values, axis=-1, keepdims=True), 1e-12)


def primitive(model, p):
    data = {name: model.read(i) for name, i in p["attributes"].items()}
    return data, model.read(p["indices"]).reshape(-1, 3)


def image_bytes(model, material, slot):
    texture = model.d["textures"][material[slot]["index"]]
    image = model.d["images"][texture["source"]]
    view = model.d["bufferViews"][image["bufferView"]]
    offset = view.get("byteOffset", 0)
    return bytes(model.buf[offset:offset + view["byteLength"]])


def srgb(linear):
    return np.where(linear > .0031308, 1.055*np.maximum(linear, 0)**(1/2.4)-.055, 12.92*linear)


def image_data(values):
    return np.rint(np.clip(values, 0, 1)*255).astype(np.uint8)


def texels(image, uv):
    height, width = image.shape[:2]
    pixel = np.clip(uv*(width,height)-.5, (0,0), (width-1,height-1))
    x, y = np.floor(pixel).astype(int).T
    u, v = (pixel-np.floor(pixel)).T
    x1, y1 = np.minimum(x+1,width-1), np.minimum(y+1,height-1)
    return ((image[y,x]*(1-u[:,None])+image[y,x1]*u[:,None])*(1-v[:,None])
           +(image[y1,x]*(1-u[:,None])+image[y1,x1]*u[:,None])*v[:,None])


def components(points, faces):
    _, weld = np.unique(np.round(points, 5), axis=0, return_inverse=True)
    parents = list(range(int(weld.max())+1))

    def root(key):
        while key != parents[key]:
            key = parents[key]
        return key

    corners = weld[faces]
    for a, b, c in corners:
        parents[root(b)] = root(a)
        parents[root(c)] = root(a)
    groups = {}
    for tri, a in enumerate(corners[:, 0]):
        groups.setdefault(root(a), []).append(tri)
    return [faces[indices] for indices in groups.values()]


def nearest(positions, samples, features):
    # The old field corners are shared with the separate hillside primitive.
    index = np.argmin(((positions[:, None]-samples[None, :])**2).sum(axis=2), axis=1)
    errors = np.linalg.norm(positions-samples[index], axis=1)
    return features[index], errors


def chart(vertices, indices, serial):
    fi = np.unique(indices)
    xz = vertices[fi][:, XZ]
    center = xz.mean(0)
    axis = np.linalg.svd(xz-center, full_matrices=False)[2][0]
    if axis[0] < 0:
        axis = -axis
    frame = np.column_stack((axis, (-axis[1],axis[0])))
    local = (xz-center)@frame
    shift = (local.min(0)+local.max(0))*.5
    center += shift@frame.T
    extent = (local.max(0)-local.min(0))*.5
    # Find geometric boundary edges even where source UVs duplicate a corner.
    pts, ids = np.unique(np.round(vertices[:, XZ], 5),axis=0, return_inverse=True)
    edges = Counter(tuple(sorted((a,b))) for face in ids[indices]
                    for a,b in zip(face, np.roll(face,-1)))
    assert max(edges.values()) == 2 or len(indices)==2
    contour = np.array([pts[[a,b]] for (a,b),count in edges.items() if count==1])
    return center, extent, frame, contour, serial


def distance(positions, contour):
    a, b = contour[:,0], contour[:,1]
    d = b-a
    delta = positions[:,None]-a
    along = np.clip((delta*d).sum(axis=2)/(d*d).sum(axis=1),0,1)
    return np.sqrt(((delta-along[:,:,None]*d)**2).sum(axis=2).min(axis=1))


def section(world, site):
    center, extent, frame, contour, seed = site
    q = (world-center)@frame/extent
    u, v = q.T
    angle = np.arctan2(v,u)
    irregular = 1+.054*np.sin(4*angle+seed*1.27)+.042*np.cos(3*angle-seed*.68)
    radius = (np.abs(u)**2.7+np.abs(v)**2.7)**(1/2.7)/(irregular*.91)
    margin = smooth(.05,.94,distance(world,contour))
    soil = (1-smooth(.86,1.04,radius))*margin
    bank = np.exp(-((radius-.78)/.14)**2)*margin*(1-smooth(.98,1.11,radius))
    height = (.018*soil+.070*bank)*(1+.1*np.sin(u*9-v*5+seed))
    return u,v,soil,bank,height


def projected_area(points, faces):
    a,b,c = points[faces][:,:,XZ].transpose(1,0,2)
    first,second = b-a,c-a
    return np.abs(first[:,0]*second[:,1]-first[:,1]*second[:,0]).sum()*.5


def triangle_grid(divisions):
    weights = []
    for i in range(divisions+1):
        for j in range(divisions+1-i):
            weights.append((i,j))
    keys = {p:k for k,p in enumerate(weights)}
    faces=[]
    for i,j in weights:
        if i+j==divisions:
            continue
        a,b,c = keys[i,j],keys[i+1,j],keys[i,j+1]
        faces.append((a,b,c))
        if i+j<divisions-1:
            faces.append((b,keys[i+1,j+1],c))
    uv = np.asarray(weights)/divisions
    return np.column_stack((1-uv.sum(axis=1),uv)), np.asarray(faces)


def local_uv(world, site):
    center, extent, frame, _, seed = site
    local=(world-center)@frame/extent
    offset=np.array((seed%COLS,seed//COLS))*TILE
    return (offset+GUTTER+(local*.5+.5)*(TILE-2*GUTTER))/SIZE


def sunlit_texture(page, norm, site, grass, world_uv):
    center, extent, frame, _, seed = site
    a=(np.arange(TILE)+.5-GUTTER)/(TILE-2*GUTTER)*2-1
    u,v=np.meshgrid(a,a)
    world=np.column_stack((u.ravel(),v.ravel()))*extent@frame.T+center
    u,v,soil,bank,_=section(world,site)
    uv=np.column_stack((world,np.ones(len(world))))@world_uv
    inherited=texels(grass,uv)
    x,z=world.T
    noise=np.sin(x*5.21+z*3.10+seed)*np.sin(x*2.37-z*6.71)
    wet=seed%3==1
    earth=np.array((.88,.90,.94) if wet else (1.05,.93,.79))
    soil_tint=inherited*earth
    contour=np.sin(u*2.35+seed*.36)*.072+np.sin(u*4.1-seed)*.023
    phase=(v+contour)*(2.5+seed%3*.5)+seed*.137
    furrow=(.5+.5*np.cos(2*np.pi*phase))**2
    leaf=smooth(-.73,.72,np.sin(u*42+seed)+.21*noise)
    crop=furrow*leaf*(1-smooth(.61,.81,np.sqrt(u*u+v*v)))*soil
    amount=np.clip(.71*soil+.15*bank,0,1)
    albedo=inherited+(soil_tint-inherited)*amount[:,None]
    albedo*=1+(.045*noise*soil-.07*bank)[:,None]
    plant=inherited*np.array((.72,1.04,.71))
    albedo+=(plant-albedo)*(.58*crop)[:,None]
    relief=(.021*soil*(furrow-.4)+.005*bank*noise+.0025*crop).reshape(TILE,TILE)
    vz,ux=np.gradient(relief,2*extent[1]/(TILE-2*GUTTER),2*extent[0]/(TILE-2*GUTTER))
    baked=unit(np.stack((-ux,-vz,np.ones_like(ux)),axis=-1))
    r,c=divmod(seed,COLS)
    grid=(slice(r*TILE,(r+1)*TILE),slice(c*TILE,(c+1)*TILE))
    page[grid]=image_data(srgb(albedo).reshape(TILE,TILE,3))
    norm[grid]=image_data((baked+1)*.5)


def embed(model, rgb, sampler):
    buf=io.BytesIO()
    Image.fromarray(rgb).save(buf,format="PNG",compress_level=6)
    model.d["images"].append({"bufferView":model.view(buf.getvalue()),"mimeType":"image/png"})
    model.d["textures"].append({"source":len(model.d["images"])-1,"sampler":sampler})
    return {"index":len(model.d["textures"])-1}


def build(source, target):
    model=surface.GLB(source)
    ground, plots = model.d["meshes"][0]["primitives"]
    land, land_faces = primitive(model,ground)
    old, old_faces = primitive(model,plots)
    original_pbr=model.d["materials"][ground["material"]]["pbrMetallicRoughness"]
    ground_texture=image_bytes(model,original_pbr,"baseColorTexture")
    grass=rgb_linear(np.asarray(Image.open(io.BytesIO(ground_texture)).convert("RGB"))/255.)
    points=np.column_stack((land["POSITION"][:,XZ],np.ones(len(land["POSITION"]))))
    world_uv=np.linalg.lstsq(points,land["TEXCOORD_0"],rcond=None)[0]
    assert np.max(np.abs(points@world_uv-land["TEXCOORD_0"]))<.00001
    inherited, errors=nearest(old["POSITION"],land["POSITION"],
                              np.column_stack((land["NORMAL"],land["COLOR_0"])))
    assert errors.max()<.0001
    pages=(np.full((SIZE[1],SIZE[0],3),128,np.uint8),np.full((SIZE[1],SIZE[0],3),(128,128,255),np.uint8))
    attrib={key:[] for key in ("POSITION","NORMAL","TANGENT","COLOR_0","TEXCOORD_0")}
    triangles=[]
    w,grid=triangle_grid(STEPS)
    offset=0
    results=[]
    groups=components(old["POSITION"],old_faces)
    assert len(groups)==10
    for seed,indices in enumerate(groups):
        site=chart(old["POSITION"],indices,seed)
        sunlit_texture(*pages,site,grass,world_uv)
        raw=(w@old["POSITION"][indices]).reshape(-1,3)
        baseline_y=raw[:,1].copy()
        xz=raw[:,XZ]
        bank=section(xz,site)[-1]
        raw[:,1]+=bank
        values=(w@inherited[indices]).reshape(-1,6)
        normal=unit(values[:,:3])
        delta=.02
        grad=np.column_stack([(section(xz+step,site)[-1]-section(xz-step,site)[-1])/(2*delta)
                              for step in ((delta,0),(0,delta))])
        normal=unit(normal+np.column_stack((-grad[:,0],np.zeros(len(grad)),-grad[:,1])))
        xaxis=site[2][:,0]
        forward=np.array((xaxis[0],0,xaxis[1]))
        tangent=unit(forward-(normal@forward)[:,None]*normal)
        tangent=np.column_stack((tangent,-np.ones(len(tangent))))
        uv=local_uv(xz,site)
        xyz=np.column_stack((raw[:,0],baseline_y,raw[:,2]))
        boundary=distance(xz,site[3])<.00003
        assert np.max(abs(raw[boundary,1]-xyz[boundary,1]))<.000001
        assert np.all(bank>=0) and bank.max()<.15
        attrib["POSITION"].append(raw)
        attrib["NORMAL"].append(normal)
        attrib["TANGENT"].append(tangent)
        attrib["TEXCOORD_0"].append(uv)
        attrib["COLOR_0"].append(values[:,3:])
        subdivided=grid+np.arange(len(indices))[:,None,None]*len(w)+offset
        triangles.append(subdivided.reshape(-1,3))
        old_area=projected_area(old["POSITION"].astype(np.float64),indices)
        new_area=projected_area(raw,subdivided.reshape(-1,3)-offset)
        assert abs(old_area-new_area)<1.e-7
        tile=np.array((seed%COLS,seed//COLS))*TILE
        assert np.all(uv*SIZE>=tile+GUTTER-.001) and np.all(uv*SIZE<=tile+TILE-GUTTER+.001)
        offset+=len(raw)
        results.append({"center_xz":site[0].tolist(),"old_faces":len(indices),
                        "new_faces":len(subdivided.reshape(-1,3)),"bank_height_H":float(bank.max()),
                        "fixed_boundary_samples":int(boundary.sum()),"area_H2":float(old_area)})
    pbr=model.d["materials"][plots["material"]]["pbrMetallicRoughness"]
    sampler=len(model.d["samplers"])
    model.d["samplers"].append({"magFilter":9729,"minFilter":9987,"wrapS":33071,"wrapT":33071})
    pbr["baseColorTexture"]=embed(model,pages[0],sampler)
    n=embed(model,pages[1],sampler)
    n["scale"]=.75
    model.d["materials"][plots["material"]]["normalTexture"]=n
    for key,rows in attrib.items():
        data=np.concatenate(rows)
        plots["attributes"][key]=model.acc(data,f"VEC{data.shape[1]}")
    plots["indices"]=model.acc(np.concatenate(triangles),"SCALAR",5123)
    model.d["asset"].setdefault("extras",{})["ycOutlyingFields"]=10
    compact(model)
    target.parent.mkdir(parents=True,exist_ok=True)
    model.save(target)
    packed=surface.GLB(target)
    p, q=packed.d["meshes"][0]["primitives"]
    compare, faces=primitive(packed,p)
    assert np.array_equal(land_faces,faces)
    assert all(np.array_equal(values,compare[key]) for key,values in land.items())
    assert image_bytes(packed,packed.d["materials"][p["material"]]["pbrMetallicRoughness"],
                       "baseColorTexture")==ground_texture
    assert len(model.d["meshes"][0]["primitives"])==2
    return {"plots":results,"atlas_wh":SIZE.tolist(),"matched_boundary_max_H":float(errors.max()),
            "terrain_triangles_unchanged":len(land_faces),"draw_primitives":2,
            "old_bytes":source.stat().st_size,"new_bytes":target.stat().st_size}


if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source",type=Path)
    parser.add_argument("target",type=Path)
    args=parser.parse_args()
    assert args.source.resolve()!=args.target.resolve()
    print(json.dumps(build(args.source,args.target),indent=2))
