"""Prepare the seven r02 prop UVs and assemble the baked map render batches."""

import argparse
import io
import json
import math
from pathlib import Path
import sys

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

from build_layout import Geometry, perimeter, read
from layout_parts import DESIGNS, build

AUTHORING = Path(__file__).resolve().parent
sys.path.insert(0, str(AUTHORING.parents[4] / "YC-012A/tools"))
from glb import GLB

PROP_ATLAS = 512
MAP_ATLAS = 2048
MAP_WIDTH, MAP_DEPTH = 170.35519, 111.61
PAD = 4
MATERIALS = {
    "wood": ((119,89,61), .82, "wood"),
    "wood-light": ((143,112,80), .81, "wood"),
    "beam": ((93,70,52), .86, "wood"),
    "stone": ((132,131,115), .91, "stone"),
    "tile": ((71,88,89), .77, "tile"),
    "tile-light": ((79,95,93), .83, "tile"),
    "canvas": ((120,93,62), .97, "cloth"),
    "canvas-light": ((154,130,89), .95, "cloth"),
    "bamboo": ((119,119,72), .88, "wood"),
}


def unit(vector):
    return vector / np.linalg.norm(vector)


def local_projection(vertices):
    following = np.roll(vertices,-1,axis=0)-vertices
    normal = unit(np.cross(following[0],following[1]))
    tangent = unit(following[np.argmax(np.linalg.norm(following, axis=1))])
    bitangent = np.cross(normal,tangent)
    planar = vertices @ np.array([tangent,bitangent]).T
    return planar-planar.min(0)


def prop_uvs(asset, densities=(150,120,96,72,56,44,36,30,24),packer=None):
    charts = []
    for part in asset.parts:
        xyz = np.array(part["vertices"])
        for index, face in enumerate(part["faces"]):
            projected = local_projection(xyz[list(face)])
            charts.append((part,index,projected))
        part["uvs"] = [None] * len(part["faces"])

    # The packing rectangles include a margin on each side of each unique island.
    for density in densities:
        widths = {i: (np.ceil(uv.max(0)*density)+2*PAD+2).astype(int)
                  for i,(_,_,uv) in enumerate(charts)}
        if packer:
            packing=packer(widths,PROP_ATLAS)
            if len(packing)==len(charts):
                break
            continue
        x = y = height = 0
        packing = {}
        for i in sorted(widths,key=lambda item: tuple(widths[item][::-1]),reverse=True):
            w,h = widths[i]
            if x+w > PROP_ATLAS:
                x,y,height = 0,y+height,0
            if y+h > PROP_ATLAS or w > PROP_ATLAS:
                break
            packing[i] = (x,y,w,h)
            x += w
            height = max(height,h)
        if len(packing) == len(charts):
            break
    else:
        raise ValueError(f"UV atlas full for {asset.name}")

    base = np.full((PROP_ATLAS,PROP_ATLAS,3),121,np.uint8)
    orm = np.full_like(base,(255,230,0))
    detail = np.zeros((PROP_ATLAS,PROP_ATLAS),np.float32)
    for i,(part,index,projected) in enumerate(charts):
        x,y,w,h = packing[i]
        uv = projected*density
        uv[:,1] = -uv[:,1]+uv[:,1].max()
        part["uvs"][index] = ((uv+[x+PAD+.5,y+PAD+.5])/PROP_ATLAS).tolist()
        base[y:y+h,x:x+w],orm[y:y+h,x:x+w],detail[y:y+h,x:x+w] = paint(
            part["role"],w,h,density,i
        )
    return base,orm,detail,density


def paint(role,w,h,density,seed):
    color,roughness,style = MATERIALS[role]
    y,x = np.indices((h,w),dtype=np.float32)/density
    rng = np.random.default_rng(seed)
    fine = rng.uniform(-1,1,(h,w))
    broad = np.sin(x*12+seed)*np.cos(y*9+seed*.3)
    if style == "wood":
        grain = np.sin(y*106 + 2.4*np.sin(x*6+seed) + 1.15*np.sin(y*24-x*4))
        relief = .5*grain + .16*fine
        tone = 6*relief + 4*broad
    elif style == "tile":
        grooves = np.clip((.13-np.minimum((x+.19)% .28,.28-(x+.19)% .28))/.045,0,1)
        relief = .7*grooves+.15*fine
        tone = 8*(grooves-.5)+3*broad+1.6*fine
    elif style == "cloth":
        weave = np.sin(x*125)*np.cos(y*126)
        relief = .32*weave+.10*fine
        tone = 3.0*weave+2.8*broad
    else:
        relief = .28*fine+.26*broad
        tone = 4.7*fine+3.5*broad
    edge = np.minimum.reduce([x,y,x.max()-x,y.max()-y])
    wear = np.exp(-np.abs(edge-PAD/density)*density*.24)
    base = np.clip(np.asarray(color)[None,None,:]+(tone+2.8*wear)[...,None],0,255).astype(np.uint8)
    orm = np.zeros((h,w,3),np.uint8)
    orm[:,:,0] = 255
    orm[:,:,1] = np.clip(255*roughness+fine*5-6*wear,0,255).astype(np.uint8)
    return base,orm,relief


def images(folder,base,orm,normal):
    for name,pixels in (("basecolor",base),("orm",orm),("normal",normal)):
        Image.fromarray(pixels,"RGB").save(folder/f"{name}.png")


def prepare(work,placements):
    for p in placements:
        asset=build(p)
        directory=work/asset.name
        directory.mkdir(parents=True,exist_ok=True)
        base,orm,detail,density=prop_uvs(asset)
        Image.fromarray(base,"RGB").save(directory/"basecolor.png")
        Image.fromarray(orm,"RGB").save(directory/"orm.png")
        np.save(directory/"relief.npy",detail)
        source={"id":asset.name,"parts":asset.parts,"size":asset.size,"uvPixelsPerH":density}
        (directory/"mesh.json").write_text(json.dumps(source,ensure_ascii=False),encoding="utf-8")


def encoded_normal(relief,strength,baked=None):
    dy,dx = np.gradient(relief)
    displacement = np.stack([-dx*strength,-dy*strength,np.zeros_like(dx)],axis=-1)
    if baked is None:
        vector = displacement
        vector[:,:,2] = 1
    else:
        vector = np.asarray(baked,dtype=np.float32)/127.5-1
        covered = vector[:,:,2] > .25
        vector[~covered] = [0,0,1]
        # Blender bakes +V upwards; the GLB UV and image have V pointing downwards.
        vector[:,:,1] *= -1
        vector += displacement
    vector /= np.maximum(1e-5,np.linalg.norm(vector,axis=-1,keepdims=True))
    return np.clip((vector+1)*127.5+.5,0,255).astype(np.uint8)


def path_boundary(points,width):
    """One non-overlapping road ribbon with mitered joins and consistent width."""
    centers = np.array(points,dtype=float)
    segments = np.diff(centers,axis=0)
    segments /= np.linalg.norm(segments,axis=1,keepdims=True)
    offsets = np.column_stack((-segments[:,1],segments[:,0]))
    joins = [offsets[0]]
    for a,b in zip(offsets,offsets[1:]):
        miter = unit(a+b)
        joins.append(miter / np.dot(miter,b))
    joins.append(offsets[-1])
    expanded = np.array(joins)*width*.5
    return np.concatenate((centers+expanded,(centers-expanded)[::-1])).tolist()


def ground_faces(layout,additions):
    rows = []
    for key,height in (("landscape",.012),("plots",.018),("new_paths",.026)):
        for row in layout[key]:
            if row.get("surface")=="base-land":
                continue
            polygon = row["polygon"] if key != "new_paths" else path_boundary(row["points"],row["width"])
            rows.append((polygon,height,row.get("kind","lane")))
    rows.extend((row["polygon"],.034,row["kind"]) for row in additions["surfaces"])
    return rows


def soft_noise(seed,scale):
    rng = np.random.default_rng(seed)
    values = rng.integers(0,255,(scale,scale),dtype=np.uint8)
    return np.asarray(Image.fromarray(values).resize((MAP_ATLAS,MAP_ATLAS),Image.Resampling.BICUBIC),
                      dtype=np.float32)/255-.5


def ground_texture(layout,rows,work):
    ground = (125,135,94)
    palette = {
        "grove": (107,121,82), "orchard": (121,133,85), "meadow": (125,135,94),
        "reeds": (112,128,89), "paving": (155,153,132), "stone": (162,158,142),
        "courtyard": (145,127,99), "work": (150,130,99), "canopy": (139,119,93),
        "garden": (110,119,77), "lane": (154,142,112), "drain": (109,130,118),
        "slope": (112,126,83),
    }
    height=np.zeros((MAP_ATLAS,MAP_ATLAS),dtype=np.float32)
    rough=np.full_like(height,234)
    rgb=np.empty((MAP_ATLAS,MAP_ATLAS,3),dtype=np.float32)
    rgb[:]=ground
    y,x = np.indices(height.shape,dtype=np.float32)
    x *= MAP_WIDTH/MAP_ATLAS
    y *= MAP_DEPTH/MAP_ATLAS
    broad = soft_noise(29,103)
    detail = soft_noise(83,541)*.45+broad*.55
    row_index = np.floor(y/.45)
    slab_x = np.mod(x+.30*np.mod(row_index,2)+.018*broad,.63)
    slab_y = np.mod(y+.008*broad,.45)
    mortar=np.minimum(np.minimum(slab_x,.63-slab_x)/.045,
                      np.minimum(slab_y,.45-slab_y)/.035).clip(0,1)
    stone_tone = (mortar-.8)*16 + 4*np.sin(np.floor((x+.30*np.mod(row_index,2))/.63)*123.5+row_index*83)
    planted = .5+.5*np.cos(x*math.tau/.58)
    growth = planted**3 * (broad+.6)
    all_rows = [(row["polygon"],0,"slope") for row in layout["cuts"]
                if row.get("surface")!="base-land"]+rows
    for points,_,kind in all_rows:
        shape = Image.new("L",(MAP_ATLAS,MAP_ATLAS),0)
        ImageDraw.Draw(shape).polygon([(px*MAP_ATLAS/MAP_WIDTH,pz*MAP_ATLAS/MAP_DEPTH)
                                       for px,pz in points], fill=255)
        box = shape.getbbox()
        xp,yp,x1,y1 = box
        mask = shape.crop(box).filter(ImageFilter.GaussianBlur(2.1))
        weight = np.asarray(mask,dtype=np.float32)/255
        sl = np.s_[yp:y1,xp:x1]
        tint = detail[sl]*15+broad[sl]*11
        relief = detail[sl]*.45
        roughness = 230
        if kind in ("paving","stone"):
            tint = tint+stone_tone[sl]
            relief = relief+mortar[sl]*.6
        elif kind == "drain":
            tint = tint+5*np.cos(y[sl]*12+broad[sl])
            roughness=190
        elif kind == "garden":
            tint = tint+17*growth[sl]
            relief = relief+growth[sl]*.4
        elif kind in ("grove","orchard","meadow","reeds","slope"):
            tint = tint+14*broad[sl]
        rgb[sl] = rgb[sl]*(1-weight[...,None])+(np.array(palette[kind])+tint[...,None])*weight[...,None]
        rough[sl] = rough[sl]*(1-weight)+roughness*weight
        height[sl] = height[sl]*(1-weight)+relief*weight
    orm=np.zeros(rgb.shape,np.uint8)
    orm[:,:,0]=255
    orm[:,:,1]=rough.astype(np.uint8)
    base=np.clip(rgb,0,255).astype(np.uint8)
    normal=encoded_normal(height,.23)
    folder=work/"ground"
    folder.mkdir(exist_ok=True)
    images(folder,base,orm,normal)
    return (base,orm,normal)


def attributes(faces):
    points,normal,uvs,tangents = [],[],[],[]
    for face,pair in faces:
        vertices = np.array(face)
        mapped = np.array(pair)
        v1,v2 = vertices[1:3]-vertices[0]
        t1,t2 = mapped[1:3]-mapped[0]
        n = unit(np.cross(v1,v2))
        sign = np.sign(t1[0]*t2[1]-t2[0]*t1[1])
        tangent = unit((v1*t2[1]-v2*t1[1])*sign)
        for i in range(1,len(vertices)-1):
            for j in (0,i,i+1):
                points.append(vertices[j]);uvs.append(mapped[j])
                normal.append(n);tangents.append((*tangent,sign))
    return {"POSITION":points,"NORMAL":normal,"TEXCOORD_0":uvs,"TANGENT":tangents}


def prop_faces(source,placement=None,tile=None):
    def at(v):
        if placement is None:
            return v
        x,y,z = v
        px,pz = placement["center"]
        a = math.radians(placement["yaw"])
        return (px+math.cos(a)*x-math.sin(a)*z,y,pz+math.sin(a)*x+math.cos(a)*z)
    for part in source["parts"]:
        for face,uv in zip(part["faces"],part["uvs"]):
            mapped = uv if tile is None else [((u+tile[0])/4,(v+tile[1])/2) for u,v in uv]
            yield [at(part["vertices"][i]) for i in face],mapped


def material(glb,arrays):
    glb.d.setdefault("images",[])
    glb.d.setdefault("textures",[])
    glb.d["samplers"]=[{"magFilter":9728,"minFilter":9987,"wrapS":33071,"wrapT":33071}]
    ids=[]
    for array in arrays:
        stream=io.BytesIO()
        Image.fromarray(array,"RGB").save(stream,format="PNG")
        index=len(glb.d["images"])
        glb.d["images"].append({"bufferView":glb.view(stream.getvalue()),"mimeType":"image/png"})
        ids.append(len(glb.d["textures"]))
        glb.d["textures"].append({"source":index,"sampler":0})
    base,orm,normal=ids
    glb.d["materials"].append({
        "pbrMetallicRoughness":{"baseColorTexture":{"index":base},"metallicRoughnessTexture":{"index":orm},
                                "metallicFactor":1,"roughnessFactor":1},
        "normalTexture":{"index":normal},
    })
    return len(glb.d["materials"])-1


def export(path,groups):
    output = GLB()
    output.d["asset"]["generator"]="Yongchang r02 surface finish"
    primitives=[]
    for data,pictures in groups:
        primitive={"attributes":{key:output.acc(values,f"VEC{len(values[0])}")
                                 for key,values in data.items()},
                   "material":material(output,pictures)}
        primitives.append(primitive)
    output.d["nodes"]=[{"mesh":0}]
    output.d["meshes"]=[{"primitives":primitives}]
    output.save(path)


def finish(work,output,layout,additions,placements):
    output.mkdir(parents=True,exist_ok=True)
    combined = [np.zeros((2*PROP_ATLAS,4*PROP_ATLAS,3),dtype=np.uint8) for _ in range(3)]
    painted = []
    for i,p in enumerate(placements):
        directory=work/p["id"]
        source=json.loads((directory/"mesh.json").read_text(encoding="utf-8"))
        detail=np.load(directory/"relief.npy")
        bake=Image.open(directory/"baked-normal.png").convert("RGB")
        base=np.asarray(Image.open(directory/"basecolor.png").convert("RGB"))
        orm=np.asarray(Image.open(directory/"orm.png").convert("RGB"))
        normal=encoded_normal(detail,.31,bake)
        pictures=(base,orm,normal)
        Image.fromarray(normal,"RGB").save(directory/"normal.png")
        export(output/(p["id"]+".glb"),[(attributes(prop_faces(source)),pictures)])
        tile=(i%4,i//4)
        x,y=(q*PROP_ATLAS for q in tile)
        for atlas,region in zip(combined,pictures):
            atlas[y:y+PROP_ATLAS,x:x+PROP_ATLAS]=region
        painted.extend(prop_faces(source,p,tile))

    rows=ground_faces(layout,additions)
    ground=Geometry()
    for points,y,kind in rows:
        ground.polygon(points,y,kind)
    perimeter(ground,layout)
    terrain=[]
    for points,_ in ground.groups.values():
        for i in range(0,len(points),3):
            triangle=points[i:i+3]
            terrain.append((triangle,[(x/MAP_WIDTH,z/MAP_DEPTH) for x,_,z in triangle]))
    export(output/"map-batch.glb",[(attributes(terrain),ground_texture(layout,rows,work)),
                                  (attributes(painted),combined)])


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("phase",choices=("prepare","finish"))
    parser.add_argument("--work",type=Path,required=True)
    parser.add_argument("--output",type=Path)
    args=parser.parse_args()
    layout,additions=(read(name) for name in ("layout-r01.json","layout-r02-additions.json"))
    placements=[p for p in additions["placements"] if p["id"] in DESIGNS]
    if args.phase=="prepare":
        prepare(args.work,placements)
    elif args.output is None:
        parser.error("--output is required for finish")
    else:
        finish(args.work,args.output,layout,additions,placements)


if __name__=="__main__":
    main()
