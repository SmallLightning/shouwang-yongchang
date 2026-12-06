"""Bake the distant fields into the existing terrain, removing raised overlays."""
import argparse
from copy import deepcopy
import io
import json
from pathlib import Path
import sys

import numpy as np
from PIL import Image

from blend_horizon_ground import GAME, channels, smooth, surface

sys.path.insert(0, str(GAME))
from river_mouths import terrain_sectors


def outline(points):
    points = sorted({tuple(row) for row in np.round(points, 5)})

    def contour(sequence):
        chain = []
        for p in sequence:
            while len(chain) >= 2:
                a, b = chain[-2:]
                if (b[0]-a[0])*(p[1]-a[1])-(b[1]-a[1])*(p[0]-a[0]) > .0002:
                    break
                chain.pop()
            chain.append(p)
        return chain

    hull = contour(points)[:-1]+contour(reversed(points))[:-1]
    assert len(hull)>=4
    return np.array(hull)


def paint_field(pixels, bounds, poly, wet, index):
    lower, extent=bounds
    r,c=pixels.shape[:2]
    size=np.array((c,r))
    px=(poly-lower)*size/extent
    first=np.maximum(np.floor(px.min(0)-2).astype(int),0)
    last=np.minimum(np.ceil(px.max(0)+2).astype(int),size)
    ix,iy=np.meshgrid(np.arange(first[0],last[0]),np.arange(first[1],last[1]))
    world=lower+(np.stack((ix,iy),axis=-1)+.5)*extent/size

    diff=np.roll(poly,-1,axis=0)-poly
    distance=np.full(ix.shape,np.inf)
    for point,edge in zip(poly,diff):
        relative=world-point
        d=(edge[0]*relative[:,:,1]-edge[1]*relative[:,:,0])/np.linalg.norm(edge)
        distance=np.minimum(distance,d)
    edge_mask=smooth(-.18,.52,distance)
    interior=smooth(.20,1.04,distance)
    edge_axis=diff[np.linalg.norm(diff,axis=1).argmax()]
    axis=edge_axis/np.linalg.norm(edge_axis)
    local=world-poly.mean(0)
    along=local@axis
    across=local@np.array((-axis[1],axis[0]))
    grain=.5+.5*np.sin(2.7*along+3.8*across+index*.77)
    row=.5+.5*np.cos(2*np.pi*(across+.095*np.sin(.9*along+index))/.78)
    row=row**4
    bund=np.array((.97,.88,.73))
    field=np.array((.85,.92,.80) if wet else (.94,.90,.77))
    material=bund+(field-bund)*interior[:,:,None]
    material*=1-(.026*grain+.052*row*interior)[:,:,None]
    result=1+(material-1)*edge_mask[:,:,None]
    rgb=np.rint(255*(1.055*result**(1/2.4)-.055)).astype(np.uint8)
    pixels[iy,ix]=np.minimum(pixels[iy,ix],rgb)


def host_faces(xyz, triangles, polygons):
    """Find the original slope triangles underneath the field color patches."""
    faces=xyz[triangles]
    xmin=np.min(faces[:,:,[0,2]],axis=1)
    xmax=np.max(faces[:,:,[0,2]],axis=1)
    local=np.zeros(len(triangles),dtype=bool)
    top=faces[:,:,[0,2]]
    for poly in polygons:
        possible=np.flatnonzero(((xmax>=poly.min(0)-.20)&(xmin<=poly.max(0)+.20)).all(1))
        boundary=np.roll(poly,-1,axis=0)-poly
        projected=top[possible,:,None,:]-poly[None,None,:,:]
        distances=(boundary[:,0]*projected[:,:,:,1]-boundary[:,1]*projected[:,:,:,0])
        near=(distances.max(1)>=-.20*np.linalg.norm(boundary,axis=1)).all(1)
        local[possible[near]]=True
    local &= faces[:,:,1].min(1)>-5.8
    return local


def main():
    cli=argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--baseline",type=Path,required=True)
    cli.add_argument("--field-source",type=Path,required=True)
    cli.add_argument("--output",type=Path,required=True)
    args=cli.parse_args()
    assert args.output.resolve()!=args.baseline.resolve()
    live=surface.GLB(args.baseline)
    authoring=surface.GLB(args.field_source)
    primitive, attrs=channels(live)
    original, source_attrs=channels(authoring)
    xyz=live.read(attrs["POSITION"])
    faces=live.read(primitive["indices"]).reshape(-1,3)
    assert np.array_equal(xyz,authoring.read(source_attrs["POSITION"]))
    assert np.array_equal(faces,authoring.read(original["indices"]).reshape(-1,3))
    sectors=tuple(terrain_sectors())
    vertex_count=9*sum(sectors)+28*len(sectors)
    field_faces=(faces>=vertex_count).all(1)
    keep=(faces<vertex_count).all(1)
    assert np.all(field_faces|keep)
    fields=xyz[vertex_count:].reshape(-1,8,3)
    assert field_faces.sum()==4*len(fields)
    colors=authoring.read(source_attrs["COLOR_0"])[vertex_count:].reshape(-1,8,3)
    assert np.allclose(colors,colors[:,:1])
    wet=np.isclose(colors[:,0,0],.29)
    planar=fields[:,:,[0,2]]
    lower=planar.min(axis=(0,1))-5
    upper=planar.max(axis=(0,1))+5
    extent=upper-lower
    atlas=np.full((768,1024,3),255,dtype=np.uint8)
    polygons=[outline(points) for points in planar]
    for j,(poly,flooded) in enumerate(zip(polygons,wet)):
        paint_field(atlas,(lower,extent),poly,bool(flooded),j)
    assert np.all(atlas[[0,-1]]==255) and np.all(atlas[:,[0,-1]]==255)

    terrain=xyz[:vertex_count]
    triangles=faces[keep]
    textured=host_faces(terrain,triangles,polygons)
    assert 0<textured.sum()<len(triangles)//10
    out=surface.GLB()
    out.d["asset"]["generator"]="Yongchang terrain with local fields"
    image=io.BytesIO()
    Image.fromarray(atlas).save(image,format="PNG",compress_level=5)
    out.d["images"]=[{"bufferView":out.view(image.getvalue()),"mimeType":"image/png"}]
    out.d["samplers"]=[{"magFilter":9729,"minFilter":9987,"wrapS":33071,"wrapT":33071}]
    out.d["textures"]=[{"source":0,"sampler":0}]
    soil=deepcopy(live.d["materials"][primitive["material"]])
    soil["pbrMetallicRoughness"]["baseColorTexture"]={"index":0}
    out.d["materials"]=[live.d["materials"][primitive["material"]],soil]
    attributes={k:out.acc(live.read(i)[:vertex_count],"VEC3") for k,i in attrs.items()}
    uv=out.acc((terrain[:,[0,2]]-lower)/extent,"VEC2")
    ordinary=out.acc(triangles[~textured],"SCALAR",5123)
    field=out.acc(triangles[textured],"SCALAR",5123)
    out.d["nodes"]=live.d["nodes"]
    out.d["meshes"]=[{"primitives":[
        {"attributes":attributes,"indices":ordinary,"material":0},
        {"attributes":dict(attributes,TEXCOORD_0=uv),"indices":field,"material":1}
    ]}]
    args.output.parent.mkdir(parents=True,exist_ok=True)
    out.save(args.output)
    check=surface.GLB(args.output)
    assert np.array_equal(check.read(attributes["POSITION"]),terrain)
    assert np.array_equal(check.read(ordinary).reshape(-1,3),triangles[~textured])
    assert np.array_equal(check.read(field).reshape(-1,3),triangles[textured])
    stats={"wet_fields":int(wet.sum()),"dry_fields":int((~wet).sum()),
           "removed_overlay_faces":int(field_faces.sum()),"retained_faces":int(keep.sum()),
           "retained_terrain_vertices":vertex_count,"texture_size":[1024,768],
           "texture_png_bytes":len(image.getvalue()),"texture_host_triangles":int(textured.sum()),
           "mesh_primitives":2}
    (args.output.parent.parent/"field-check.json").write_text(json.dumps(stats,indent=2)+"\n",encoding="utf-8")
    print(stats)


if __name__=="__main__":
    main()
