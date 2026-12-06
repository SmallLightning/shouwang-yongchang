"""Make and install the fitted stone floor, retaining the surveyed walking heights."""

import argparse
from copy import deepcopy
import io
import json
from pathlib import Path

import numpy as np
from PIL import Image

from build_estate_pond_walk import write_closed_white
from build_estate_villa import board
from build_overview_batches import area
from build_props import Asset, GAME, finish, maps, surface
from build_road_props import pack_charts
from install_farm_terraces import compact
from restore_gable_panels import indices


NAME = "smith-stone-floor"
ASSET = Path("quality_models/smith-main_floor.glb")
NEAR = Path("scene_new/static-floor.glb")
OVERHEAD = Path("scene_new/overview-static-floor.glb")
PATHS = {NAME: ASSET}
SITE = np.array((122.85404, 0, 48.93167))
SURVEY = np.array(((-2.45, 0, -2.325), (2.45, .12, 2.925)))
BAKE = (.0032, .0015, .033, .012, .024)
PACK = {NAME: (1024, (137, 124, 112, 101, 90, 80, 68, 56))}

surface.MATERIALS.update({
    "forge-floor-bed": ((99, 94, 85), .98, "stone"),
    "forge-floor-0": ((137, 131, 119), .93, "stone"),
    "forge-floor-1": ((143, 135, 120), .94, "stone"),
    "forge-floor-2": ((130, 125, 116), .92, "stone"),
    "forge-floor-3": ((149, 142, 126), .94, "stone"),
    "forge-apron-0": ((104, 102, 97), .97, "stone"),
    "forge-apron-1": ((115, 109, 101), .96, "stone"),
    "forge-apron-2": ((112, 106, 98), .94, "stone"),
    "forge-tread": ((148, 141, 124), .95, "stone"),
})


def floor():
    kit = Asset(NAME, (4.9, .12, 5.25))
    board(kit, "Continuous compacted mortar bed", (-2.45,2.45,0,.118,-2.325,2.325),
          "forge-floor-bed")
    for label, x0, x1, z0, z1, count in (
        ("Hearth apron", -2.45,-.50,-2.325,-.39, 3),
        ("Near-wall flagged floor", -2.45,-.50,-.39,2.325, 4),
        ("Aisle", -.50,.88,-2.325,2.325, 7),
        ("Workbench bay", .88,2.45,-2.325,2.325, 7),
    ):
        hearth = label == "Hearth apron"
        palette = "forge-apron" if hearth else "forge-floor"
        for row in range(count):
            z = z0+(z1-z0)*row/count
            following = z0+(z1-z0)*(row+1)/count
            w = x1-x0
            middle = x0+w*(.38 if row%2==0 else .64)
            for col, (lo,hi) in enumerate(((x0,middle),(middle,x1))):
                slab = (lo+.004,hi-.004,.074,.120,z+.004,following-.004)
                finish_role = f"{palette}-{(row*3+col*5)%(3 if hearth else 4)}"
                board(kit, f"{label} {row+1}.{col+1}", slab, finish_role)
    # The original 1.74-H stair run is three individually stable stone blocks.
    for index, top in enumerate((.09,.06,.03)):
        a, b = 2.325+index*.20, 2.325+(index+1)*.20
        board(kit, f"Threshold step {index+1}", (-.87,.87,0,top,a,b), "forge-tread")
    return kit


def material_details(source, base):
    for part in source["parts"]:
        if part["role"] == "forge-floor-bed":
            continue
        for face, chart in zip(part["faces"],part["uvs"]):
            xyz=np.asarray(part["vertices"])[list(face)]
            if np.ptp(xyz[:,1])>1e-6 or xyz[0,1]<=.001:
                continue
            uv=np.asarray(chart)*source["atlasSize"]
            u,v=np.linalg.lstsq(np.column_stack((uv,np.ones(len(uv)))),xyz[:,[0,2]],rcond=None)[0].T
            lo=np.maximum(np.floor(uv.min(0)).astype(int)-2,0)
            hi=np.minimum(np.ceil(uv.max(0)).astype(int)+3,source["atlasSize"])
            yy,xx=np.mgrid[lo[1]:hi[1],lo[0]:hi[0]]
            x=u[0]*xx+u[1]*yy+u[2]
            z=v[0]*xx+v[1]*yy+v[2]
            scaled_x=x*11
            scaled_z=z*12
            mineral=(np.sin(scaled_x+np.sin(z*7))*np.sin(scaled_z+x*3)
                     +.42*np.sin(x*35-z*18)+.21*np.sin(x*114+z*107))
            soot=np.exp(-((x+1.54)/.77)**2-((z+1.26)/.86)**2)
            track=np.exp(-(x/.57)**4)*np.clip((z+1.48)*.39,0,1)
            splash=np.exp(-((z-2.84)/.22)**2)
            tone=(4.4*mineral-13*soot+8*track-7*splash)[...,None]
            patch=base[lo[1]:hi[1],lo[0]:hi[0]]
            patch[:]=np.rint(np.clip(patch.astype(float)+tone,0,255)).astype(np.uint8)


def primitive(model):
    return model.d["meshes"][0]["primitives"][0]


def triangles(model):
    draw = primitive(model)
    xyz=model.read(draw["attributes"]["POSITION"])
    return xyz[indices(model,draw,len(xyz)).reshape(-1,3)]


def image_view(model, image):
    info=model.d["bufferViews"][image["bufferView"]]
    pos=info.get("byteOffset",0)
    return bytes(model.buf[pos:pos+info["byteLength"]])


def near_batch(base, staged):
    source=surface.GLB(staged/ASSET)
    model=surface.GLB(base/NEAR)
    render=deepcopy(primitive(source))
    matches=[n["mesh"] for n in model.d["nodes"] if n.get("name")=="smith-main_floor"]
    target,=matches
    assert sum(n.get("mesh")==target for n in model.d["nodes"])==1
    host=model.d["meshes"][target]
    before=host["primitives"][0]["material"]
    assert sum(p["material"]==before for m in model.d["meshes"] for p in m["primitives"])==1
    material=deepcopy(source.d["materials"][render["material"]])
    for group in (material,material["pbrMetallicRoughness"]):
        for key,ref in group.items():
            if not key.endswith("Texture"):
                continue
            tex=deepcopy(source.d["textures"][ref["index"]])
            image=deepcopy(source.d["images"][tex["source"]])
            image["bufferView"]=model.view(image_view(source,image))
            tex["source"]=len(model.d["images"])
            model.d["images"].append(image)
            if "sampler" in tex:
                model.d["samplers"].append(deepcopy(source.d["samplers"][tex["sampler"]]))
                tex["sampler"]=len(model.d["samplers"])-1
            ref["index"]=len(model.d["textures"])
            model.d["textures"].append(tex)
    model.d["materials"][before]=material
    render["material"]=before
    render["attributes"]={key:model.acc(source.read(i),source.d["accessors"][i]["type"])
                          for key,i in render["attributes"].items()}
    if "indices" in render:
        index=render["indices"]
        render["indices"]=model.acc(source.read(index),"SCALAR",source.d["accessors"][index]["componentType"])
    host["primitives"]=[render]
    compact(model)
    path=staged/NEAR
    path.parent.mkdir(parents=True,exist_ok=True)
    model.save(path)
    before=surface.GLB(base/NEAR)
    written=surface.GLB(path)
    assert before.d["nodes"]==written.d["nodes"]
    for k, mesh in enumerate(before.d["meshes"]):
        if k!=target:
            a,=mesh["primitives"]
            b,=written.d["meshes"][k]["primitives"]
            assert list(a["attributes"])==list(b["attributes"])
            for key in a["attributes"]:
                np.testing.assert_array_equal(before.read(a["attributes"][key]),written.read(b["attributes"][key]))
            count=len(before.read(a["attributes"]["POSITION"]))
            np.testing.assert_array_equal(indices(before,a,count),indices(written,b,count))
    return len(written.d["meshes"])


def plan_tile(source, size):
    draw=primitive(source)
    pp=source.read(draw["attributes"]["POSITION"])
    coords=source.read(draw["attributes"]["TEXCOORD_0"])
    faces=indices(source,draw,len(pp)).reshape(-1,3)
    im=source.d["images"][0]
    with Image.open(io.BytesIO(image_view(source,im))) as decoded:
        image=np.asarray(decoded.convert("RGB"))
    height,width=image.shape[:2]
    low,high=SURVEY[:,[0,2]]
    v,u=np.mgrid[0:size,0:size]
    xx=low[0]+(u+.5)/size*(high[0]-low[0])
    zz=low[1]+(v+.5)/size*(high[1]-low[1])
    ceiling=np.full((size,size),-1.)
    tile=np.full((size,size,4),(120,114,103,255),dtype=np.uint8)
    for ids in faces:
        a,b,c=pp[ids]
        e,f=b-a,c-a
        area=-(e[0]*f[2]-e[2]*f[0])
        if area<=1.e-9:
            continue
        dx,dz=xx-a[0],zz-a[2]
        p=(dx*f[2]-dz*f[0])/-area
        q=(e[0]*dz-e[2]*dx)/-area
        h=a[1]+p*e[1]+q*f[1]
        hit=(p>=0)&(q>=0)&(p+q<=1)&(h>ceiling)
        if not hit.any():
            continue
        a_uv,b_uv,c_uv=coords[ids]
        uv=a_uv+(b_uv-a_uv)*p[hit,None]+(c_uv-a_uv)*q[hit,None]
        x,y=np.minimum(np.maximum((uv*(width,height)).astype(int),0),(width-1,height-1)).T
        tile[hit,:3]=image[y,x]
        ceiling[hit]=h[hit]
    assert (ceiling[zz<=2.325]>.1179).all(), "interior slab has a gap"
    return tile


def overview_batch(base,staged):
    old=surface.GLB(base/OVERHEAD)
    draw=primitive(old)
    xyz=old.read(draw["attributes"]["POSITION"])
    index=indices(old,draw,len(xyz)).reshape(-1,3)
    local=xyz[index]-SITE
    selected=((local>=SURVEY[0]-.00012)&(local<=SURVEY[1]+.00012)).all(axis=(1,2))
    previous=surface.GLB(base/ASSET)
    assert abs(area(local[selected])-area(triangles(previous)))<.0001
    section=np.unique(index[selected])
    assert not np.intersect1d(section,index[~selected]).size
    source=surface.GLB(staged/ASSET)
    tile=plan_tile(source,192)
    atlas_ref=old.d["images"][0]
    with Image.open(io.BytesIO(image_view(old,atlas_ref))) as source_image:
        atlas=source_image.convert("RGBA")
    cell=(1024,512)
    tile_bounds=(cell[0],cell[1],cell[0]+256,cell[1]+256)
    assert atlas.crop(tile_bounds).getchannel("A").getbbox() is None
    atlas.paste(Image.fromarray(np.pad(tile,((32,32),(32,32),(0,0)),mode="edge")),cell)
    stream=io.BytesIO()
    atlas.save(stream,format="PNG")
    atlas_ref["bufferView"]=old.view(stream.getvalue())
    uv=old.read(draw["attributes"]["TEXCOORD_0"])
    norm=(xyz[section][:,[0,2]]-SITE[[0,2]]-SURVEY[0,[0,2]])/np.ptp(SURVEY[:,[0,2]],axis=0)
    uv[section]=(norm*192+np.array(cell)+32)/atlas.size
    draw["attributes"]["TEXCOORD_0"]=old.acc(uv,"VEC2")
    compact(old)
    old.save(staged/OVERHEAD)
    return {"reassigned_triangles":int(selected.sum()),"changed_mesh_area_H2":float(area(local[selected])),
            "overview_triangles":len(index),"atlas_tile_px":192,"overview_draws":1}


def unwrap(work,base):
    path=work.parent/"white-assets"/ASSET
    white=path.read_bytes()
    maps(work,(NAME,),PATHS,PACK,details=material_details,packer=pack_charts)
    checker=work.parent/"checker-assets"/ASSET
    checker.parent.mkdir(parents=True,exist_ok=True)
    path.replace(checker)
    path.write_bytes(white)
    for stage in ("white-assets","checker-assets"):
        near_batch(base,work.parent/stage)


def final(work,base):
    finish(work,(NAME,),PATHS,(768,384,512))
    out=work.parent/"candidate-assets"
    model=surface.GLB(out/ASSET)
    tris=triangles(model)
    np.testing.assert_allclose(np.array([tris.min((0,1)),tris.max((0,1))]),SURVEY,atol=.00001)
    near=near_batch(base,out)
    high=overview_batch(base,out)
    data={"candidate_triangles":len(tris),"bounds_local_H":SURVEY.tolist(),
          "near_draws":near,"overhead":high,"step_heights_H":[.03,.06,.09,.12]}
    (work.parent/"assembly.json").write_text(json.dumps(data,indent=2)+"\n")


if __name__ == "__main__":
    cli=argparse.ArgumentParser(description=__doc__)
    cli.add_argument("stage",choices=("white","maps","finish"))
    cli.add_argument("--work",type=Path,required=True)
    cli.add_argument("--baseline",type=Path,default=GAME)
    args=cli.parse_args()
    if args.stage=="white":
        write_closed_white(floor(),args.work,ASSET,BAKE)
    else:
        {"maps":unwrap,"finish":final}[args.stage](args.work,args.baseline)
