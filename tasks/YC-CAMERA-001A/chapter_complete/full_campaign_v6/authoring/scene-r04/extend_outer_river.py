"""Continue the two visible river ends through the outer terrain."""
import argparse
from collections import Counter
from copy import deepcopy
import io
import json
from pathlib import Path

import numpy as np
from PIL import Image

from blend_horizon_ground import GAME, smooth, surface
from blend_perimeter_slopes import replace_image, texture_view

import sys
sys.path.insert(0,str(GAME))
from build_river_surface import banks, sample


WATER=Path("quality_models/river.glb")
LAND=Path("landscape.glb")
LENGTH=115.


def profiles(water):
    primitive,=water.d["meshes"][0]["primitives"]
    xyz=water.read(primitive["attributes"]["POSITION"])
    faces=water.read(primitive["indices"]).reshape(-1,3)
    counts=Counter(tuple(sorted((int(a),int(b)))) for tri in faces
                   for a,b in zip(tri,np.roll(tri,-1)))
    ends=[(a,b) for (a,b),count in counts.items()
          if count==1 and abs(xyz[a,2]-xyz[b,2])>8]
    assert len(ends)==2
    ends.sort(key=lambda pair:xyz[list(pair),0].mean())
    return primitive,xyz,faces,[list(sorted(pair,key=lambda i:xyz[i,2])) for pair in ends]


class RiverEnd:
    def __init__(self, side, origin):
        self.sign=side
        self.start=origin.astype(float)
        self.x,self.y,self.z=self.start.mean(axis=0)
        self.half_width=np.ptp(self.start[:,2])*.5

    def center(self,distance):
        # A broad outward bend, then a reverse bend behind the distant ridge.
        scale=self.sign
        return self.z-scale*(21*smooth(0,52,distance)+18*smooth(52,98,distance)
                             -12*smooth(87,115,distance))

    def width(self,distance):
        return self.half_width*(1-.18*smooth(12,45,distance)+.12*smooth(45,78,distance)
                                -.42*smooth(91,115,distance))

    def section(self,distance):
        end=self.start.copy()
        end[:,0]=self.x+self.sign*distance+(self.start[:,0]-self.x)*(1-smooth(0,12,distance))
        end[:,2]=self.center(distance)+np.array((-1,1))*self.width(distance)
        return end

    def shaping(self,vertices):
        distance=(vertices[:,0]-self.x)*self.sign
        lateral=abs(vertices[:,2]-self.center(distance))-self.width(distance)
        return (smooth(-8,4,distance)*(1-smooth(106,120,distance))
                *(1-smooth(.90,12.9,lateral)))


def copy_buffer_view(source, dest, view):
    entry=source.d["bufferViews"][view]
    offset=entry.get("byteOffset",0)
    return dest.view(source.buf[offset:offset+entry["byteLength"]])


def blend_caps(model,primitive,positions,triangles,endings):
    view=texture_view(model,primitive)
    start=view.get("byteOffset",0)
    image=Image.open(io.BytesIO(model.buf[start:start+view["byteLength"]])).convert("RGB")
    original=np.array(image)
    pixels=original.copy()
    width,height=image.size
    low,high=positions[:,[0,2]].min(0),positions[:,[0,2]].max(0)
    delta=high-low
    xs=low[0]+(np.arange(width)+.5)*delta[0]/width
    zs=low[1]+(np.arange(height)+.5)*delta[1]/height
    for end in endings:
        x_bound=high[0] if end.sign>0 else low[0]
        margin=(x_bound-xs)*end.sign
        selected=np.flatnonzero(margin<5.8)
        source_x=x_bound-end.sign*(4.5+margin[selected]*.46)
        left,right=banks(positions,triangles.reshape(-1),source_x)
        lane=(zs-end.z)/end.half_width
        resample_z=(left+right)*.5+lane[:,None]*(right-left)*.5
        color=sample(original,(source_x-low[0])/delta[0],(resample_z-low[1])/delta[1])
        factor=(1-smooth(.7,5.8,margin[selected]))[None,:,None]
        pixels[:,selected]=np.rint(original[:,selected]*(1-factor)+color*factor).astype(np.uint8)
    encoded=io.BytesIO()
    Image.fromarray(pixels).save(encoded,format="PNG",compress_level=5)
    replace_image(model,view,encoded.getvalue())


def rebuild_water(source, primitive, positions, triangles, pairs, endings, path):
    attrs=primitive["attributes"]
    values={k:source.read(i) for k,i in attrs.items()}
    out=surface.GLB()
    out.d["asset"]["generator"]="Yongchang outer river bends"
    for k in ("materials","samplers","textures","nodes"):
        out.d[k]=deepcopy(source.d[k])
    out.d["images"]=deepcopy(source.d["images"])
    for image in out.d["images"]:
        image["bufferView"]=copy_buffer_view(source,out,image["bufferView"])
    additions={k:[] for k in values}
    faces=[]
    count=len(positions)
    for ids,end in zip(pairs,endings):
        previous=ids
        for distance in np.linspace(2.5,LENGTH,46):
            additions["POSITION"].append(end.section(distance))
            for tag in ("NORMAL","TANGENT"):
                additions[tag].append(values[tag][ids])
            uv=values["TEXCOORD_0"][ids].copy()
            # Mirrored water coordinates join the existing terminal texels.
            uv[:,0]-=end.sign*distance*.00355
            additions["TEXCOORD_0"].append(uv)
            a,b=previous
            faces.extend(((a,b,count),(b,count+1,count)) if end.sign>0
                         else ((a,count,b),(b,count,count+1)))
            previous=[count,count+1]
            count+=2
    assert count<65536
    result={k:np.concatenate((v,np.concatenate(additions[k]))) for k,v in values.items()}
    new_faces=np.concatenate((triangles,np.asarray(faces)))
    out.d["meshes"]=[{"primitives":[{"attributes":{k:out.acc(v,f"VEC{v.shape[1]}")
                    for k,v in result.items()},"indices":out.acc(new_faces,"SCALAR",5123),"material":0}]}]
    blend_caps(out,primitive,positions,triangles,endings)
    path.parent.mkdir(parents=True,exist_ok=True)
    out.save(path)
    proof=surface.GLB(path)
    p=proof.d["meshes"][0]["primitives"][0]
    for k,v in values.items():
        assert np.array_equal(proof.read(p["attributes"][k])[:len(v)],v)
    assert np.array_equal(proof.read(p["indices"]).reshape(-1,3)[:len(triangles)],triangles)
    return np.asarray(result["POSITION"],dtype=np.float32),len(faces)


def grid(subdivisions):
    coords=[(i,j) for i in range(subdivisions+1) for j in range(subdivisions+1-i)]
    index={ij:n for n,ij in enumerate(coords)}
    uv=np.array(coords)/subdivisions
    bary=np.column_stack((1-uv.sum(axis=1),uv))
    triangles=[]
    for i,j in coords:
        if i+j<subdivisions:
            triangles.append((index[i,j],index[i+1,j],index[i,j+1]))
        if i+j<subdivisions-1:
            triangles.append((index[i+1,j],index[i+1,j+1],index[i,j+1]))
    return bary,np.array(triangles)


def near_channel(end,points):
    """Conservatively include faces around the profile and its full grading strip."""
    lo,hi=points[:,:,[0,2]].min(1),points[:,:,[0,2]].max(1)
    d=((lo[:,0]+hi[:,0])*.5-end.x)*end.sign
    dx=(hi[:,0]-lo[:,0])*.5
    dz=(hi[:,1]-lo[:,1])*.5
    center=(hi[:,1]+lo[:,1])*.5
    return (d+dx>-12)&(d-dx<124)&(abs(center-end.center(d))<=dz+dx*.8+21)


def rebuild_terrain(source,endings,path,subdivisions):
    first,fields=source.d["meshes"][0]["primitives"]
    attrs=first["attributes"]
    base={k:source.read(i) for k,i in attrs.items()}
    positions=base["POSITION"]
    tris=source.read(first["indices"]).reshape(-1,3)
    points=positions[tris]
    local=(near_channel(endings[0],points)|near_channel(endings[1],points))
    local &= points[:,:,1].min(1)>-5.8
    relevant=tris[local]
    weights,patch=grid(subdivisions)
    parts={k:(weights@v[relevant]).reshape(-1,v.shape[1]) for k,v in base.items()}
    new=parts["POSITION"]
    influence=np.maximum(*(end.shaping(new) for end in endings))
    rendered_floor=endings[0].y
    new[:,1]-=np.maximum(new[:,1]-(rendered_floor-.38),0)*influence
    faces=(patch+len(positions)+np.arange(len(relevant))[:,None,None]*len(weights)).reshape(-1,3)

    # Refit slope normals where the bed was cut. All shared points use one normal.
    refined=new[faces-len(positions)]
    raw=np.cross(refined[:,1]-refined[:,0],refined[:,2]-refined[:,0])
    raw=np.where(raw[:,1,None]<0,-raw,raw)
    _,group=np.unique(np.round(new,4),axis=0,return_inverse=True)
    total=np.zeros((group.max()+1,3))
    for i in range(3):
        np.add.at(total,group[faces[:,i]-len(positions)],raw)
    fitted=total[group]
    norm=np.linalg.norm(fitted,axis=1)
    normal=parts["NORMAL"]
    fit=np.divide(fitted,norm[:,None],out=normal.copy(),where=norm[:,None]>1e-10)
    weight=smooth(.03,.48,influence)*.46
    normal+=weight[:,None]*(fit-normal)
    normal/=np.linalg.norm(normal,axis=1)[:,None]
    # Moist grass near the relocated water line, with the approved terrain palette.
    parts["COLOR_0"]*=1-influence[:,None]*np.array([.10,.14,.10])
    combined={k:np.concatenate((v,parts[k])) for k,v in base.items()}
    all_indices=np.concatenate((tris[~local],faces))
    assert all_indices.max()<65536

    out=surface.GLB()
    out.d["asset"]["generator"]="Yongchang outer river valley"
    for k in ("materials","samplers","textures","nodes"):
        if k in source.d:
            out.d[k]=deepcopy(source.d[k])
    out.d["images"]=deepcopy(source.d["images"])
    for image in out.d["images"]:
        image["bufferView"]=copy_buffer_view(source,out,image["bufferView"])
    attributes={k:out.acc(v,"VEC3") for k,v in combined.items()}
    field_uv=source.read(fields["attributes"]["TEXCOORD_0"])
    uv=out.acc(field_uv,"VEC2")
    old_fields=source.read(fields["indices"]).reshape(-1,3)
    # The second primitive samples a texture only on the existing distant fields.
    out.d["meshes"]=[{"primitives":[
        {"attributes":attributes,"indices":out.acc(all_indices,"SCALAR",5123),"material":0},
        {"attributes":dict(attributes,TEXCOORD_0=uv),
         "indices":out.acc(old_fields,"SCALAR",5123),"material":1}]}]
    out.save(path)
    check=surface.GLB(path)
    assert np.array_equal(check.read(attributes["POSITION"])[:len(positions)],positions)
    return len(relevant),len(all_indices),int((influence>.01).sum())


def main():
    cli=argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--baseline",type=Path,required=True)
    cli.add_argument("--output",type=Path,required=True)
    cli.add_argument("--subdivisions",type=int,choices=(3,4,5),default=4)
    args=cli.parse_args()
    assert args.output.resolve()!=args.baseline.resolve()
    source=surface.GLB(args.baseline/WATER)
    primitive,xyz,faces,pairs=profiles(source)
    endings=[RiverEnd(side,xyz[ids]) for side,ids in zip((-1,1),pairs)]
    world,water_triangles=rebuild_water(source,primitive,xyz,faces,pairs,endings,args.output/WATER)
    changed,new_count,vertices=rebuild_terrain(surface.GLB(args.baseline/LAND),endings,args.output/LAND,args.subdivisions)
    stats={"water_original_vertices":len(xyz),"water_added_faces":water_triangles,
           "terrain_faces_refined":changed,"terrain_faces_final":new_count,
           "terrain_vertices_graded":vertices,"water_end_texture_blend_H":5.8,"subdivisions":args.subdivisions,"bend_length_H":LENGTH,
           "water_bounds":[world.min(0).tolist(),world.max(0).tolist()]}
    (args.output.parent/"channel-check.json").write_text(json.dumps(stats,indent=2)+"\n",encoding="utf-8")
    print(stats)


if __name__=="__main__":
    main()
