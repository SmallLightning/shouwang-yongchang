"""Build the map overlay assets from the approved X/Z layout."""
import io
import json
import math
import struct
import uuid
from collections import defaultdict
from pathlib import Path
from PIL import Image


AUTHORING = Path(__file__).resolve().parent
RUNTIME = AUTHORING.parents[1]
ASSETS = RUNTIME / "scene_new/layout_r02"


def read(name):
    return json.loads((AUTHORING / name).read_text(encoding="utf-8"))


def lua(value):
    if isinstance(value, dict):
        return "{" + ",".join(f"[{lua(k)}]={lua(v)}" for k, v in value.items()) + "}"
    if isinstance(value, (tuple, list)):
        return "{" + ",".join(map(lua, value)) + "}"
    if isinstance(value, str):
        return json.dumps(value, ensure_ascii=False)
    return f"{value:.8g}"


class Geometry:
    def __init__(self):
        self.groups = defaultdict(lambda: [[], []])

    def face(self, points, color):
        a,b,c = points[:3]
        u = [v-w for v,w in zip(b,a)]
        v = [v-w for v,w in zip(c,a)]
        nx = (u[1]*v[2]-u[2]*v[1],u[2]*v[0]-u[0]*v[2],u[0]*v[1]-u[1]*v[0])
        length = math.hypot(*nx)
        if length < 1e-8:
            return
        pos,norm = self.groups[color]
        for i in range(1,len(points)-1):
            pos.extend((a,points[i],points[i+1]))
            norm.extend([tuple(q/length for q in nx)]*3)

    def box(self,x,y,z,w,h,d,color):
        x0,x1=x-w/2,x+w/2
        y0,y1=y-h/2,y+h/2
        z0,z1=z-d/2,z+d/2
        a,b,c,e=(x0,y0,z0),(x1,y0,z0),(x1,y0,z1),(x0,y0,z1)
        f,g,k,m=(x0,y1,z0),(x1,y1,z0),(x1,y1,z1),(x0,y1,z1)
        for face in ((a,b,c,e),(f,m,k,g),(a,f,g,b),(b,g,k,c),(c,k,m,e),(e,m,f,a)):
            self.face(face,color)

    def polygon(self, points, y, color):
        for tri in triangulate(points):
            self.face([(x,y,z) for x,z in reversed(tri)],color)

    def append(self,other,pos,yaw):
        x,y,z=pos
        a=math.radians(yaw)
        c,s=math.cos(a),math.sin(a)
        for color,(positions,normals) in other.groups.items():
            dest_pos,dest_norm=self.groups[color]
            dest_pos.extend((x+c*px+s*pz,y+py,z-s*px+c*pz) for px,py,pz in positions)
            dest_norm.extend((c*nx+s*nz,ny,-s*nx+c*nz) for nx,ny,nz in normals)

    def export(self, path):
        payload,views,access=bytearray(),[],[]
        positions,normals,uv=[],[],[]
        count=len(self.groups)
        texture=Image.new("RGB",(count*8,8))
        for i,(color,(verts,norm)) in enumerate(self.groups.items()):
            texture.paste(tuple(bytes.fromhex(color)),(i*8,0,(i+1)*8,8))
            positions.extend(verts);normals.extend(norm);uv.extend([((i+.5)/count,.5)]*len(verts))
        for attr in (positions,normals,uv):
            start=len(payload)
            width=len(attr[0])
            for v in attr:
                payload.extend(struct.pack(f"<{width}f",*v))
            views.append({"buffer":0,"byteOffset":start,"byteLength":len(payload)-start,"target":34962})
            access.append({"bufferView":len(views)-1,"componentType":5126,"count":len(attr),"type":f"VEC{width}",
                           "min":list(map(min,zip(*attr))),"max":list(map(max,zip(*attr)))})
        stream=io.BytesIO()
        texture.save(stream,format="PNG")
        picture=stream.getvalue()
        views.append({"buffer":0,"byteOffset":len(payload),"byteLength":len(picture)})
        payload.extend(picture)
        payload.extend(bytes(-len(payload)%4))
        material={"pbrMetallicRoughness":{"baseColorTexture":{"index":0},"metallicFactor":0,"roughnessFactor":.94}}
        primitive={"attributes":{"POSITION":0,"NORMAL":1,"TEXCOORD_0":2},"material":0}
        spec={"asset":{"version":"2.0"},"scene":0,"scenes":[{"nodes":[0]}],"nodes":[{"mesh":0}],
              "meshes":[{"primitives":[primitive]}],"materials":[material],"buffers":[{"byteLength":len(payload)}],
              "images":[{"bufferView":3,"mimeType":"image/png"}],"textures":[{"source":0,"sampler":0}],
              "samplers":[{"magFilter":9728,"minFilter":9728,"wrapS":33071,"wrapT":33071}],
              "bufferViews":views,"accessors":access}
        desc=json.dumps(spec,separators=(",",":")).encode()
        desc+=b" "*(-len(desc)%4)
        path.write_bytes(struct.pack("<4sII",b"glTF",2,28+len(desc)+len(payload))
                         +struct.pack("<I4s",len(desc),b"JSON")+desc
                         +struct.pack("<I4s",len(payload),b"BIN\0")+payload)


def triangulate(points):
    def turn(a,b,c):
        return (b[0]-a[0])*(c[1]-a[1])-(b[1]-a[1])*(c[0]-a[0])
    poly = list(points)
    if sum(a[0]*b[1]-a[1]*b[0] for a,b in zip(poly,poly[1:]+poly[:1])) < 0:
        poly.reverse()
    while len(poly)>3:
        for i,b in enumerate(poly):
            a,c=poly[i-1],poly[(i+1)%len(poly)]
            if turn(a,b,c) < 1e-6:
                continue
            if any(min(turn(a,b,q),turn(b,c,q),turn(c,a,q))>=-1e-7 for q in poly if q not in (a,b,c)):
                continue
            yield a,b,c
            del poly[i]
            break
        else:
            raise ValueError(f"Cannot triangulate {points}")
    yield poly


def segment(geo,a,b,width,y,color):
    dx,dz=b[0]-a[0],b[1]-a[1]
    gap=math.hypot(dx,dz)
    nx,nz=-dz*width/2/gap,dx*width/2/gap
    geo.polygon([[a[0]+nx,a[1]+nz],[b[0]+nx,b[1]+nz],[b[0]-nx,b[1]-nz],[a[0]-nx,a[1]-nz]],y,color)


def ground(geo, layout, additions):
    for row in layout["landscape"]:
        if row.get("surface")=="base-land":
            continue
        geo.polygon(row["polygon"],.012,{"grove":"72825c","orchard":"7d8a5b","meadow":"8c8d67","reeds":"78866a"}[row["kind"]])
    for row in layout["plots"]:
        tint={"paving":"afa38c","courtyard":"a78e71","canopy":"a78e71","garden":"77845b"}[row["kind"]]
        geo.polygon(row["polygon"],.018,tint)
        if row["kind"]=="garden":
            poly=row["polygon"]
            for k in range(3):
                u=.31+.16*k
                x,z=(sum(p[i] for p in poly)/len(poly) for i in (0,1))
                pa=[x+(poly[0][0]-x)*u,z+(poly[0][1]-z)*u+.2]
                pb=[x+(poly[1][0]-x)*u,z+(poly[1][1]-z)*u+.2]
                segment(geo,pa,pb,.14,.023,"62724d")
    for row in layout["new_paths"]:
        for a,b in zip(row["points"],row["points"][1:]):
            segment(geo,a,b,row["width"],.026,"aead91")
            # Join continuous strips at turns without adding a raised step.
            angles=[i*math.pi/4 for i in range(8)]
            geo.polygon([(a[0]+.86*math.cos(t),a[1]+.86*math.sin(t)) for t in angles],.026,"aead91")
    for row in additions["surfaces"]:
        geo.polygon(row["polygon"],.034,{"stone":"b2afa0","work":"ae997c","drain":"788e83"}[row["kind"]])


def perimeter(geo, layout):
    cuts=[]
    for row in layout["cuts"]:
        pts=row["polygon"]
        cuts.append(pts)
        if row.get("surface")=="base-land":
            continue
        x,z=(sum(p[i] for p in pts)/len(pts) for i in (0,1))
        # The cut footprint is visible as a low layered slope, with a flat toe.
        for t, y0, y1, color in [(0,.006,.74,"798356"),(.22,.74,1.7,"697951"),(.53,1.7,3.28,"677855")]:
            k={0:.22,.22:.53,.53:.78}[t]
            def ring(u,y):
                return [[(1-u)*a+u*x,y,(1-u)*b+u*z] for a,b in pts]
            lo,hi=ring(t,y0),ring(k,y1)
            for i in range(len(pts)):
                j=(i+1)%len(pts)
                geo.face((lo[i],hi[i],hi[j],lo[j]),color)
        geo.polygon([[(1-.78)*a+.78*x,(1-.78)*b+.78*z] for a,b in pts],3.28,"677855")
    return cuts


def parts(kind,w,h,d):
    if kind=="roof":
        return [(f"柱 {i+1}",x,h*.425,z,.115,h*.85,.115) for i,(x,z) in enumerate(
            [(sx*(w*.5-.11),sz*(d*.5-.09)) for sx in (-1,1) for sz in (-1,1)])] + [
            ("檐板",0,h*.855,0,w,h*.11,d),("上层",0,h*.94,0,w*.90,h*.12,d*.75)]
    if kind=="fence":
        return [(f"篱柱 {i+1}",x,h*.5,0,.09,h,d) for i,x in enumerate((-w*.45,0,w*.45))]+[
            ("上横杆",0,h*.73,0,w,.075,d*.48),("下横杆",0,h*.36,0,w,.075,d*.48)]
    return [("左脚",-w*.40,h*.45,0,.10,h*.90,d*.72),("右脚",w*.40,h*.45,0,.10,h*.90,d*.72),
            ("面板",0,h*.94,0,w,h*.12,d),("横档",0,h*.44,0,w*.82,.072,d*.42)]


def bbmodel(path, name, boxes):
    elements=[]
    for label,x,y,z,w,h,d in boxes:
        lo=[(a-b/2)*16 for a,b in zip((x,y,z),(w,h,d))]
        hi=[(a+b/2)*16 for a,b in zip((x,y,z),(w,h,d))]
        elements.append({"name":label,"type":"cube","uuid":str(uuid.uuid5(uuid.NAMESPACE_URL,name+label)),
                         "from":lo,"to":hi,"origin":[0,0,0],"box_uv":False,
                         "faces":{side:{"uv":[0,0,16,16],"texture":None}
                                  for side in ("north","east","south","west","up","down")}})
    model={"meta":{"format_version":"4.10","model_format":"free","box_uv":False},"name":name,
           "resolution":{"width":16,"height":16},"elements":elements,
           "outliner":[e["uuid"] for e in elements],"textures":[]}
    path.write_text(json.dumps(model,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")


def placements(group, additions):
    rows=[]
    reused={"07":"net-rack","08":"basket","40":"water-jar","41":"sack",
            "96":"bamboo-clump","97":"shrub","98":"reed"}
    for p in additions["placements"]:
        pid=p["id"]
        x,z=p["center"]
        spec={"id":pid,"pos":[x,p.get("base_y", 0),z],"yaw":-p["yaw"],"zone":"village","scale":1}
        if p["mode"]=="现成件占位":
            spec.update(path=p["source"],fit=p["size"],reuse=reused[p["source"].split("/")[-1][:2]])
        else:
            boxes=parts(p["kind"],*p["size"])
            geo=Geometry()
            for i,(_, *box) in enumerate(boxes):
                geo.box(*box,"827468" if i%2 else "988673")
            path=f"scene_new/layout_r02/{pid}.glb"
            geo.export(ASSETS/(pid+".glb"))
            bbmodel(AUTHORING/(pid+".bbmodel"),p["name"],boxes)
            group.append(geo,spec["pos"],spec["yaw"])
            spec.update(path=path,boxes=p.get("collision",[values[1:] for values in boxes]))
        rows.append(spec)
    return rows


def main():
    layout,additions=[read(name) for name in ("layout-r01.json","layout-r02-additions.json")]
    batch=Geometry()
    ground(batch,layout,additions)
    data={"cuts":perimeter(batch,layout),"extras":placements(batch,additions),
          "newPaths":layout["new_paths"]}
    batch.export(ASSETS/"map-batch.glb")
    (RUNTIME/"LayoutR02Data.lua").write_text("return "+lua(data)+"\n",encoding="utf-8")


if __name__=="__main__":
    main()
