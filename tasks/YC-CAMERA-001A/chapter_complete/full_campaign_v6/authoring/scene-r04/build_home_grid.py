"""Fit the estate's furnishing grid, porch path and restaurant shell."""

import argparse
import re
from pathlib import Path

from build_props import GAME, np, surface


def axis(layout,name):
    return [float(x) for x in re.search(rf"{re.escape(name)}=\{{([^}}]+)\}}",layout)[1].split(",")]


def grid(layout):
    mesh=surface.Geometry()
    for section,y in (("indoor",.182),("outdoor",.065)):
        for z in axis(layout,section+"Z"):
            for x in axis(layout,section+"X"):
                for sx in (-1,1):
                    for sz in (-1,1):
                        mesh.box(x+sx*.33,y,z+sz*.38,.105,.009,.024,"8d9475")
                        mesh.box(x+sx*.38,y,z+sz*.32,.024,.009,.105,"8d9475")
    mesh.export(GAME/"v3models/garden-grid.glb")


def adjusted_garden(layout,source,narrow):
    model=surface.GLB(source)
    attrs=model.d["meshes"][0]["primitives"][0]["attributes"]
    positions=model.read(attrs["POSITION"])
    normals=model.read(attrs["NORMAL"])
    if narrow:
        left,right,near,far=axis(layout,"L.garden")
        bed=(positions[:,0]>=2.19)&(positions[:,2]>=1.429)&(positions[:,2]<=4.171)
        old_left,old_near=positions[bed][:,(0,2)].min(0)
        old_right,old_far=positions[bed][:,(0,2)].max(0)
        assert abs(old_near-1.43)<.002 and abs(old_far-4.17)<.002
        scaleX=(right-left)/(old_right-old_left)
        scaleZ=(far-near)/(old_far-old_near)
        positions[bed,0]=left+(positions[bed,0]-old_left)*scaleX
        positions[bed,2]=near+(positions[bed,2]-old_near)*scaleZ
        normals[bed,0]/=scaleX
        normals[bed,2]/=scaleZ
        normals[bed]/=np.linalg.norm(normals[bed],axis=1,keepdims=True)

    # Trim the first flat stone back to the gallery platform's front face.
    gallery=re.search(r"L.gallery=\{[^}]*far=([^,}]+)",layout)
    start=float(gallery[1])
    leading_edge=(positions[:,0]<.79)&(positions[:,2]<1.48)
    assert np.isclose(positions[leading_edge,2].max(),1.435)
    positions[leading_edge,2]=np.maximum(positions[leading_edge,2],start)
    for name,values in (("POSITION",positions),("NORMAL",normals)):
        accessor=model.d["accessors"][attrs[name]]
        view=model.d["bufferViews"][accessor["bufferView"]]
        offset=view.get("byteOffset",0)+accessor.get("byteOffset",0)
        dest=np.ndarray(values.shape,dtype="<f4",buffer=model.buf,offset=offset,
                        strides=(view.get("byteStride",12),4))
        dest[:]=values
        accessor["min"],accessor["max"]=values.min(0).tolist(),values.max(0).tolist()
    model.save(GAME/"v3models/garden.glb")


def fitted_loft(layout,source):
    model=surface.GLB(source)
    primitive=model.d["meshes"][0]["primitives"][0]
    attrs=primitive["attributes"]
    positions,normals,uv=(model.read(attrs[key]) for key in ("POSITION","NORMAL","TEXCOORD_0"))
    # The source has an interstorey band, one room, five piers and a stepped roof.
    assert "indices" not in primitive and len(positions)==18*36
    band,room,piers=positions[:36],positions[36:72],positions[72:252]
    assert np.allclose(room.min(0),(-2.38,2.84,-1.875))
    assert np.allclose(room.max(0),(2.38,3.70,1.775))
    band[np.isclose(band[:,1],2.685),1]=2.44
    lift=float(re.search(r"L\.restaurant=\{[^}]*roofLift=([^,}]+)",layout)[1])
    piers[np.isclose(piers[:,1],3.79),1]=lift+2.84
    # Fit the plaster room into the underside of the existing tiled gable.
    # The top edge sits just inside the roof skin, covering the joint from below.
    x0,y0,z0=room.min(0)
    x1,_,z1=room.max(0)
    back,front,ridge=(lift+y for y in (2.816,2.862,3.675))
    a,b,c,d=(x0,y0,z0),(x1,y0,z0),(x1,y0,z1),(x0,y0,z1)
    e,f,g,h=(x0,back,z0),(x1,back,z0),(x1,front,z1),(x0,front,z1)
    i,j=(x0,ridge,0),(x1,ridge,0)
    room_positions,room_normals=[],[]
    # The material uses the same atlas swatch throughout this plaster piece.
    assert np.allclose(uv[36:72],uv[36])
    def polygon(points):
        normal=np.cross(np.subtract(points[1],points[0]),np.subtract(points[2],points[0]))
        normal/=np.linalg.norm(normal)
        for k in range(1,len(points)-1):
            room_positions.extend((points[0],points[k],points[k+1]))
            room_normals.extend((normal,normal,normal))
    for face in ((a,b,c,d),(a,e,f,b),(d,c,g,h),(a,d,h,i,e),(b,f,j,g,c),(e,i,j,f),(i,h,g,j)):
        polygon(face)

    # Repack the surviving shell and its source material. The old stair-step
    # roof and its vertex data are absent from the final model.
    output=surface.GLB()
    output.d=model.d
    old_views=output.d["bufferViews"]
    output.d["bufferViews"]=[]
    output.d["accessors"]=[]
    for image in output.d.get("images",[]):
        view=old_views[image["bufferView"]]
        start=view.get("byteOffset",0)
        image["bufferView"]=output.view(model.buf[start:start+view["byteLength"]])
    for key,values,replacement,kind in (
            ("POSITION",positions,room_positions,"VEC3"),
            ("NORMAL",normals,room_normals,"VEC3"),
            ("TEXCOORD_0",uv,np.repeat(uv[36:37],len(room_positions),axis=0),"VEC2")):
        attrs[key]=output.acc(np.concatenate((values[:36],replacement,values[72:252])),kind)
    output.save(GAME/"v3models/dining-loft.glb")


if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    sources=parser.add_mutually_exclusive_group()
    sources.add_argument("--garden-source",type=Path,help="original garden before narrowing the pond")
    sources.add_argument("--path-source",type=Path,help="existing garden with its pond already narrowed")
    sources.add_argument("--loft-source",type=Path,help="original loft with the step roof attached")
    args=parser.parse_args()
    layout=(GAME/"HomeLayout.lua").read_text(encoding="utf-8")
    if not args.path_source and not args.loft_source:
        grid(layout)
    source=args.garden_source or args.path_source
    if source:
        adjusted_garden(layout,source,args.garden_source is not None)
    if args.loft_source:
        fitted_loft(layout,args.loft_source)
