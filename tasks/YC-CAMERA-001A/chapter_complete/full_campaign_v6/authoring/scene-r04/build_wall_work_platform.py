"""Build the textured ground-supported platforms replacing the clipped wall frames."""
import argparse
import base64
from collections import Counter
import csv
from copy import deepcopy
import io
import json
import shutil
from pathlib import Path

from PIL import Image

from build_props import Asset, beam_between, finish, maps, np, surface, write_bbmodel
from build_road_props import pack_charts
from build_roof_flues import export_white
from build_worksite_scaffold import footing, lash
from install_farm_terraces import compact

KEY = "wall-work-platform"
MODEL = Path("scene_new/props_r04") / f"{KEY}.glb"
GAME = Path(__file__).resolve().parents[2]
SITES = {(0, 7), (2, 7), (2, 20), (3, 14), (3, 27), (5, 5), (9, 16), (11, 9), (12, 10)}
RAISED_SITES = SITES | {(4, 8), (7, 7), (10, 12)}
WOOD = ((112, 80, 54), (144, 110, 74)), ((118, 85, 57), (150, 115, 77))
surface.MATERIALS.update({
    "platform-board": ((147, 109, 71), .89, "wood"),
    "platform-board-worn": ((158, 121, 80), .92, "wood"),
    "platform-trestle": ((116, 83, 55), .92, "wood"),
    "platform-peg": ((157, 118, 76), .89, "wood"),
})


def build():
    asset = Asset(KEY, (2.10, .96, .86))
    boxes = []

    def timber(name, center, size, role, solid=False):
        asset.box(name, center, size, role)
        if solid:
            boxes.append((*center, *size))

    for x in (-.74, .74):
        for side in (-1, 1):
            z0, z1 = side*.34, side*.225
            footing(asset, "Chipped limestone footpad", x, z0, .165, .174, .092)
            a, b = (x, .096, z0), (x, .803, z1)
            beam_between(asset, "Splayed load-bearing oak leg", a, b, .119, .108, "platform-trestle")
            boxes.append((x, .046, z0, .165, .092, .174))
            boxes.append((x, (a[1]+b[1])*.5, (z0+z1)*.5, abs(z1-z0), .108*np.hypot(b[1]-a[1],z1-z0)/abs(z1-z0), .119, 90, (a[1]-b[1])/(z1-z0)))
            lash(asset, x, .755, side*.233, .142, .141)
            timber("Visible wood pin", (x+.064, .748, side*.233), (.020, .039, .039), "platform-peg")
        timber("Tenoned transverse stretcher", (x, .264, 0), (.081, .072, .64), "platform-trestle", True)
        timber("Flat top bearer", (x, .836, 0), (.154, .079, .715), "platform-trestle", True)
    a, b = (-.76, .277, -.322), (.76, .783, -.322)
    beam_between(asset, "Outer diagonal wind brace", a, b, .074, .055, "platform-trestle")
    boxes.append((0, .530, -.322, 1.52, .079, .055, 0, (.783-.277)/1.52))
    for i in range(6):
        z = -.295 + i*.118
        length = (2.10, 2.074, 2.093, 2.082, 2.095, 2.078)[i]
        timber("Deck board "+str(i+1), (0, .918, z), (length, .084, .112),
               "platform-board-worn" if i in (0, 3) else "platform-board")
    boxes.append((0, .918, 0, 2.10, .084, .702))
    for p in asset.parts:
        edges=Counter(tuple(sorted((f[i-1],v))) for f in p["faces"] for i,v in enumerate(f))
        assert set(edges.values()) == {2}, p["name"]
    return asset, boxes


def prepare(work):
    asset, _ = build()
    folder=work/KEY
    folder.mkdir(parents=True,exist_ok=True)
    bbmodel=folder/"white.bbmodel"
    write_bbmodel(asset,bbmodel)
    project=json.loads(bbmodel.read_text(encoding="utf-8"))
    data=io.BytesIO()
    Image.new("RGB",(16,16),(210,204,191)).save(data,format="PNG")
    project["textures"]=[{"id":"0","name":"Neutral workshop clay","width":16,"height":16,
                          "uv_width":16,"uv_height":16,"mode":"bitmap","saved":True,
                          "uuid":"50afcf33-2a8f-52d4-adc4-8d4730485213",
                          "source":"data:image/png;base64,"+base64.b64encode(data.getvalue()).decode()}]
    for element in project["elements"]:
        for face in element["faces"].values():
            face["texture"]=0
        if element["type"]=="cube":
            element.setdefault("origin",[0,0,0])
    bbmodel.write_text(json.dumps(project,ensure_ascii=False),encoding="utf-8")
    (folder/"white-mesh.json").write_text(json.dumps({
        "id":KEY,"size":asset.size,"parts":asset.parts,"bakeProfile":(.0031,.0011,.023,.005,.014)
    }),encoding="utf-8")
    target=work.parent/"white-assets"/MODEL
    target.parent.mkdir(parents=True,exist_ok=True)
    export_white(asset,target)


def unwrap(work):
    white=work.parent/"white-assets"/MODEL
    source=white.read_bytes()
    checker=work.parent/"checker-assets"/MODEL
    checker.parent.mkdir(parents=True,exist_ok=True)
    maps(work,(KEY,),{KEY:MODEL},{KEY:(512,(140,124,110,96,84,74,65))},lambda *_:None,pack_charts)
    checker.write_bytes(white.read_bytes())
    white.write_bytes(source)


def strip_frames(base, stage, output):
    src=base/"stages"/f"{stage}.glb"
    doc=surface.GLB(src)
    old=surface.GLB(src)
    primitives=doc.d["meshes"][0]["primitives"]
    count = 2772 if stage=="works" else 4284
    if len(primitives)==4:
        materials=[doc.d["materials"][p["material"]].get("name","") for p in primitives]
        assert materials[1].endswith(" wall") and materials[2].endswith(" deck")
        assert materials[3].startswith("Main-gate stairs")
        output.parent.mkdir(parents=True,exist_ok=True)
        if output.resolve()!=src.resolve():
            shutil.copyfile(src,output)
        streams=[len(doc.read(p["attributes"]["POSITION"])) for p in primitives]
        return dict(removed_triangles=0,preserved_vertex_streams=streams,bytes_removed=0)
    assert len(primitives)==5
    first=primitives[0]
    ix=doc.read(first["indices"]).reshape(-1,3)
    assert len(ix)==count
    mat=doc.d["materials"][first["material"]]["pbrMetallicRoughness"]
    tex=doc.d["textures"][mat["baseColorTexture"]["index"]]
    image=doc.d["images"][tex["source"]]
    view=doc.d["bufferViews"][image["bufferView"]]
    offset=view.get("byteOffset",0)
    palette=Image.open(io.BytesIO(doc.buf[offset:offset+view["byteLength"]])).convert("RGB")
    uv=doc.read(first["attributes"]["TEXCOORD_0"])[ix]
    colors={palette.getpixel((min(palette.width-1,int(float(u)*palette.width)),0))
            for u in np.unique(uv[:,:,0])}
    assert colors==set(WOOD[0 if stage=="works" else 1])
    primitives.pop(0)
    compact(doc)
    def texture_bytes(glb, index, key):
        t = glb.d["textures"][index]
        image = glb.d["images"][t["source"]]
        ref = glb.d["bufferViews"][image["bufferView"]]
        a=ref.get("byteOffset",0)
        key["index"]="bytes checked"
        return bytes(glb.buf[a:a+ref["byteLength"]]), glb.d["samplers"][t["sampler"]]
    samples=[]
    for a,b in zip(old.d["meshes"][0]["primitives"][1:],primitives,strict=True):
        for attr,index in a["attributes"].items():
            assert np.array_equal(old.read(index),doc.read(b["attributes"][attr]))
        assert ("indices" in a)==("indices" in b)
        if "indices" in a:
            assert np.array_equal(old.read(a["indices"]),doc.read(b["indices"]))
        ma=deepcopy(old.d["materials"][a["material"]])
        mb=deepcopy(doc.d["materials"][b["material"]])
        for material,other in ((ma,mb),(ma["pbrMetallicRoughness"],mb["pbrMetallicRoughness"])):
            for field,value in material.items():
                if field.endswith("Texture"):
                    ref=other[field]
                    ia,ib=value["index"],ref["index"]
                    assert texture_bytes(old,ia,value)==texture_bytes(doc,ib,ref)
        assert ma==mb
        samples.append(len(doc.read(b["attributes"]["POSITION"])))
    output.parent.mkdir(parents=True,exist_ok=True)
    doc.save(output)
    return dict(removed_triangles=count,preserved_vertex_streams=samples,
                bytes_removed=src.stat().st_size-output.stat().st_size)


def placements(work, survey_file):
    with survey_file.open(encoding="utf-8") as fh:
        rows=list(csv.DictReader(fh,delimiter="\t"))
    _,boxes=build()
    def values(seq):
        return "{"+",".join(f"{float(i):.7f}" for i in seq)+"}"
    text=["-- Generated from the phase survey by build_wall_work_platform.py.",
          "local parts={"]
    text.extend(" "+values(b)+"," for b in boxes)
    text.extend(("}", "return {placements={"))
    used=Counter()
    for row in rows:
        zone=row["stage"]
        key=(int(row["run"]),int(row["station"]))
        candidates=SITES if zone=="works" else RAISED_SITES
        if row["setback"]!="2.18" or key not in candidates:
            continue
        assert not any(int(row[k]) for k in ("wet","wall","props")),row
        assert row["min_floor"]==row["max_floor"]=="0.00000",row
        x,y,z=map(float,(row["x"],row["floor"],row["z"]))
        yaw=float(row["yaw"])
        tag=f"{key[0]}-{key[1]}"
        text.append(' {id="wall-work-platform",path="'+MODEL.as_posix()+'",zone="'+zone+
                    '",station="'+tag+'",pos='+values((x,y,z))+f',yaw={yaw:.6f},scale=1,boxes=parts}},')
        used[zone]+=1
    assert used=={"works":len(SITES),"raised":len(RAISED_SITES)},used
    text.append("}}")
    target=work.parent/"candidate-assets"/"WallWorkPlatformCollision.lua"
    target.write_text("\n".join(text)+"\n",encoding="utf-8")
    return dict(used)


if __name__=="__main__":
    cli=argparse.ArgumentParser(description=__doc__)
    cli.add_argument("step",choices=("white","maps","finish"))
    cli.add_argument("--work",type=Path,required=True)
    cli.add_argument("--survey",type=Path)
    cli.add_argument("--source-root",type=Path,default=GAME)
    args=cli.parse_args()
    work=args.work.resolve()
    if args.step=="finish":
        if args.survey is None:
            cli.error("--survey is required to place the runtime platform instances")
        finish(work,(KEY,),{KEY:MODEL},runtime_sizes=(512,256,512))
        destination=work.parent/"candidate-assets"
        result={stage:strip_frames(args.source_root,stage,destination/"stages"/f"{stage}.glb")
                for stage in ("works","raised")}
        result["placements"]=placements(work,args.survey)
        (work.parent/"stage-geometry.json").write_text(json.dumps(result,indent=2)+"\n",encoding="utf-8")
    else:
        {"white":prepare,"maps":unwrap}[args.step](work)
