"""Batch the catalog's wildflowers and grasses along the existing V6 verges."""

from collections import Counter
from dataclasses import dataclass
from functools import lru_cache
from hashlib import sha256
from io import BytesIO
import json
from math import cos, pi, sin
from pathlib import Path
from random import Random
import re
import sys

import numpy as np
from PIL import Image
from shapely import affinity
from shapely.geometry import Point, Polygon, box
from shapely.ops import unary_union

GAME = Path(__file__).resolve().parents[1]
YC012 = GAME.parents[2] / "YC-012A"
OUTPUT = GAME / "verge_plantings"
sys.path.insert(0, str(GAME/"catalog_battle"))
from build_draw_models import GLB, transform


CATALOG = {"grass": "004", "flower": "005", "shrub": "006", "reed": "007"}
# Cluster centers sit on the existing grass shoulders, with purposeful gaps between them.
CLUSTERS = {
    "dock": [
        (45.85,58.5,"cream",8), (47.53,57.9,"gold",11), (49.7,57.25,"cream",9),
        (51.14,58.38,"rose",9), (54.75,56.8,"gold",12), (56.55,60.15,"cream",10),
        (54.53,64.28,"rose",8), (46.48,63.67,"gold",8),
    ],
    "market": [
        (56.30,71.1,"cream",8), (60.25,70.9,"gold",9), (62.36,71.45,"rose",8),
        (65.43,72.65,"gold",8), (68.08,74.15,"cream",10), (71.5,76.3,"rose",10),
        (70.18,69.38,"gold",7), (61.05,77.62,"cream",7),
        (57.28,79.5,"cream",8), (59.6,79.26,"gold",8), (62.42,79.4,"rose",8),
        (69.31,77.68,"cream",9), (72.89,71.52,"gold",9),
    ],
    "bridge": [
        (74.05,66.25,"cream",9), (74.91,65.17,"gold",8),
        (76.43,70.88,"rose",8), (79.01,72.02,"cream",9), (82.10,69.30,"gold",7),
        (92.0,53.45,"cream",7), (94.32,52.01,"gold",8),
    ],
    "farm": [
        (137.30,101.0,"gold",9), (140.7,98.92,"cream",8), (143.22,106.2,"rose",8),
        (147.90,107.09,"gold",10), (151.98,105.52,"cream",9), (154.57,104.88,"gold",8),
    ],
}
REED_CENTERS = {
    "dock": ((45.15,56.96),(46.02,56.71),(54.72,54.87),(56.15,54.72),(58.14,54.48)),
    "market": ((63.22,53.78),(64.27,53.65),(65.31,53.54)),
    "bridge": ((75.93,61.9),(76.47,62.15),(77.10,62.24),(87.38,51.71),(89.98,51.86)),
}
HEIGHT = {"gold": (.19,.28), "cream": (.19,.28), "rose": (.20,.31),
          "grass": (.11,.22), "shrub": (.10,.16), "reed": (.27,.48)}


@dataclass
class Shape:
    positions: np.ndarray
    normals: np.ndarray
    uv: np.ndarray
    indices: np.ndarray
    image: bytes


@lru_cache(None)
def load_plant(kind):
    path=GAME/"catalog_life"/f"3D-VEG-{CATALOG[kind]}.glb"
    glb=GLB(path)
    doc=glb.d
    assert not doc.get("animations") and not doc.get("skins") and len(doc["materials"])==1
    nodes=doc["nodes"]
    positions,normals,uvs,indices=[],[],[],[]
    vertex_count=0

    def visit(index,parent):
        nonlocal vertex_count
        node=nodes[index]
        world=parent@transform(node)
        matrix=world[:3,:3]
        if "mesh" in node:
            for prim in doc["meshes"][node["mesh"]]["primitives"]:
                attributes=prim["attributes"]
                pos=glb.read(attributes["POSITION"])@matrix.T+world[:3,3]
                normal=glb.read(attributes["NORMAL"])@np.linalg.inv(matrix)
                uv=glb.read(attributes["TEXCOORD_0"])
                corners=glb.read(prim["indices"]).ravel().astype(np.uint32)
                if np.linalg.det(matrix)<0:
                    corners=corners.reshape(-1,3)[:,[0,2,1]].ravel()
                positions.append(pos)
                normals.append(normal/np.linalg.norm(normal,axis=1,keepdims=True))
                uvs.append(uv)
                indices.append(corners+vertex_count)
                vertex_count+=len(pos)
        for child in node.get("children",()):
            visit(child,world)

    for root in doc["scenes"][doc.get("scene",0)]["nodes"]:
        visit(root,np.eye(4))
    pos=np.concatenate(positions)
    low,high=pos.min(0),pos.max(0)
    pos=(pos-[(low[0]+high[0])*.5,low[1],(low[2]+high[2])*.5])/(high[1]-low[1])
    image,=doc["images"]
    view=doc["bufferViews"][image["bufferView"]]
    start=view.get("byteOffset",0)
    return Shape(pos,np.concatenate(normals),np.concatenate(uvs),
                 np.concatenate(indices),bytes(glb.buf[start:start+view["byteLength"]]))


def atlas():
    images={name:load_plant(name).image for name in CATALOG}
    assert len(set(images.values()))==1
    original=Image.open(BytesIO(images["flower"])).convert("RGBA")
    w,h=original.size
    full=Image.new("RGBA",(3*(w+8),h+8))
    rgba=np.array(original)
    r,g,b,alpha=rgba.astype(float).transpose(2,0,1)
    petals=(r>g*1.06)&(g>b*1.33)&(r>125)&(alpha>0)
    assert np.any(petals)
    regions={}
    for i,(name,shade) in enumerate((("gold",None),("cream",(235,222,177)),("rose",(206,148,142)))):
        pixels=rgba.copy()
        if shade:
            relative=(r[petals]/np.median(r[petals]))[:,None]
            pixels[petals,:3]=np.uint8(np.clip(np.array(shade)*relative,0,255))
        x,y=i*(w+8)+4,4
        pad=np.pad(pixels,((4,4),(4,4),(0,0)),mode="edge")
        full.paste(Image.fromarray(pad),(x-4,y-4))
        regions[name]=(np.array((x/full.width,y/full.height)),np.array((w/full.width,h/full.height)))
    return full,regions


def mesh_triangles(path):
    glb=GLB(path)
    positions=[]
    for mesh in glb.d["meshes"]:
        for prim in mesh["primitives"]:
            pos=glb.read(prim["attributes"]["POSITION"])
            indices=glb.read(prim["indices"]).ravel() if "indices" in prim else np.arange(len(pos))
            positions.append(pos[indices].reshape(-1,3,3))
    return np.concatenate(positions)


def footprint(path):
    triangles=mesh_triangles(path)[:,:,[0,2]]
    return unary_union([p for points in triangles if (p:=Polygon(points)).is_valid and p.area>1.e-7])


def keepouts():
    transport=(
        "quality_models/streets.glb","quality_models/doorways.glb","quality_models/market-bridge-plaza.glb",
        "scene_new/props_r04/dock-load-apron.glb","scene_new/props_r04/west-timber-bridge.glb",
    )
    parts=[footprint(GAME/name) for name in transport]
    registry=(YC012/"registry_data.lua").read_text(encoding="utf-8")
    pattern=r'\["id"\]="([^"]+_floor)"[^}]+?\["position"\]=\{([^}]+)\},\["yaw"\]=([0-9.-]+)'
    for name,coords,yaw in re.findall(pattern,registry):
        source=GAME/"quality_models"/(name+".glb")
        if source.is_file():
            x,_,z=map(float,coords.split(","))
            area=affinity.rotate(footprint(source),-float(yaw),origin=(0,0))
            parts.append(affinity.translate(area,x,z).buffer(.32))
    targets=registry.split('["targets"]={',1)[1].split('["spawn"]=',1)[0]
    for x,z in re.findall(r'\["point"\]=\{([\d.]+),([\d.]+)\}',targets):
        parts.append(Point(float(x),float(z)).buffer(1.18))
    parts.extend((
        Point(48.02254,61.0929).buffer(.83),
        box(48.10,50.85,54.25,56.29),  # berth, access, gangplank
        box(45.94,55.33,48.04,57.29),  # stone steps
        box(75.55,62.0,79.34,70.90),   # approach to main stone arch
        box(91.40,53.02,93.10,54.42),  # upper bridgehead rises above the terrain mesh
        Point(45.55,58.85).buffer(.22),
        Point(56.61,59.72).buffer(.24),
        Point(45.00,57.23).buffer(.18),
    ))
    return unary_union(parts)


def choose_plants(no_plant, water):
    rng=Random(1556)
    candidates={}
    for name,groups in CLUSTERS.items():
        plants=[]

        def plant(x,z,kind):
            shape=load_plant(kind if kind in CATALOG else "flower")
            size=rng.uniform(*HEIGHT[kind])
            if kind=="shrub":
                size=min(size,.45/np.max(np.ptp(shape.positions[:,[0,2]],axis=0)))
            radius=size*np.abs(shape.positions[:,[0,2]]).max()*1.43
            point=Point(x,z)
            if no_plant.distance(point)<radius+.19 or water.distance(point)<radius+.045:
                return False
            if any((a-x)**2+(b-z)**2<min(.24,.065+radius+r)**2 for _,a,b,_,_,r in plants):
                return False
            plants.append((kind,x,z,size,rng.uniform(0,2*pi),radius))
            return True

        for x,z,color,total in groups:
            count=0
            for _ in range(total*12):
                xx=x+rng.uniform(-.83,.83)
                zz=z+rng.uniform(-.51,.51)
                kind=color if count%3!=2 else "grass"
                if plant(xx,zz,kind):
                    count+=1
                    if count>=total:
                        break
            for i in range(9):
                kind="grass" if i<8 else "shrub"
                plant(x+rng.uniform(-1.05,1.05),z+rng.uniform(-.80,.80),kind)
        for x,z in REED_CENTERS.get(name,()):
            for i in range(8):
                a,b=x+rng.uniform(-.51,.51),z+rng.uniform(-.31,.31)
                if water.distance(Point(a,b))<.85:
                    plant(a,b,"reed" if i%3 else "grass")
        candidates[name]=plants
    return candidates


class Ground:
    def __init__(self):
        faces=mesh_triangles(GAME/"quality_models/land.glb")
        self.faces=faces
        uv=faces[:,:,[0,2]]
        self.u=uv[:,1]-uv[:,0]
        self.v=uv[:,2]-uv[:,0]
        self.det=self.u[:,0]*self.v[:,1]-self.u[:,1]*self.v[:,0]
        self.valid=np.abs(self.det)>1.e-7
        self.low=uv.min(1)
        self.high=uv.max(1)

    def height(self,x,z):
        p=np.array((x,z))
        keep=self.valid & (self.low<=p).all(1) & (self.high>=p).all(1)
        faces,u,v,det=self.faces[keep],self.u[keep],self.v[keep],self.det[keep]
        d=p-faces[:,0][:,[0,2]]
        a=(d[:,0]*v[:,1]-d[:,1]*v[:,0])/det
        b=(u[:,0]*d[:,1]-u[:,1]*d[:,0])/det
        good=(a>=-1.e-5)&(b>=-1.e-5)&(a+b<=1.00001)
        y=faces[:,0,1]+(faces[:,1,1]-faces[:,0,1])*a+(faces[:,2,1]-faces[:,0,1])*b
        return float(y[good].max()) if np.any(good) else None


def bake(name,plants,ground,tex,regions):
    positions,normals,uvs,indices,records=[],[],[],[],[]
    count=0
    for kind,x,z,size,angle,radius in plants:
        # The dock's south canopy has a wider native trunk exclusion than its low-poly stem.
        if name=="dock" and (x-57.55)**2+(z-60.09)**2<.48**2:
            continue
        y=ground.height(x,z)
        if y is None or y<-.07 or y>.09:
            continue
        source=load_plant(kind if kind in CATALOG else "flower")
        c,s=cos(angle),sin(angle)
        rot=np.array([[c,0,s],[0,1,0],[-s,0,c]])
        ground_point=np.array([x,y-.008,z])
        positions.append(source.positions@rot.T*size+ground_point)
        normals.append(source.normals@rot.T)
        origin,span=regions.get(kind,regions["gold"])
        assert source.uv.min()>-.00001 and source.uv.max()<1.00001,kind
        uvs.append(origin+source.uv*span)
        indices.append(source.indices+count)
        count+=len(source.positions)
        records.append(dict(kind=kind,x=round(x,5),y=round(y,5),z=round(z,5),
                            height=round(size,5),radius=round(radius,5)))
    assert records,name
    target=GLB()
    target.texture(tex)
    target.d["materials"][0].update(alphaMode="MASK",alphaCutoff=.05)
    target.d["materials"][0]["pbrMetallicRoughness"]["roughnessFactor"]=1
    target.d["nodes"]=[dict(mesh=0)]
    attributes={key:target.acc(np.concatenate(items),type)
                for key,items,type in (("POSITION",positions,"VEC3"),("NORMAL",normals,"VEC3"),("TEXCOORD_0",uvs,"VEC2"))}
    target.d["meshes"]=[dict(primitives=[dict(material=0,attributes=attributes,
        indices=target.acc(np.concatenate(indices),"SCALAR",5123 if count<=65536 else 5125))])]
    target.save(OUTPUT/(name+".glb"))
    return records


def main():
    OUTPUT.mkdir(exist_ok=True)
    no_plant=keepouts()
    river=footprint(GAME/"quality_models/river.glb")
    ground=Ground()
    tex,uv=atlas()
    records={name:bake(name,plants,ground,tex,uv) for name,plants in choose_plants(no_plant,river).items()}
    data=["return {"]
    for name,rows in records.items():
        coordinates=np.array([(p["x"],p["z"]) for p in rows])
        center=(coordinates.max(0)+coordinates.min(0))/2
        radius=np.linalg.norm(coordinates-center,axis=1).max()
        data.append(' {file="verge_plantings/%s.glb",x=%.4f,z=%.4f,range=%.2f},'%
                    (name,*center,14.5+radius))
        print(name,len(rows),dict(Counter(row["kind"] for row in rows)))
    (OUTPUT/"regions.lua").write_text("\n".join(data+["}",""]),encoding="utf-8")
    (OUTPUT/"placements.json").write_text(json.dumps(records,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
    for model,asset in CATALOG.items():
        path=GAME/"catalog_life"/f"3D-VEG-{asset}.glb"
        print(model,sha256(path.read_bytes()).hexdigest())


if __name__=="__main__":
    main()
