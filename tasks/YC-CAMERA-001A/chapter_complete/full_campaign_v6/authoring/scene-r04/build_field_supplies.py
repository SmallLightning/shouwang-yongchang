"""Build fitted cut stones and tied straw bundles for the surveyed placements."""

import argparse
import json
from pathlib import Path

import numpy as np

from build_estate_pond_walk import write_closed_white
from build_props import Asset, beam_between, finish, maps, surface
from build_road_props import pack_charts
from restore_gable_panels import indices


STONE, BALES = "worksite-loose-stone", "alert-straw-bales"
PATHS = {STONE:"scene_new/61-stone-pile-color.glb", BALES:"stages/bales.glb"}
PACK = {STONE:(768,(235,210,190,170,150,130,110,94,80,68)),
        BALES:(1024,(161,142,124,108,94,84,72,62,52))}
BAKE = {STONE:(.0035,.0019,.029,.012,.025), BALES:(.0052,.0022,.034,.013,.028)}
SURVEY = {STONE:((-.54,0,-.225),(.54,.3763,.225)), BALES:((-.67,0,-.285),(.595,1.10,.305))}

surface.MATERIALS.update({
    "loose-schist": ((142,132,116),.94,"stone"),
    "loose-light": ((153,141,120),.93,"stone"),
    "loose-damp": ((119,116,102),.97,"stone"),
    "ripe-straw": ((169,131,70),.94,"cloth"),
    "late-straw": ((156,119,65),.96,"cloth"),
    "dry-straw": ((181,144,79),.94,"cloth"),
    "field-jute": ((102,75,47),.95,"wood"),
    "field-jute-light": ((128,95,57),.94,"wood"),
})


def loft(kit,label,contours,role):
    n=len(contours[0])
    end=(len(contours)-1)*n
    faces=[tuple(range(n)),tuple(range(end+n-1,end-1,-1))]
    for start in range(0,end,n):
        for j in range(n):
            k=(j+1)%n
            faces.append((start+j,start+j+n,start+k+n,start+k))
    kit.add(label,[point for ring in contours for point in ring],faces,role)


def stone(kit,label,center,span,cut,role):
    x,y,z=center
    w,h,d=span
    a,b=w/2,d/2
    t=cut
    profile=[(-a+t,-b),(a-t*.6,-b),(a,-b+t*.8),(a,b-t),
             (a-t*.8,b),(-a+t*.7,b),(-a,b-t*.6),(-a,-b+t)]
    contour=[]
    for index,(height,squeeze) in enumerate(((0,.93),(.17,1),(.80,.985),(1,.86))):
        lean=(index/3)**1.5
        contour.append([(x+p*squeeze+lean*t*.17,y+h*height,z+q*squeeze-lean*t*.13)
                        for p,q in profile])
    loft(kit,label,contour,role)


def stones():
    kit=Asset(STONE,(1.08,.3763,.45))
    specs=(
        ("Stone ground left",(-.364,0,-.007),(.332,.178,.327),.035,"loose-damp"),
        ("Stone ground middle",(-.043,0,-.018),(.364,.202,.406),.048,"loose-schist"),
        ("Stone ground right",(.325,0,-.003),(.417,.166,.383),.034,"loose-light"),
        ("Stone upper left",(-.343,.178,-.010),(.244,.147,.245),.031,"loose-light"),
        ("Stone upper middle",(-.015,.202,-.030),(.272,.173,.290),.035,"loose-schist"),
        ("Small seated chip A",(.164,0,.202),(.043,.031,.041),.008,"loose-damp"),
        ("Small seated chip B",(-.292,0,.193),(.064,.047,.060),.009,"loose-light"),
        ("Small seated chip C",(-.13,0,.197),(.039,.035,.048),.009,"loose-schist"),
    )
    for spec in specs:
        stone(kit,*spec)
    return kit


def bale_profile(y,z,h,d,corner):
    a,b=y,z-d/2
    c,e=y+h,z+d/2
    return [(a,b+corner),(a,e-corner),(a+corner,e),(c-corner,e),
            (c,e-corner),(c,b+corner),(c-corner,b),(a+corner,b)]


def bale_rope(kit,label,x,y,z,h,d,corner,thick):
    half=thick*.58
    outer=bale_profile(y-thick*.46,z,h+thick*.92,d+thick*.92,corner+thick*.28)
    inner=bale_profile(y+thick*.26,z,h-thick*.52,d-thick*.52,corner-thick*.18)
    vertices=[(cx,max(0,py),pz) for cx in (x-half,x+half) for ring in (outer,inner) for py,pz in ring]
    faces=[]
    for i in range(8):
        j=(i+1)%8
        faces.extend(((i,j,j+8,i+8),(i+16,i+24,j+24,j+16),
                      (j,i,i+16,j+16),(i+8,j+8,j+24,i+24)))
    kit.add(label,vertices,faces,"field-jute")
    knot=(x+.005,y+h*.30,z+d/2-.002)
    stone(kit,label+" knot",(knot[0],knot[1]-.020,knot[2]),(.042,.043,.032),.008,"field-jute-light")
    beam_between(kit,label+" short tail",knot,(x+.034,y+h*.11,z+d/2+.008),
                 .013,.008,"field-jute")


def bale(kit,label,limits,role,stations):
    x0,x1,y,z,h,d=limits
    corner=min(h,d)*.127
    yz=bale_profile(y,z,h,d,corner)
    loops=[]
    for x,ratio in ((x0,.850),(x0+.039,1),(x1-.039,1),(x1,.882)):
        oy=y+h*.50
        loops.append([(x,oy+(yy-oy)*ratio,z+(zz-z)*ratio) for yy,zz in yz])
    loft(kit,label,loops,role)
    for i,t in enumerate(stations):
        bale_rope(kit,label+f" binding {i+1}",x0+(x1-x0)*t,y,z,h,d,corner,.016)


def bales():
    kit=Asset(BALES,(1.265,1.1,.59))
    bale(kit,"Bundle left",(-.653,-.019,0,.007,.534,.545),"late-straw",(.48,))
    bale(kit,"Bundle right",(.009,.587,0,.015,.534,.545),"ripe-straw",(.60,))
    bale(kit,"Bundle upper",(-.427,.350,.534,.013,.546,.551),"dry-straw",(.22,.76))
    return kit


standard_paint=surface.paint


def paint(role,w,h,density,seed):
    base,orm,relief=standard_paint(role,w,h,density,seed)
    v,u=np.indices((h,w),dtype=np.float32)/density
    if role.endswith("straw"):
        strands=np.sin(v*156+np.sin(u*32+seed)*.55+np.sin(v*42)*.73)
        flakes=np.sin(u*39+v*118+seed)*np.cos(u*13-v*69)
        skin=2.0+strands*7.2+flakes*4.8
        relief=relief*.29+strands*.44+flakes*.18
        base=np.rint(np.clip(base.astype(float)+skin[...,None],0,255)).astype(np.uint8)
    if role.startswith("loose-"):
        tool=np.sin(u*86+v*24+seed)*np.cos(v*60-u*11)
        edges=np.minimum.reduce([u,v,u.max()-u,v.max()-v])
        mark=np.exp(-np.abs(edges-.031)*47)
        relief=relief+.14*tool
        base=np.rint(np.clip(base.astype(float)+(2.4*tool-6.8*mark)[...,None],0,255)).astype(np.uint8)
    return base,orm,relief


def colliders(assets):
    # Use individual stone and bundle footprints. Ground chips and soft rope
    # ends are below walking clearance and need no separate blocking volume.
    parts={"stonePile":[],"bales":[]}
    for asset,kind,wanted in ((assets[0],"stonePile","Stone "), (assets[1],"bales","Bundle ")):
        for part in asset.parts:
            if not part["name"].startswith(wanted) or "binding" in part["name"]:
                continue
            xyz=np.asarray(part["vertices"])
            lo,hi=xyz.min(0),xyz.max(0)
            values=[*((lo+hi)*.5),*(hi-lo)]
            parts[kind].append(values)
    return parts


def write_collision(out,kit):
    refs=colliders(kit)
    lua=["-- Generated by build_field_supplies.py from the fitted stone and bale geometry.","return {"]
    for name,parts in refs.items():
        lua.append(f" {name}={{")
        for box in parts:
            lua.append("  {"+",".join(f"{v:.6f}" for v in box)+"},")
        lua.append(" },")
    lua.extend(("}",""))
    (out/"FieldSupplyCollision.lua").write_text("\n".join(lua),encoding="utf-8")
    return {name:len(data) for name,data in refs.items()}


def white(work):
    for asset in (stones(),bales()):
        write_closed_white(asset,work,PATHS[asset.name],BAKE[asset.name])


def unwrap(work):
    surface.paint=paint
    root=work.parent
    before={p:(root/"white-assets"/p).read_bytes() for p in PATHS.values()}
    maps(work,tuple(PATHS),PATHS,PACK,details=lambda *_:None,packer=pack_charts)
    for rel,original in before.items():
        white_glb=root/"white-assets"/rel
        checker=root/"checker-assets"/rel
        checker.parent.mkdir(parents=True,exist_ok=True)
        checker.write_bytes(white_glb.read_bytes())
        white_glb.write_bytes(original)


def final(work):
    finish(work,tuple(PATHS),PATHS,(640,384,512))
    candidate=work.parent/"candidate-assets"
    report={}
    for name,rel in PATHS.items():
        glb=surface.GLB(candidate/rel)
        p=glb.d["meshes"][0]["primitives"][0]
        xyz=glb.read(p["attributes"]["POSITION"])
        first,last=np.asarray(SURVEY[name])
        low,high=xyz.min(0),xyz.max(0)
        assert abs(low[1])<1e-6 and (low>=first-.0003).all() and (high<=last+.0003).all(),(name,low,high)
        report[name]={"triangles":len(indices(glb,p,len(xyz)))//3,"bounds_local_H":[low.tolist(),high.tolist()]}
    report["collision_boxes"]=write_collision(candidate,(stones(),bales()))
    (work.parent/"geometry.json").write_text(json.dumps(report,indent=2)+"\n")


if __name__=="__main__":
    cli=argparse.ArgumentParser(description=__doc__)
    cli.add_argument("stage",choices=("white","maps","finish"))
    cli.add_argument("--work",type=Path,required=True)
    args=cli.parse_args()
    {"white":white,"maps":unwrap,"finish":final}[args.stage](args.work)
