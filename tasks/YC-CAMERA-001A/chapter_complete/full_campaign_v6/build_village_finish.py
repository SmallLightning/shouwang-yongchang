"""Build V6 tile courses and joinery from the established building profiles."""
import argparse
import json
from math import ceil, cos, radians, sin
from pathlib import Path
import re

import numpy as np

from build_dock_structure import Structure, linear
from build_environment_finish import GLB, ROOT, STRUCTURES, TASKS, TERRAIN, colors, primitive, source

CONTRACT = json.loads((TASKS / "YC-012A/ASSET_CONTRACT.json").read_bytes())
TRIM = json.loads((ROOT.parent / TERRAIN / "objects.json").read_bytes())
BUILDINGS = {item["id"]: item for item in STRUCTURES}
WOOD = (112,78,51)
FRAME = (128,90,60)
SHUTTER = (103,78,58)
STONE = (128,119,103)


def box(mesh, x, y, z, w, h, d, color):
    mesh.timber((x-w/2,y,z),(x+w/2,y,z),d,h,color)


def roof(spec, detailed=True):
    p = spec["profileH"]
    width, depth = p["width"], p["depth"]
    reverse = spec["ridgeAxis"] != "across"
    if reverse:
        width, depth = depth, width
    a, b = width/2+p["overhang"], depth/2+p["overhang"]
    high, low = p["ridge"], p["eave"]
    family = spec["family"]
    pitch = .27 if family in ("hall", "grain") else .24
    n = ceil(2*a/pitch)
    lanes = np.linspace(-a,a,n+1)
    courses = np.linspace(0,b,ceil(b/.54)+1)
    trim = Structure()
    tile_colors = [(58,70,73),(62,74,76),(66,78,79),(61,73,77)]
    palette_shift = sum(ord(c) for c in spec["id"])
    def point(u, y, v):
        return (v,y,u) if reverse else (u,y,v)
    def plane(v):
        return high-(high-low)*abs(v)/b
    for side in (-1,1):
        for index,(start, end) in enumerate(zip(lanes,lanes[1:]) if detailed else ()):
            mid = (start+end)/2
            span = end-start
            profile = [(start,.039),(start+span*.20,.033),(mid,.009),(end-span*.20,.033),(end,.039)]
            for row,(inner, outer) in enumerate(zip(courses,courses[1:])):
                # A slight overlap at each course gives a visible leading edge.
                iv, ov = side*max(0,inner-.012), side*outer
                color = tile_colors[(index*7+row*3+palette_shift)%len(tile_colors)]
                for (u0,h0),(u1,h1) in zip(profile,profile[1:]):
                    q = [point(u0,plane(iv)+h0,iv), point(u1,plane(iv)+h1,iv),
                         point(u1,plane(ov)+h1+.009,ov), point(u0,plane(ov)+h0+.009,ov)]
                    trim.face(q,np.mean(q,axis=0)-[0,1,0],color)
                if row==len(courses)-2:
                    for (u0,h0),(u1,h1) in zip(profile,profile[1:]):
                        q = [point(u0,low+.004,ov),point(u1,low+.004,ov),
                             point(u1,low+h1+.009,ov),point(u0,low+h0+.009,ov)]
                        trim.face(q,np.mean(q,axis=0)-np.asarray(point(0,0,side)),(55,64,65))
        trim.timber(point(-a,low-.032,side*(b-.035)),point(a,low-.032,side*(b-.035)),.065,.085,WOOD)
    trim.timber(point(-a,high+.035,0),point(a,high+.035,0),.115,.085,(52,62,66))
    for edge in (-a,a):
        for side in (-1,1):
            trim.timber(point(edge,high+.014,0),point(edge,low+.013,side*b),.044,.047,(56,65,67))
    return trim


def lattice(mesh, x, y, z, width, height, side, solid=False):
    for u in (-width/2,width/2):
        box(mesh,x+u,y,z,.045,height+.042,.040,FRAME)
    for v in (-height/2,height/2):
        box(mesh,x,y+v,z,width,.045,.041,FRAME)
    if solid:
        box(mesh,x,y,z-side*.023,width-.041,height-.035,.035,SHUTTER)
    for u in (-.26,0,.26):
        box(mesh,x+width*u,y,z+side*.007,.025,height-.035,.025,WOOD)
    box(mesh,x,y,z+side*.009,width-.050,.026,.024,WOOD)
    box(mesh,x,y-height/2-.035,z+side*.014,width+.12,.046,.09,STONE)


def joinery(spec, side):
    mesh = Structure()
    p = spec["profileH"]
    w,d,e,pl = (p[k] for k in ("width","depth","eave","plinth"))
    door_w, door_h = (p[k] for k in ("doorWidth","doorHeight"))
    family = spec["family"]
    z = side*d/2
    open_shed = family in ("landing","stall")
    box(mesh,0,e-.089,z+side*.039,w-.02,.13,.106,WOOD)
    if open_shed:
        for x in (-w*.40,w*.40):
            mesh.timber((x,e-.30,z+side*.031),(x*.77,e-.12,z+side*.039),.055,.057,FRAME)
        return mesh
    posts = [-w/2+.09,w/2-.09]
    if side==1 and family not in ("hall",):
        posts += [-door_w/2-.12, door_w/2+.12]
    if family=="hall":
        for x in (-w*.41,-w*.22,w*.22,w*.41):
            # The hall's portico has its own physical timber posts and stone feet.
            box(mesh,x,pl+.061,z+side*.145,.21,.122,.22,STONE)
            box(mesh,x,(pl+e-.01)/2,z+side*.145,.128,e-pl-.11,.135,FRAME)
            box(mesh,x,e-.241,z+side*.137,.25,.11,.239,WOOD)
        box(mesh,0,e-.166,z+side*.145,w*.93,.129,.18,WOOD)
    for x in posts:
        box(mesh,x,pl+.063,z+side*.039,.154,.126,.129,STONE)
        box(mesh,x,(pl+e+.075)/2,z+side*.039,.092,e-pl-.17,.102,FRAME)
    spans = [(-w/2,-door_w/2-.09),(door_w/2+.09,w/2)] if side==1 else [(-w/2,w/2)]
    for lo,hi in spans:
        box(mesh,(lo+hi)/2,pl+.029,z+side*.014,hi-lo,.058,.068,STONE)
    if side==1:
        # The working shutter pivots on the opening's left edge.
        win_x = -w*.36+p["windowWidth"]/2
        win_y = pl+p["windowSill"]+p["windowHeight"]/2
        if spec["accessClass"] != "ambient":
            lattice(mesh,win_x,win_y,z-.040,p["windowWidth"]-.060,p["windowHeight"]-.055,side)
        if family=="grain":
            for x in (-w*.39,-w*.27,w*.27,w*.39):
                box(mesh,x,e-.38,z+.022,.106,.20,.047,SHUTTER)
        elif w>2.8:
            lattice(mesh,w*.30,win_y,z+.045,min(.59,w*.19),.43,side,True)
        box(mesh,0,pl+door_h+.118,z+.035,door_w+.13,.093,.103,WOOD)
    elif w>3.7:
        for x in (-w*.30,w*.30):
            lattice(mesh,x,pl+.97,z-.044,min(.65,w*.19),.48,side,True)
    return mesh


def from_model(glb):
    p=primitive(glb)
    attrs=p["attributes"]
    position=glb.read(attrs["POSITION"])
    normal=glb.read(attrs["NORMAL"])
    index=(glb.read(p["indices"]).ravel() if "indices" in p else np.arange(len(position)))
    color=np.ones_like(position)
    if "TEXCOORD_0" in attrs and glb.d.get("images"):
        _,image=colors(glb)
        uv=glb.read(attrs["TEXCOORD_0"])
        xy=np.clip((uv*image.size).astype(int),0,np.array(image.size)-1)
        color=linear(np.asarray(image)[xy[:,1],xy[:,0]])
    if "COLOR_0" in attrs:
        color *= glb.read(attrs["COLOR_0"])[:,:3]
    return position,normal,color,index


def subset(mesh, vertices, normals, color, indices):
    ids, rebuilt = np.unique(indices, return_inverse=True)
    mesh.positions.extend(vertices[ids])
    mesh.normals.extend(normals[ids])
    mesh.colors.extend(color[ids])
    mesh.indices.extend(rebuilt.tolist())


def wares(spec, key):
    m=GLB(source(TERRAIN/(key+".glb")))
    v,n,c,ids=from_model(m)
    faces=ids.reshape(-1,3)
    high=np.all(v[faces,1]>=1.63,axis=1)
    trim=Structure()
    subset(trim,v,n,c,faces[~high].ravel())
    if key.startswith("market-row") and "-03-" in key:
        return trim
    p=spec["profileH"]
    x=p["width"]*.28
    span=min(.92,p["width"]*.35)
    z=p["depth"]/2
    rise=max(1.94,p["plinth"]+p["doorHeight"]+.19)
    outer=z+.28
    cloth=(132,72,51) if "-01-" in key else (92,108,83) if "-02-" in key else (89,106,117)
    for section in range(5):
        lo=x-span/2+span*section/5
        hi=lo+span/5
        fabric=tuple(c+((section%3)-1)*10 for c in cloth)
        corners=[(lo,rise,z+.012),(hi,rise,z+.012),(hi,rise-.09,outer),(lo,rise-.09,outer)]
        lower = [(u,y-.008,v) for u,y,v in corners]
        trim.prism(lower,corners,fabric,0)
        box(trim,(lo+hi)/2,rise-.14,outer,hi-lo-.004,.084,.024,fabric)
    for side in (-1,1):
        u=x+side*span*.48
        trim.timber((u,rise-.27,z+.012),(u,rise-.103,outer),.035,.04,WOOD)
    return trim


def tactical(output):
    lookup=(ROOT.parent/"BattleWorldBatches.lua").read_text(encoding="utf8")
    names={key:re.findall(r'"([^"]+)"',re.search(key+r"=\{([^}]+)\}",lookup)[1])
           for key in ("registry","decor")}
    instances={obj["id"]:obj for obj in CONTRACT["instances"]}
    objects={obj["id"]:obj for obj in TRIM}
    meshes=[]
    for key in names["registry"]:
        obj=instances[key]
        path=Path(CONTRACT["variants"][obj["variant"]]["gray"])
        meshes.append((source(path),obj["position"],obj["yaw"]))
    for key in names["decor"]:
        obj=objects[key]
        path=TERRAIN/(key+".glb")
        if key.endswith("-tiles"):
            low = roof(BUILDINGS[obj["owner"]], detailed=False)
            parts = (np.asarray(low.positions),np.asarray(low.normals),np.asarray(low.colors),np.asarray(low.indices))
        else:
            parts = output/path if (output/path).exists() else source(path)
        meshes.append((parts,obj["pos"],obj["yaw"]))
    positions,normals,colors_out,indices=[],[],[],[]
    offset=0
    for path,pos,yaw in meshes:
        v,n,c,ids=path if isinstance(path,tuple) else from_model(GLB(path))
        a=radians(yaw)
        rot=np.array([[cos(a),0,sin(a)],[0,1,0],[-sin(a),0,cos(a)]])
        positions.append(v@rot.T+pos)
        normals.append(n@rot.T)
        colors_out.append(c)
        indices.append(ids.astype(np.int64)+offset)
        offset+=len(v)
    glb=GLB()
    glb.d["nodes"]=[{"mesh":0}]
    glb.d["materials"]=[{"doubleSided":True,"pbrMetallicRoughness":{"roughnessFactor":.90,"metallicFactor":0}}]
    attrs={key:glb.acc(np.concatenate(values),"VEC3") for key,values in (
        ("POSITION",positions),("NORMAL",normals),("COLOR_0",colors_out))}
    glb.d["meshes"]=[{"primitives":[{"attributes":attrs,"material":0,"indices":
        glb.acc(np.concatenate(indices),"SCALAR",5125 if offset>65535 else 5123)}]}]
    glb.save(output/TERRAIN/"tactical-rigid.glb")


def bake(output):
    for spec in STRUCTURES:
        name=spec["id"]
        roof(spec).save(output/TERRAIN/(name+"-tiles.glb"))
        for side,face in ((1,"front"),(-1,"rear")):
            joinery(spec,side).save(output/TERRAIN/(name+"-"+face+"-joinery.glb"))
    for obj in TRIM:
        if obj["id"].endswith("-wares"):
            wares(BUILDINGS[obj["owner"]],obj["id"]).save(output/TERRAIN/(obj["id"]+".glb"))
    # Retain the previous jars. Their separate short signs were mounted to the old awnings.
    shop=TERRAIN/"site-detail-shops.glb"
    v,n,c,ids=from_model(GLB(source(shop)))
    faces=ids.reshape(-1,3)
    trim=Structure()
    subset(trim,v,n,c,faces[np.all(v[faces,1]<.5,axis=1)].ravel())
    trim.save(output/shop)
    tactical(output)
    print(len(STRUCTURES),"roof and joinery sets and one tactical batch")


if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output",type=Path,required=True)
    args=parser.parse_args()
    assert args.output.resolve()!=ROOT.resolve(),"Bake into a review directory"
    bake(args.output)