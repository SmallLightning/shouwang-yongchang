"""Repair the two construction-stage curtain meshes on their surveyed wall runs."""
import argparse
import json
import re
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw

from build_curtain_masonry import (
    DECK, WALL, append_image, keep_primitive, mortar_and_stone, new_primitive, projected_uv,
)
from build_props import Asset, surface, write_bbmodel
from install_farm_terraces import compact

GAME = Path(__file__).resolve().parents[2]
PHASES = ("works", "raised")
BASE = .24
TOL = .0034


def survey():
    source = (GAME/"WallCells.lua").read_text(encoding="utf-8")
    records = np.array([list(map(float, row.split(",")))
                        for row in re.findall(r"\{([-.,0-9]+)\}", source)])
    angle = np.radians(records[:, 2])
    return np.column_stack((records[:, :2], np.cos(angle), np.sin(angle), records[:, 3:]))


def height(phase, run):
    if phase == "works":
        return None if run % 3 == 1 else (.65 if run % 2 == 0 else .32)
    return 1.55 if run % 3 == 0 else .90


def spans(cells, phase):
    groups = []
    for i, cell in enumerate(cells):
        run, station = cell[-2:]
        if height(phase, run) is None:
            continue
        if not groups or tuple(cells[groups[-1][-1], -2:]) != (run, station-1):
            groups.append([])
        groups[-1].append(i)
    return groups


def profile(h):
    # Source envelope: 2.94 wide, a 2.70-wide walking surface and 0.20 lip.
    # Each wall section has a solid plinth, a small batter and a continuous deck.
    outward = [(1.47, -.013), (1.47, .22), (1.463, BASE),
               (1.447, min(.261, h-.038)), (1.435, h-.038),
               (1.468, h-.019), (1.47, h), (1.47, h+.182),
               (1.453, h+.2), (1.368, h+.2), (1.35, h+.184), (1.35, h)]
    return outward + [(-x, y) for x, y in reversed(outward)]


def section(name, h, length):
    p = profile(h)
    n = len(p)
    vertices = [(x, y, z) for z in (0, length) for x, y in p]
    faces = [tuple(reversed(range(n))), tuple(range(n, 2*n))]
    faces += [(i, (i+1)%n, (i+1)%n+n, i+n) for i in range(n)]
    return dict(name=name, vertices=vertices, faces=faces, material="stone")


def stages_geometry(work):
    cells = survey()
    stages = {}
    for phase in PHASES:
        parts = []
        for group in spans(cells, phase):
            x, z, cs, sn, l, run, station = cells[group[0]]
            last = cells[group[-1]]
            low = -l/2-.016
            high = (last[0]-x)*sn+(last[1]-z)*cs+last[4]/2+.016
            name = f"{phase} · run {int(run)} cells {int(station)}–{int(last[-1])}"
            h = height(phase, run)
            item = section(name, h, high-low)
            item["deck"] = h
            item["line"] = [x,z,cs,sn,low,high]
            item["vertices"] = [(x+u*cs+(low+v)*sn, y, z-u*sn+(low+v)*cs)
                                for u, y, v in item["vertices"]]
            parts.append(item)
        stages[phase] = parts
    (work/"surveyed-sections.json").write_text(json.dumps(stages, indent=2), encoding="utf-8")
    # Four representative cross-sections keep the original wall and deck elevations editable.
    asset = Asset("construction-curtain-sections", (13.0,1.75,3.3))
    for index, h in enumerate((.32,.65,.90,1.55)):
        p = section(f"Curtain section · deck {h:.2f} H", h, 3.3)
        nodes = [(x+(index-1.5)*3.40,y,z-1.65) for x,y,z in p["vertices"]]
        asset.add(p["name"],nodes,p["faces"],"stone")
    write_bbmodel(asset, work/"curtain-module-white.bbmodel")
    (work/"curtain-module-white.json").write_text(json.dumps(
        {"id":asset.name,"parts":asset.parts,"size":asset.size},indent=2),encoding="utf-8")


def material_maps(work):
    layouts = (
        (WALL,(0,.215,.348,.511,.657,.846,1.050,1.295,1.548,1.766,2.02,2.25,2.53,2.82),52),
        (DECK,(0,.56,1.19,1.82,2.64),71),
    )
    for spec, levels, seed in layouts:
        name, span, lift, _, _ = spec
        rgb, orm, relief, rows = mortar_and_stone(spec, levels, seed)
        tint=np.array((4,2,-2) if name=="wall" else (0,-1,-4))
        color=Image.fromarray(np.clip(rgb.astype("int16")+tint,0,255).astype("uint8"))
        color.save(work/f"{name}-basecolor.png")
        Image.fromarray(orm).save(work/f"{name}-orm.png")
        np.save(work/f"{name}-relief.npy",relief)
        (work/f"{name}-layout.json").write_text(json.dumps(rows,indent=2),encoding="utf-8")
        diagram=color.copy()
        ink=ImageDraw.Draw(diagram)
        for row in rows:
            y0=diagram.height*(1-row["top"]/lift)
            y1=diagram.height*(1-row["bottom"]/lift)
            ink.line((0,y0,diagram.width,y0),fill=(231,218,185))
            for p in row["stone_ends"][:-1]:
                x=(p-row["phase"])%span/span*diagram.width
                ink.line((x,y0,x,y1),fill=(231,218,185))
        diagram.save(work/f"{name}-layout.png")


def stock_shell(positions, texcoords, phase, cells):
    """Match the original surveyed box surfaces, rejecting partial or ambiguous sets."""
    centers = positions.mean(1)
    remove = np.zeros(len(positions),dtype=bool)
    counts = []
    rail_faces = np.zeros(len(positions),dtype=bool)
    for x,z,cs,sn,length,run,station in cells:
        h = height(phase,run)
        if h is None:
            continue
        nearby = np.flatnonzero((abs(centers[:,0]-x)<2)&(abs(centers[:,2]-z)<2))
        local_faces = positions[nearby]
        across = (local_faces[:,:,0]-x)*cs-(local_faces[:,:,2]-z)*sn
        along = (local_faces[:,:,0]-x)*sn+(local_faces[:,:,2]-z)*cs
        y = local_faces[:,:,1]
        coords = texcoords[nearby]
        swatch = np.rint(coords[:,:,0].mean(1)*13-.5).astype(int)
        constant = (np.ptp(coords[:,:,0],axis=1)<.00005)&(np.max(abs(coords[:,:,1]-.5),1)<.00005)
        boxes = [(0,BASE,1.47,.018,(0,)),(h-.11,h,1.47,.020,(4,))]
        lift = (h-BASE)/3
        for i in range(3):
            boxes.append((BASE+i*lift+.006,BASE+(i+1)*lift-.006,1.465-i*.015,-.007,(1,2,3,6)))
        matched = []
        for y0,y1,width,extra,palette in boxes:
            d = length/2+extra
            envelope = ((abs(across).max(1)<=width+TOL)&(abs(along).max(1)<=d+TOL)
                        &(y.min(1)>=y0-TOL)&(y.max(1)<=y1+TOL))
            planar = np.column_stack([
                np.max(abs(axis-n),1)<TOL
                for axis,limits in ((y,(y0,y1)),(across,(-width,width)),(along,(-d,d)))
                for n in limits
            ]).any(1)
            box_faces = nearby[envelope&planar&constant&np.isin(swatch,palette)]
            assert len(box_faces)==36,(phase,run,station,palette,len(box_faces))
            matched.extend(box_faces)
        # Match the pair of original 0.12 x 0.20 parapet strips and their inset end faces.
        rail = (abs(across).min(1)>1.35-TOL)&(abs(across).max(1)<1.47+TOL)
        rail &= (abs(along).max(1)<length/2+.015+TOL)&(y.min(1)>h-TOL)&(y.max(1)<h+.2+TOL)
        rails = nearby[rail&constant&(swatch==5)]
        assert 56<=len(rails)<=72,(phase,run,station,len(rails))
        rail_faces[rails] = True
        assert len(set(matched))==180 and not remove[matched].any(),(phase,run,station)
        remove[matched] = True
        counts.append((int(run),int(station)))
    # Adjacent curb ends can share the same swept volume. Count the unique
    # original faces across the entire stage before replacing the whole profile.
    assert rail_faces.sum()==56*len(counts),(phase,rail_faces.sum(),len(counts))
    assert not (remove&rail_faces).any(),phase
    return remove|rail_faces, counts


def owners_for(points, cells, groups):
    centers = points.mean(1)
    scores = []
    for group in groups:
        x,z,c,s,l,*_ = cells[group[0]]
        end = cells[group[-1]]
        across = abs((centers[:,0]-x)*c-(centers[:,2]-z)*s)
        along = (centers[:,0]-x)*s+(centers[:,2]-z)*c
        stop = (end[0]-x)*s+(end[1]-z)*c+end[4]/2
        overflow = np.maximum(0,np.maximum(-l/2-along,along-stop))
        scores.append(np.hypot(across,overflow))
    closest = np.argmin(scores,axis=0)
    return np.array([groups[i][0] for i in closest])


def rebuild(before, work, stage, cells, preview):
    mesh = surface.GLB(before)
    geometry = mesh.d["meshes"][0]
    stock, trim = geometry["primitives"]
    attrs = {name:mesh.read(i) for name,i in stock["attributes"].items()}
    source_trim = {name:mesh.read(i) for name,i in trim["attributes"].items()}
    indices = mesh.read(stock["indices"]).reshape(-1,3)
    replace, matched = stock_shell(attrs["POSITION"][indices],attrs["TEXCOORD_0"][indices],stage,cells)
    geometry["primitives"] = [keep_primitive(mesh,stock,indices[~replace]),trim]

    points = np.load(work/f"{stage}-union.npy")
    normal = np.cross(points[:,1]-points[:,0],points[:,2]-points[:,0])
    norm = np.linalg.norm(normal,axis=1)
    assert norm.min()>1e-8,(stage,norm.min())
    normal /= norm[:,None]
    normals = np.repeat(normal[:,None,:],3,axis=1)
    owners = owners_for(points,cells,spans(cells,stage))
    colors = np.ones_like(points)*.96
    top = normal[:,1]>.63
    for name,mask in (("wall",~top),("deck",top)):
        uv = projected_uv(points[mask],normals[mask],owners[mask],cells,paving=name=="deck")
        target = new_primitive(mesh,work,name,[(points[mask],normals[mask],colors[mask],uv)],near=True)
        if preview:
            material = mesh.d["materials"][target["material"]]
            material.pop("normalTexture",None)
            pbr = material["pbrMetallicRoughness"]
            if preview=="white":
                pbr.pop("baseColorTexture")
                pbr["baseColorFactor"]=[.72,.72,.69,1]
            elif preview=="baked":
                base=np.asarray(Image.open(work/f"{name}-basecolor.png").convert("RGB"),dtype=np.float32)
                occ=np.asarray(Image.open(work/f"{name}-orm.png"),dtype=np.float32)[:,:,0]/255
                normal_map=np.asarray(Image.open(work/f"{name}-normal.png").convert("RGB"),dtype=np.float32)
                tilt=(normal_map[:,:,:2]-127.5)/127.5
                # Subtle local relief around the mortar. Wall lighting remains dynamic.
                light=np.clip(.54+.46*occ + .052*tilt[:,:,0] - .076*tilt[:,:,1],.63,1.10)
                pixels=np.rint(np.clip(base*light[:,:,None]**(1/2.2),0,255)).astype("uint8")
                color=mesh.d["textures"][pbr["baseColorTexture"]["index"]]
                color["source"]=append_image(mesh,Image.fromarray(pixels))
            else:
                px=np.indices((256,256))
                square=((px[0]//24+px[1]//24)%2).astype(bool)
                grid=np.where(square[:,:,None],(211,206,183),(70,101,120)).astype("uint8")
                color=mesh.d["textures"][pbr["baseColorTexture"]["index"]]
                color["source"]=append_image(mesh,Image.fromarray(grid))
        geometry["primitives"].append(target)
    mesh.d["asset"]["generator"] = "Yongchang surveyed construction masonry"
    compact(mesh)
    directory = f"{preview}-assets" if preview else "candidate-assets"
    target = work.parent/directory/"stages"/before.name
    target.parent.mkdir(parents=True,exist_ok=True)
    mesh.save(target)
    result = surface.GLB(target)
    new_stock = result.d["meshes"][0]["primitives"][0]
    new_indices = result.read(new_stock["indices"]).reshape(-1,3)
    for name,values in attrs.items():
        actual = result.read(new_stock["attributes"][name])[new_indices]
        assert np.array_equal(actual,values[indices[~replace]]),(stage,name)
    new_trim = result.d["meshes"][0]["primitives"][1]
    for name in source_trim:
        assert np.array_equal(result.read(new_trim["attributes"][name]), source_trim[name]),(stage,name)
    ntrim = len(result.read(new_trim["attributes"]["POSITION"]))//3
    return dict(cells=len(matched), runs=len(spans(cells,stage)), removed=int(replace.sum()),
                added=len(points), triangles_before=len(indices)+ntrim,
                triangles_after=len(indices)-int(replace.sum())+len(points)+ntrim,
                primitives_before=2,primitives_after=4,bytes_before=before.stat().st_size,
                bytes_after=target.stat().st_size,retained_attributes_equal=True)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("step",choices=("prepare","finish"))
    parser.add_argument("--work",type=Path,required=True)
    parser.add_argument("--preview",choices=("white","checker","baked"))
    args = parser.parse_args()
    work = args.work.resolve()
    work.mkdir(parents=True,exist_ok=True)
    if args.step=="prepare":
        stages_geometry(work)
        material_maps(work)
        return
    cells = survey()
    result = {stage:rebuild(work.parent/"before-assets"/"stages"/f"{stage}.glb",work,stage,cells,args.preview)
              for stage in PHASES}
    if args.preview is None:
        (work.parent/"mesh-audit.json").write_text(json.dumps(result,indent=2),encoding="utf-8")
    print(json.dumps(result,indent=2))


if __name__=="__main__":
    main()
