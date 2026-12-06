"""Rebuild the four wall returns and imposts at the surveyed V6 water gates."""

import argparse
from collections import Counter
import json
import math
from pathlib import Path
import re

import numpy as np
from PIL import Image

from build_land_gate_frames import connected_in_window, to_local
from build_props import Asset, finish, maps, surface, write_bbmodel
from detach_coping import GATES


GAME = Path(__file__).resolve().parents[2]
KEYS = ("west-water-gate-junction", "east-water-gate-junction")
PATHS = {key: f"scene_new/props_r04/{key}.glb" for key in KEYS}
BRANCHES = ((((13, 13), (13, 12)), ((14, 13), (15, 0))),
            (((5, 15), (5, 14)), ((6, 13), (6, 14))))
WALLS = {(int(v[4]), int(v[5])): tuple(v[:4]) for v in (
    [float(s) for s in row.split(",")] for row in re.findall(
        r"\{([\d.,-]+)\}", (GAME / "WallCells.lua").read_text(encoding="utf-8")))}
STONE = ("joint-stone", "joint-warm", "joint-cool", "joint-stone", "joint-pale")
surface.MATERIALS.update({
    "joint-stone": ((139, 135, 119), .94, "stone"),
    "joint-warm": ((146, 139, 120), .94, "stone"),
    "joint-cool": ((129, 130, 118), .96, "stone"),
    "joint-pale": ((148, 145, 131), .93, "stone"),
    "joint-mortar": ((103, 102, 91), .99, "stone"),
    "joint-waterline": ((102, 105, 89), .97, "stone"),
})
stock = surface.paint


def stonework(role, w, h, density, seed):
    rgb, orm, relief = stock(role, w, h, density, seed)
    y, x = np.indices((h, w), dtype=np.float32) / density
    rake = np.sin(x * 31 + np.sin(y * 29 + seed)) * np.cos(y * 27 - np.sin(x * 12))
    aggregate = np.sin(x * 11 - y * 14) * np.cos(x * 15 + y * 17 + seed)
    tone = 3.4 * rake + 3.9 * aggregate
    if role == "joint-waterline":
        tone += 5 * np.sin(x * 8 + np.sin(y * 12))
    return np.clip(rgb.astype(np.float32) + tone[..., None], 0, 255).astype(np.uint8), orm, relief + rake * .22


surface.paint = stonework


def pack_charts(charts, atlas):
    """Pack the many thin stone faces against a height skyline."""
    roof=np.zeros(atlas,dtype=np.uint16)
    placed={}
    for i in sorted(charts,key=lambda j: (charts[j][1],charts[j][0]),reverse=True):
        w,h=map(int,charts[i])
        if w>atlas or h>atlas:
            return {}
        heights=np.lib.stride_tricks.sliding_window_view(roof,w).max(axis=1)
        x=int(heights.argmin())
        y=int(heights[x])
        if y+h>atlas:
            return {}
        placed[i]=x,y,w,h
        roof[x:x+w]=y+h
    return placed


def turn(yaw):
    c, s = math.cos(math.radians(yaw)), math.sin(math.radians(yaw))
    return np.array(((c, -s), (s, c)))


def cross(a, b):
    return a[0] * b[1] - a[1] * b[0]


def hull(points):
    ordered = sorted(set(tuple(np.round(p, 6)) for p in points))
    chains = []
    for vertices in (ordered, reversed(ordered)):
        side = []
        for p in vertices:
            p = np.array(p)
            while len(side) >= 2 and cross(side[-1] - side[-2], p - side[-1]) < 1e-6:
                side.pop()
            side.append(p)
        chains.extend(side[:-1])
    return np.array(chains)


def clip(poly, normal, level):
    result = []
    a = poly[-1]
    da = a @ normal - level
    for b in poly:
        db = b @ normal - level
        if (da >= 0) != (db >= 0):
            result.append(a + (b - a) * da / (da - db))
        if db >= 0:
            result.append(b)
        a, da = b, db
    return np.array(result)


def rectangle(x, z, hx, hz):
    return np.array(((x - hx, z - hz), (x + hx, z - hz), (x + hx, z + hz), (x - hx, z + hz)))


def plan(gate, sign, wall, neighbour):
    x, z, yaw, opening = gate
    origin = np.array((x, z))
    R = turn(yaw)
    tx, tz, a, length = wall
    terminal = (rectangle(0, 0, 1.466, length / 2 + .020) @ turn(a) +
                (tx, tz) - origin) @ R.T
    nx, nz, na, nspan = neighbour
    seam = (np.array((nx, nz)) - origin) @ R.T
    along = turn(na)[1] @ R.T
    across = turn(na)[0] @ R.T
    inward = along * (1 if (terminal.mean(0) - seam) @ along > 0 else -1)
    # A few millimetres of bedding key into the retained course.
    face = seam + inward * (nspan / 2 - .027)
    seam_ends = np.array((face - 1.465 * across, face + 1.465 * across))
    sill = opening / 2
    toe = rectangle(0, sign * (sill + .94), 1.38, 1.071)
    polygon = hull(np.concatenate((terminal, seam_ends, toe)))
    polygon = clip(polygon, inward, face @ inward - .020)
    cap = rectangle(0, sign * (sill + .475), 1.040, .625)
    return polygon, cap, face, inward, sill, terminal


def prism(asset, name, ring, bottom, top, role):
    if len(ring) < 3:
        return
    n = len(ring)
    vertices = [(float(x), y, float(z)) for y in (bottom, top) for x, z in ring]
    faces = [tuple(range(n)), tuple(reversed(range(n, 2 * n)))]
    faces.extend((i, i+n, (i+1)%n+n, (i+1)%n) for i in range(n))
    asset.add(name, vertices, faces, role)


def inset(poly, amount):
    # Align parallel keying faces while protecting shallow mitered corners.
    centre = poly.mean(0)
    return np.array([p + (centre - p) * min(.3, amount / np.linalg.norm(p - centre)) for p in poly])


def facing(asset, outline, label, y0, y1, row):
    inside = inset(outline, .19)
    for edge, (a, b) in enumerate(zip(outline, np.roll(outline, -1, axis=0))):
        span = float(np.linalg.norm(b - a))
        if span < .06:
            continue
        count = max(1, round(span / (.63 if row % 2 else .76)))
        cuts = np.linspace(0, 1, count + 1)
        if row % 2 and count > 1:
            cuts[1:-1] -= .18 / count
        i, j = inside[edge], inside[(edge + 1) % len(outline)]
        for part, (s, t) in enumerate(zip(cuts, cuts[1:])):
            gap = min(.16 * (t - s), .006 / span)
            s, t = s + gap, t - gap
            ring = (a+(b-a)*s, a+(b-a)*t, i+(j-i)*t, i+(j-i)*s)
            role = "joint-waterline" if row == 0 else STONE[(part + row * 2 + edge) % len(STONE)]
            prism(asset, f"{label} course {row}/{edge}/{part}", ring, y0+.004, y1-.004, role)


def wing(asset, label, polygon, face, inward):
    prism(asset, label+" bonded footing", inset(polygon,.068), -.034, 2.238, "joint-mortar")
    levels = (0,.207,.496,.803,1.087,1.391,1.698,1.992,2.146,2.25)
    for row, (lo,hi) in enumerate(zip(levels, levels[1:])):
        outside = inset(polygon, .01 if row in (0,8) else .032)
        facing(asset, outside, label, lo, hi, row)
    outline = inset(polygon, .014)
    levels = np.linspace(outline[:, 1].min(), outline[:, 1].max(), 7)
    for k, (a,b) in enumerate(zip(levels, levels[1:])):
        tile = clip(clip(outline, np.array((0,1)), a+.004), np.array((0,-1)), -b+.004)
        prism(asset, f"{label} wall-walk slab {k}",tile,2.188,2.25,STONE[k%len(STONE)])
    centre = outline.mean(0)
    for i, (a, b) in enumerate(zip(outline,np.roll(outline,-1,axis=0))):
        if min((a-face) @ inward,(b-face) @ inward) < .070 and +                max((a-face) @ inward,(b-face) @ inward) < .14:
            continue
        if np.linalg.norm(a-b) < .34:
            continue
        edge = np.array((a,b,b+(centre-b)*.082,a+(centre-a)*.082))
        prism(asset, f"{label} turned parapet seat {i}", edge,2.242,2.444,"joint-cool")


def make_gate(key, pose, branches):
    asset = Asset(key, (14,3.11,25))
    distant = Asset(key, asset.size)
    shapes = []
    for sign, (terminal, neighbour) in zip((-1,1), branches):
        polygon, cap, face, inward, sill, original = plan(pose, sign, WALLS[terminal], WALLS[neighbour])
        label = "North return" if sign > 0 else "South return"
        wing(asset, label, polygon, face, inward)
        prism(distant, label+" continuous stonework", polygon, -.026,2.25,"joint-stone")
        prism(asset, label+" keyed impost bed", cap,2.218,2.485,"joint-cool")
        prism(asset, label+" impost core", inset(cap,.105),2.42,3.086,"joint-mortar")
        for i,(lo, hi) in enumerate(((2.440,2.661),(2.661,2.865),(2.865,3.075))):
            facing(asset, inset(cap,.026+i*.012),label+" impost",lo,hi,i+1)
        prism(distant,label+" impost",cap,2.21,3.085,"joint-pale")
        shapes.append({"wing": polygon.tolist(), "impost": cap.tolist(), "terminal": list(terminal),
                       "wall_face":face.tolist(), "surveyed_wall":original.tolist()})
        existing_limit = min((original[:, 1] * sign).min(), sill - .131)
        assert (polygon[:, 1] * sign).min() >= existing_limit - .0001
    return asset, distant, shapes


def remove_old(file, target, low=False, simplified=()):
    mesh = surface.GLB(file)
    port_counts = [0] * 4
    wall_counts = [0] * 4
    terminals = [branch[0] for gate in BRANCHES for branch in gate]
    remaining = []
    for primitive in mesh.d["meshes"][0]["primitives"]:
        indices = mesh.read(primitive["indices"]).reshape(-1,3)
        position = mesh.read(primitive["attributes"]["POSITION"])
        corners = position[indices]
        remove = np.zeros(len(indices), bool)
        for gi, gate in enumerate(GATES):
            local = to_local(corners, (*gate,0))
            for side, sign in enumerate((-1,1)):
                t = local - (0,0,sign*(gate[3]/2+.50))
                within = ((abs(t[:,:,0]).max(1)<.852) & (abs(t[:,:,2]).max(1)<.452)
                          & (t[:,:,1].min(1)>-.004) & (t[:,:,1].max(1)<2.706))
                # Do not retire neighboring curtain masonry selected by proximity.
                rows = np.flatnonzero(within)
                for group in connected_in_window(t[within],1.0):
                    part = rows[group]
                    v = t[part].reshape(-1,3)
                    if len(part) in (12,36) and v[:,1].min()<.005 and v[:,1].max()>2.69:
                        remove[part] = True
                        port_counts[2*gi+side] += len(part)
        for i, key in enumerate(terminals):
            x,z,yaw,span = WALLS[key]
            local = to_local(corners,(x,z,yaw,span,0))
            chosen = ((abs(local[:,:,0]).max(1)<1.474)&(abs(local[:,:,2]).max(1)<span/2+.026)
                      &(local[:,:,1].min(1)>-.005)&(local[:,:,1].max(1)<2.765))
            wall_counts[i] += int(np.count_nonzero(chosen & ~remove))
            remove |= chosen
        if remove.any() or low and primitive["material"]==1:
            kept=indices[~remove].ravel()
            if low and primitive["material"]==1:
                kept = append_overview(mesh,primitive,kept,simplified)
            if not len(kept):
                continue
            new=mesh.acc(kept,"SCALAR",5125 if kept.max()>65535 else 5123)
            mesh.d["bufferViews"][mesh.d["accessors"][new]["bufferView"]]["target"]=34963
            primitive["indices"]=new
        remaining.append(primitive)
    assert port_counts == ([12]*4 if low else [36]*4), (file,port_counts)
    assert min(wall_counts)>50, (file,wall_counts)
    mesh.d["meshes"][0]["primitives"]=remaining
    compact_static_mesh(mesh)
    target.parent.mkdir(parents=True,exist_ok=True)
    mesh.save(target)
    return dict(legacy_pier_triangles=port_counts, terminal_course_triangles=wall_counts)


def append_overview(mesh, primitive, kept, simplified):
    positions, normals, colors, uv = [], [], [], []
    keys = ("POSITION", "NORMAL", "COLOR_0", "TEXCOORD_0")
    originals = {k: mesh.read(primitive["attributes"][k]) for k in keys}
    # Use the neighbouring wall palette swatch and retain its single draw.
    pal = originals["TEXCOORD_0"]
    stone = pal[np.argmin(abs(pal[:,0]-.5588))]
    for pose, asset in simplified:
        R=turn(pose[2])
        for part in asset.parts:
            points=np.array(part["vertices"])
            points[:,[0,2]]=points[:,[0,2]]@R+(pose[0],pose[1])
            for face in part["faces"]:
                for i in range(1,len(face)-1):
                    tri=points[[face[0],face[i],face[i+1]]]
                    normal=np.cross(tri[1]-tri[0],tri[2]-tri[0])
                    normal/=np.linalg.norm(normal)
                    positions.extend(tri)
                    normals.extend([normal]*3)
                    colors.extend(((.84,.82,.79) if normal[1]<.5 else (.95,.93,.89),)*3)
                    uv.extend([stone]*3)
    indices=np.arange(len(positions),dtype=np.uint32)+len(originals["POSITION"])
    for attr, appended in zip(keys,(positions,normals,colors,uv)):
        accessor=mesh.acc(np.vstack((originals[attr],appended)), "VEC2" if attr=="TEXCOORD_0" else "VEC3")
        mesh.d["bufferViews"][mesh.d["accessors"][accessor]["bufferView"]]["target"]=34962
        primitive["attributes"][attr]=accessor
    return np.concatenate((kept,indices))


def compact_static_mesh(mesh):
    doc=mesh.d
    assert len(doc["meshes"])==1 and not doc.get("animations") and not doc.get("skins")
    primitives=doc["meshes"][0]["primitives"]
    used=sorted({i for p in primitives for i in (p["indices"],*p["attributes"].values())})
    new_ids={old:new for new,old in enumerate(used)}
    doc["accessors"]=[doc["accessors"][i] for i in used]
    for p in primitives:
        p["indices"]=new_ids[p["indices"]]
        p["attributes"]={k:new_ids[i] for k,i in p["attributes"].items()}
    referents=[*doc["accessors"],*doc["images"]]
    views=doc["bufferViews"]
    old=mesh.buf
    doc["bufferViews"]=[]
    mesh.buf=bytearray()
    changed={}
    for ref in referents:
        i=ref["bufferView"]
        if i not in changed:
            source=views[i]
            start=source.get("byteOffset",0)
            index=mesh.view(old[start:start+source["byteLength"]])
            for key in ("target","byteStride"):
                if key in source:
                    doc["bufferViews"][index][key]=source[key]
            changed[i]=index
        ref["bufferView"]=changed[i]


def lua_layout(rows):
    def seq(items):
        if isinstance(items,list):
            return "{"+",".join(seq(v) for v in items)+"}"
        return f"{items:.7f}"
    lines = ["-- Surveyed footprints exported by build_water_gate_junctions.py.", "return {"]
    for (x,z,yaw,opening), item in zip(GATES,rows):
        key=item["id"]
        lines.append(f' {{id="{key}",x={x},z={z},yaw={yaw},opening={opening},')
        lines.append("  wings={"+",".join(seq(s["wing"]) for s in item["sides"])+"},")
        lines.append("  imposts={"+",".join(seq(s["impost"]) for s in item["sides"])+"},")
        boxes = [box for s in item["sides"] for box in camera_boxes(s)]
        lines.append("  cameraBoxes="+seq(boxes)+"},")
    return "\n".join(lines+["}",""])


def camera_boxes(side):
    polygon = np.array(side["wing"])
    mark = np.linspace(polygon[:,1].min()+.015,polygon[:,1].max()-.015,10)
    for a,b in zip(mark,mark[1:]):
        span = []
        for z in (a,b):
            values = [p[0]+(q[0]-p[0])*(z-p[1])/(q[1]-p[1])
                      for p,q in zip(polygon,np.roll(polygon,-1,axis=0))
                      if min(p[1],q[1])<z<max(p[1],q[1])]
            if len(values)!=2:
                break
            span.append((min(values),max(values)))
        if len(span)==2:
            lo=max(s[0] for s in span)+.028
            hi=min(s[1] for s in span)-.028
            if hi-lo>.10:
                yield [(lo+hi)*.5,1.124,(a+b)*.5,hi-lo,2.25,b-a]
    lo, hi = np.array(side["impost"]).min(0),np.array(side["impost"]).max(0)
    yield [(lo[0]+hi[0])*.5,2.648,(lo[1]+hi[1])*.5,hi[0]-lo[0]-.08,.85,hi[1]-lo[1]-.08]


def white(work, baseline):
    candidate=work.parent/"candidate-assets"
    rows, simplified = [], []
    for key,gate,branches in zip(KEYS,GATES,BRANCHES):
        asset,lod,shapes=make_gate(key,gate,branches)
        f=work/key
        f.mkdir(parents=True,exist_ok=True)
        for part in asset.parts:
            edges=Counter(tuple(sorted((face[i-1],v))) for face in part["faces"] for i,v in enumerate(face))
            assert all(n==2 for n in edges.values()),part["name"]
        write_bbmodel(asset,f/"white.bbmodel")
        (f/"white-mesh.json").write_text(json.dumps({"id":key,"size":asset.size,"parts":asset.parts,
                 "bakeProfile":(.014,.004,.14,.034,.070)}),encoding="utf-8")
        rows.append({"id":key,"sides":shapes})
        simplified.append((gate,lod))
    detached=remove_old(baseline/"stages/fort.glb",candidate/"stages/fort.glb")
    distant=remove_old(baseline/"scene_new/fort-overview.glb",candidate/"scene_new/fort-overview.glb",
                       True,simplified)
    (candidate/"WaterGateJunctions.lua").write_text(lua_layout(rows),encoding="utf-8")
    (work.parent/"junction-fit.json").write_text(json.dumps({"gates":rows,"detail":detached,"overview":distant},
                                                             indent=2),encoding="utf-8")


if __name__ == "__main__":
    cli=argparse.ArgumentParser(description=__doc__)
    cli.add_argument("stage",choices=("white","maps","finish"))
    cli.add_argument("--work",type=Path,required=True)
    cli.add_argument("--baseline",type=Path)
    a=cli.parse_args()
    if a.stage=="white":
        white(a.work,a.baseline)
    elif a.stage=="maps":
        (a.work.parent/"white-assets/scene_new/props_r04").mkdir(parents=True,exist_ok=True)
        settings={KEYS[0]:(1536,(54,52,48,44)),
                  KEYS[1]:(2048,(62,61,59,57,54,48,44))}
        maps(a.work,KEYS,PATHS,settings,lambda source,pixels:None,pack_charts)
    else:
        (a.work.parent/"candidate-assets/scene_new/props_r04").mkdir(parents=True,exist_ok=True)
        finish(a.work,KEYS,PATHS)
        for key in KEYS:
            folder=a.work/key
            source=json.loads((folder/"mesh.json").read_text(encoding="utf-8"))
            def read(name):
                return Image.open(folder/f"{name}.png").convert("RGB")
            normal=np.asarray(read("normal").resize((1024,1024),Image.Resampling.LANCZOS),
                              dtype=np.float32)*(2/255)-1
            normal/=np.maximum(np.linalg.norm(normal,axis=2,keepdims=True),1e-6)
            normal=np.rint(np.clip(normal*.5+.5,0,1)*255).astype(np.uint8)
            orm=np.asarray(read("orm").resize((1024,1024),Image.Resampling.BOX))
            surface.export(a.work.parent/"candidate-assets"/PATHS[key],
                           [(surface.attributes(surface.prop_faces(source)),
                             (np.asarray(read("basecolor")),orm,normal))])
