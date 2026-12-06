"""Assemble registered V6 catalog scenery without touching terrain, AI or collisions."""
from collections import Counter
import csv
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
from shapely.geometry import LineString, Point, box, shape
from shapely.ops import unary_union

HERE=Path(__file__).resolve().parent
GAME=HERE.parent
sys.path.insert(0,str(GAME/"tools"))
from build_verge_plantings import GLB, Ground, footprint, keepouts, mesh_triangles, transform

YC012=GAME.parents[2]/"YC-012A"
ASSETS={
    "flower":("life","VEG-005"),"grass":("life","VEG-004"),"shrub":("life","VEG-006"),
    "reed":("life","VEG-007"),"lily":("life","VEG-008"),"sapling":("life","VEG-002"),
    "stone":("life","TRN-008"),"basket":("life","DAY-003"),"jar":("life","DAY-002"),
    "waterjar":("life","DAY-004"),"grain":("life","DAY-006"),"crate":("arch","FUR-005"),
    "produce":("life","DAY-009"),"cloth":("life","DAY-010"),"pole":("life","TOL-003"),
    "hoe":("life","TOL-001"),"cart":("life","TRN-007"),
}
# Anchor groups describe specific uses: loading, display, storage, laundry or work.
AREAS={
 "dock": (
  [(45.2,58.8),(47.5,60.0),(50.05,58.9),(54.7,60.5),(55.9,58.6),(49.2,65.1),(43.7,62.1),(55.9,64.2)],
  [(54.04,59.03,"crate grain basket"),(55.8,62.38,"pole basket jar"),(44.0,62.0,"waterjar crate basket")]),
 "market": (
  [(66.7,76.7),(68.9,76.9),(65.6,79.6),(61.2,79.45),(60.0,71.1),(57.0,70.0),(70.8,74.7),(64.5,83.4)],
  [(67.55,84.0,"produce basket jar"),(71.88,73.3,"crate cloth basket"),(69.98,79.88,"waterjar jar basket"),(54.1,83.65,"produce crate jar")]),
 "lanes": (
  [(54.8,68.6),(58.3,69.25),(63.7,66.75),(65.6,65.5),(70.5,63.5),(73.1,64.9),(76.7,73.85),(84.2,68.9),(97.4,54.5),(103.7,36)],
  [(63.25,69.4,"stone basket"),(70.55,66.15,"jar pole"),(73.2,74.25,"waterjar basket")]),
 "hall": (
  [(109.75,31.3),(110.9,33.7),(113.0,34.5),(118.45,33.2),(121.1,31.7),(121.4,35.6),(117.9,25.8),(106.7,36.3)],
  [(110.5,30.4,"waterjar jar basket"),(120.7,32.65,"crate jar basket"),(119.2,26.2,"waterjar crate")]),
 "homes": (
  [(49.9,34.5),(53.7,32.4),(61.3,34.35),(68.8,34.15),(76.6,33.3),(80.2,88.3),(85.5,84.9),(91.6,85.3),(91.6,90.6)],
  [(52.65,30.45,"waterjar jar basket"),(56.5,32.7,"waterjar cloth basket"),(63.6,33.2,"jar crate basket"),(77.6,84.2,"waterjar cloth basket"),(92.0,84.9,"jar basket crate")]),
 "granary": (
  [(101.0,90.1),(104.0,90.0),(105.4,98.6),(110.5,97.9),(103.3,100.5),(109.8,90.3),(99.0,95.0)],
  [(109.6,98.1,"grain crate basket"),(108.25,90.5,"cart grain crate"),(101.35,92.7,"grain pole basket")]),
 "fields": (
  [(140.1,102.0),(142.8,107.5),(145.1,109.1),(148.2,107.25),(150.9,105.3),(154.1,103.5),(158.5,105.6),(163.7,100.6)],
  [(143.85,108.16,"hoe basket waterjar"),(153.8,107.05,"cart grain crate"),(147.9,108.1,"hoe pole basket"),(160.8,102.1,"waterjar basket grain")]),
 "northbank": (
  [(48.5,40.4),(52.5,39.4),(59.2,42.0),(62.3,47.1),(67.9,44.9),(73.1,42.2),(83.8,36.9),(93.0,45.0)],
  [(47.5,42.05,"jar basket"),(67.5,37.45,"waterjar crate")]),
}
HEIGHT={
 "grass":(.12,.24),"flower":(.18,.33),"shrub":(.23,.43),"reed":(.35,.61),
 "lily":(.10,.16),"sapling":(.69,.90),"stone":(.16,.24),"basket":(.26,.40),
 "jar":(.30,.45),"waterjar":(.54,.66),"grain":(.33,.48),"crate":(.37,.56),
 "produce":(.21,.28),"cloth":(.18,.25),"pole":(.27,.34),"hoe":(.30,.42),"cart":(.56,.69),
}
TALL={"cart","sapling","waterjar"}


@lru_cache(None)
def asset(key):
    family,ident=ASSETS[key]
    path=GAME/f"catalog_{family}"/f"3D-{ident}.glb"
    model=GLB(path)
    d=model.d
    assert len(d["materials"])==1 and not d.get("animations") and not d.get("skins"),path
    position,normal,uv,indices=[],[],[],[]
    offset=0

    def walk(i,parent):
        nonlocal offset
        node=d["nodes"][i]
        world=parent@transform(node)
        matrix=world[:3,:3]
        if "mesh" in node:
            for prim in d["meshes"][node["mesh"]]["primitives"]:
                attr=prim["attributes"]
                pos=model.read(attr["POSITION"])@matrix.T+world[:3,3]
                normals=model.read(attr["NORMAL"])@np.linalg.inv(matrix)
                tex=model.read(attr["TEXCOORD_0"])
                ids=model.read(prim["indices"]).reshape(-1,3)
                if np.linalg.det(matrix)<0:
                    ids=ids[:,[0,2,1]]
                position.append(pos)
                normal.append(normals/np.linalg.norm(normals,axis=1,keepdims=True))
                uv.append(tex)
                indices.append(ids.ravel()+offset)
                offset+=len(pos)
        for child in node.get("children",()):
            walk(child,world)

    for i in d["scenes"][d.get("scene",0)]["nodes"]:
        walk(i,np.eye(4))
    p=np.concatenate(position)
    low,high=p.min(0),p.max(0)
    p=(p-[(low[0]+high[0])*.5,low[1],(low[2]+high[2])*.5])/(high[1]-low[1])
    mt=d["materials"][0]["pbrMetallicRoughness"]
    image=d["images"][d["textures"][mt["baseColorTexture"]["index"]]["source"]]
    view=d["bufferViews"][image["bufferView"]]
    start=view.get("byteOffset",0)
    tex=Image.open(BytesIO(model.buf[start:start+view["byteLength"]])).convert("RGBA")
    tex.thumbnail((256,256),Image.Resampling.NEAREST)
    uv=np.concatenate(uv)
    assert uv.min()>=-1e-5 and uv.max()<=1+1e-5,path
    radius=float(np.linalg.norm(p[:,[0,2]],axis=1).max())
    return path,p,np.concatenate(normal),uv,np.concatenate(indices),tex,radius


def paths_in(text,pattern):
    for line in re.findall(pattern,text):
        points=[tuple(map(float,m)) for m in re.findall(r"\{([\d.]+),([\d.]+)\}",line)]
        if points:
            yield Point(points[0]) if len(points)==1 else LineString(points)


def constraints():
    contract=json.loads((YC012/"ASSET_CONTRACT.json").read_bytes())
    old=json.loads((GAME/"verge_plantings/placements.json").read_bytes())
    routes=[]
    for path in (YC012/"march.lua",GAME/"FortMarch.lua"):
        routes.extend(paths_in(path.read_text(encoding="utf-8"),r"points(?:\"\])?=\{(.*?)\},(?:\[\"length\"\]|length)"))
    assert len(routes)>=29,len(routes)
    march=unary_union(routes)
    approach=GAME/"FortGateApproach.lua"
    approach_parts=list(paths_in(approach.read_text(encoding="utf-8"),r"points\s*=\s*\{(.*?)\}[^\S\r\n]*(?:\n|,)"))
    if approach_parts:
        march=march.union(unary_union(approach_parts))
    block=[keepouts(),Point(*contract["spawn"]).buffer(2.6)]
    for row in contract["buildings"].values():
        for key in ("footprint","collision"):
            if row.get(key):
                block.append(shape(row[key]).buffer(.13))
        for key in ("threshold","doorStand"):
            if row.get(key):
                block.append(Point(*row[key]).buffer(1.05))
        if row.get("hinge"):
            block.append(Point(*row["hinge"]).buffer(row["opening"][0]+.24))
    for row in contract["instances"]:
        if row.get("logical")=="fixture":
            if "collision" in row:
                block.append(shape(row["collision"]).buffer(.16))
            else:
                x,_,z=row["position"]
                block.append(Point(x,z).buffer(.32))
    dialogue=[Point(*t["point"]) for t in contract["targets"].values()]
    dialogue.extend(Point(*p) for p in ((47.1,57.46),(49.15,59.3),(115.43,32.47),(115.43,29.59),
                                         (109.8,37.6),(117.0,35.5),(68.11,73.55),(99.85,44.79)))
    dialogue=unary_union(dialogue)
    reserved=unary_union([*block,dialogue.buffer(2.10),march.buffer(1.15)])
    tall=unary_union([dialogue.buffer(4.7),march.buffer(1.85)])
    planted=[(r["x"],r["z"],r["radius"]) for rows in old.values() for r in rows]
    river=footprint(GAME/"quality_models/river.glb")
    track=LineString([tuple(map(float,t)) for t in re.findall(r"\{([\d.]+),\s*([\d.]+)\}",
            (GAME/"RiverTrack.lua").read_text(encoding="utf-8"))])
    return reserved,tall,march,river,track,planted


def survey():
    reserved,tall,march,river,track,planted=constraints()
    rng=Random(1538)
    terrain=Ground()
    records={}
    for zone,(beds,station_groups) in AREAS.items():
        accepted=[]
        def place(kind,x,z,station=None,aquatic=False):
            point=Point(x,z)
            h=rng.uniform(*HEIGHT[kind])
            h=min(h,.65/max(.15,asset(kind)[-1])) if station is None else h
            radius=asset(kind)[-1]*h
            if not 2<x<168 or not 10<z<109.5:
                return False
            if reserved.distance(point)<radius+.04 or (kind in TALL and tall.distance(point)<radius):
                return False
            if placed_near(x,z,radius,planted,station is not None):
                return False
            if aquatic:
                if river.boundary.distance(point)<radius+.13 or not river.covers(point) or track.distance(point)<2.45+radius:
                    return False
            else:
                y=terrain.height(x,z)
                if y is None or not -.041<y<.034 or river.distance(point)<radius+.055:
                    return False
            accepted.append(dict(key=kind,x=round(x,5),y=-.095 if aquatic else 0,
                  z=round(z,5),scale=round(h,5),yaw=round(rng.uniform(0,2*pi),5),
                  radius=round(radius,5),station=station))
            planted.append((x,z,radius))
            return True

        for number,(x,z,kinds) in enumerate(station_groups):
            keys=kinds.split()
            mark=f"{zone}-{number+1}"
            for dx,dz in ((0,0),(-.72,.36),(.68,.23),(0,-.78),(.74,-.63),(-.85,-.62),(-.42,.86),(.93,.72)):
                for bearing in (0,pi/2,pi,pi*1.5):
                    present=len(accepted)
                    if not place(keys[0],x+dx,z+dz,mark):
                        continue
                    root=accepted[-1]
                    for index,kind in enumerate(keys[1:]):
                        distance=root["radius"]+asset(kind)[-1]*HEIGHT[kind][1]+.13
                        angle=bearing+index*2.27
                        place(kind,root["x"]+cos(angle)*distance,root["z"]+sin(angle)*distance,mark)
                    if len(accepted)-present>=2:
                        break
                    for _ in range(len(accepted)-present):
                        accepted.pop()
                        planted.pop()
                else:
                    continue
                break

        for number,(x,z) in enumerate(beds):
            for i in range(44):
                kind=("flower","grass","grass","flower","shrub","stone")[i%6]
                if i<2 and zone in ("homes","lanes","northbank","hall") and number%4==1:
                    kind="sapling"
                xx=x+rng.uniform(-1.12,1.12)
                zz=z+rng.uniform(-.72,.72)
                place(kind,xx,zz)
                if sum((row["x"]-x)**2+(row["z"]-z)**2<1.45**2 for row in accepted)>=12:
                    break
        if zone in ("dock","northbank","lanes"):
            anchors={"dock":((50,54.7),(57.3,54.4)),"northbank":((58.4,49.6),(66.0,49.8)),
                     "lanes":((71.3,56.0),(73.1,55.3))}[zone]
            for x,z in anchors:
                for i in range(30):
                    xx,zz=x+rng.uniform(-1.3,1.3),z+rng.uniform(-1.2,1.2)
                    if river.distance(Point(xx,zz))<.92:
                        kind="lily" if river.covers(Point(xx,zz)) else "reed"
                        place(kind,xx,zz,aquatic=kind=="lily")
                    if sum((r["x"]-x)**2+(r["z"]-z)**2<1.7**2 and r["key"] in ("lily","reed") for r in accepted)>=5:
                        break
        records[zone]=accepted
    return records


def placed_near(x,z,radius,placed,is_prop):
    return any((x-a)**2+(z-b)**2 < (radius+r+(.10 if is_prop else .025))**2 for a,b,r in placed)


def atlas(records):
    used=sorted({r["key"] for rows in records.values() for r in rows})
    tile=264
    surface=Image.new("RGBA",(tile*5,tile*((len(used)+4)//5)),(0,0,0,0))
    uv={}
    for i,key in enumerate(used):
        tex=asset(key)[5]
        w,h=tex.size
        x,y=(i%5)*tile+4,(i//5)*tile+4
        pixels=np.pad(np.asarray(tex),((4,4),(4,4),(0,0)),mode="edge")
        surface.paste(Image.fromarray(pixels),(x-4,y-4))
        uv[key]=(np.array((x/surface.width,y/surface.height)),np.array((w/surface.width,h/surface.height)))
    return surface,uv


def bake(name,rows,texture,uvs):
    model=GLB()
    model.texture(texture)
    model.d["materials"][0].update(alphaMode="MASK",alphaCutoff=.06)
    model.d["nodes"]=[dict(mesh=0)]
    pos,norm,tex,indices=[],[],[],[]
    count=0
    for r in rows:
        _,p,n,uv,idx,_,_=asset(r["key"])
        c,s=cos(r["yaw"]),sin(r["yaw"])
        rotation=np.array(((c,0,s),(0,1,0),(-s,0,c)))
        pos.append(p@rotation.T*r["scale"]+[r["x"],r["y"],r["z"]])
        norm.append(n@rotation.T)
        begin,span=uvs[r["key"]]
        tex.append(begin+uv*span)
        indices.append(idx+count)
        count+=len(p)
    idx=np.concatenate(indices)
    attrs={key:model.acc(np.concatenate(data),typ) for key,typ,data in
           (("POSITION","VEC3",pos),("NORMAL","VEC3",norm),("TEXCOORD_0","VEC2",tex))}
    model.d["meshes"]=[dict(primitives=[dict(material=0,attributes=attrs,
                  indices=model.acc(idx,"SCALAR",5123 if count<=65536 else 5125))])]
    model.save(HERE/(name+".glb"))
    return len(idx)//3


def remove_native_rejections(records):
    with (HERE/"excluded-sites.csv").open(newline="",encoding="utf-8") as f:
        refused={(r["zone"],r["key"],float(r["x"]),float(r["z"])) for r in csv.DictReader(f)}
    result={}
    for zone,rows in records.items():
        valid=[r for r in rows if (zone,r["key"],r["x"],r["z"]) not in refused]
        groups=Counter(r["station"] for r in valid if r["station"])
        result[zone]=[r for r in valid if not r["station"] or groups[r["station"]]>=2]
    return result


def main():
    records=remove_native_rejections(survey())
    texture,regions=atlas(records)
    summary={}
    lua=["return {"]
    probes=["return {"]
    for zone,rows in records.items():
        assert rows,zone
        tri=bake(zone,rows,texture,regions)
        pts=np.array([(r["x"],r["z"]) for r in rows])
        low,high=pts.min(0),pts.max(0)
        lua.append(' {path="scene_dressing/%s.glb",x0=%.4f,x1=%.4f,z0=%.4f,z1=%.4f},'%(
                   zone,low[0],high[0],low[1],high[1]))
        for r in rows:
            probes.append(' {"%s","%s",%.5f,%.5f,%.5f,%.5f,%.5f},'%(
                   zone,r["key"],r["x"],r["y"],r["z"],r["radius"],r["scale"]))
        groups=Counter(r["station"] for r in rows if r["station"])
        assert all(2<=n<=4 for n in groups.values())
        summary[zone]=dict(instances=len(rows),groups=len(groups),primitives=1,triangles=tri,kinds=dict(Counter(r["key"] for r in rows)))
    sources={str(asset(k)[0].relative_to(GAME)).replace("\\","/"):sha256(asset(k)[0].read_bytes()).hexdigest()
             for k in sorted({r["key"] for rows in records.values() for r in rows})}
    (HERE/"batches.lua").write_text("\n".join(lua+["}",""]),encoding="utf-8")
    (HERE/"probes.lua").write_text("\n".join(probes+["}",""]),encoding="utf-8")
    (HERE/"placements.json").write_text(json.dumps(dict(regions=summary,placements=records,sources=sources),indent=2)+"\n",encoding="utf-8")
    print(json.dumps(summary,indent=2))


if __name__=="__main__":
    main()
