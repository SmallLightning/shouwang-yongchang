"""Generate the fitted indoor furniture for the estate dressing grid."""

import argparse
from collections import Counter
import json
import math
from pathlib import Path

import numpy as np

from build_estate_and_range_details import blockbench_white
from build_props import Asset, beam_between, finish, maps, surface
from build_quality_props import pin
from build_road_props import pack_charts


SCREEN, SHELF, TEA, LAMP, CHAIR = "folding-rush-screen", "open-book-rack", "low-tea-table", "standing-paper-lantern", "elm-armchair"
PATHS = {
    SCREEN:"v2models/furn-screen.glb",
    SHELF:"v2models/furn-shelf.glb",
    TEA:"v2models/furn-tea.glb",
    LAMP:"v2models/furn-lamp.glb",
    CHAIR:"v2models/furn-chair.glb",
}
PACK = {
    SCREEN:(640,(180,160,145,130,115,102,90,78,68)),
    SHELF:(640,(160,145,130,115,102,90,78,68)),
    TEA:(384,(195,178,162,146,130,112,98)),
    LAMP:(512,(205,189,171,155,140,124,111,96)),
    CHAIR:(512,(185,170,155,140,124,110,97,82)),
}
PROFILES={key:(.0035,.0011,.031,.010,.019) for key in PATHS}
PROFILES[TEA]=(.0048,.0014,.038,.011,.022)
surface.MATERIALS.update({
    "interior-elm":((125,84,56),.88,"wood"),
    "interior-worn":((151,105,72),.85,"wood"),
    "interior-turned":((113,76,53),.92,"wood"),
    "dark-joinery":((98,66,46),.93,"wood"),
    "old-iron":((74,69,59),.80,"stone"),
    "woven-rush":((159,133,94),.95,"cloth"),
    "book-blue":((74,87,95),.92,"cloth"),
    "book-walnut":((118,82,61),.94,"cloth"),
    "book-paper":((159,142,107),.97,"cloth"),
    "book-thread":((166,146,108),.94,"cloth"),
    "tea-board":((147,103,68),.88,"wood"),
    "tea-border":((126,84,55),.84,"wood"),
    "lantern-dark":((99,63,44),.87,"wood"),
    "lantern-paper":((189,155,99),.89,"cloth"),
    "lantern-gilt":((147,110,67),.83,"wood"),
    "chair-elm":((113,70,52),.88,"wood"),
    "chair-edge":((145,91,61),.85,"wood"),
})

def leg(asset,name,sections,role):
    pts=[(x+u*w*.5,y,z+v*d*.5) for y,x,z,w,d in sections for u,v in ((-1,-1),(1,-1),(1,1),(-1,1))]
    faces=[(0,1,2,3)]
    for band in range(len(sections)-1):
        base=band*4
        for i in range(4):
            j=(i+1)%4
            faces.append(tuple(base+k for k in (i,i+4,j+4,j)))
    last=len(pts)-4
    faces.append((last,last+3,last+2,last+1))
    asset.add(name,pts,faces,role)


def trim_board(asset,name,y,x,z,w,d,role,dark):
    asset.box(name+" inset boards",(x,y,z),(w-.052,.036,d-.052),role)
    for sign in (-1,1):
        asset.box(name+f" long beaded rail {sign}",(x,y,z+sign*(d-.026)*.5),(w,.044,.026),dark)
        asset.box(name+f" short end rail {sign}",(x+sign*(w-.026)*.5,y,z),(.026,.044,d-.052),dark)


def transform_leaf(asset,leaf,x,z,angle):
    t=math.radians(angle)
    cos,sin=math.cos(t),math.sin(t)
    for part in leaf.parts:
        vertices=[(x+u*cos+v*sin,y,z-u*sin+v*cos) for u,y,v in part["vertices"]]
        asset.add(part["name"],vertices,part["faces"],part["role"])


def screen():
    asset=Asset(SCREEN,(.74,1.345,.45))
    for index,px,pz,yaw in ((0,-.235,-.083,-22),(1,0,-.038,0),(2,.235,-.083,22)):
        label=f"Panel {index+1}"
        a=Asset(label,(.25,1.345,.075))
        for s in (-1,1):
            xx=s*.1055
            a.box(label+f" grounded stile {s}",(xx,.670,0),(.027,1.34,.043),"interior-elm")
            a.box(label+f" handled edge {s}",(xx,.700,.024),(.012,1.137,.010),"interior-worn")
            for y in (.269,1.125):
                a.box(label+f" peg {s}:{y}",(xx,y,.030),(.012,.016,.010),"old-iron")
        for y,h in ((.137,.039),(.364,.036),(1.086,.039),(1.324,.042)):
            a.box(label+f" mortised cross rail {y}",(0,y,0),(.225,h,.049),"interior-turned")
        a.box(label+" reed weave infill",(0,.724,0),(.182,.689,.024),"woven-rush")
        a.box(label+" low carved panel",(0,.249,0),(.181,.184,.025),"interior-elm")
        for y in (.182,.311):
            a.box(label+f" carved step trim {y}",(0,y,.019),(.168,.017,.013),"interior-worn")
        for y in (1.163,1.244):
            a.box(label+f" top fretwork rail {y}",(0,y,.003),(.185,.015,.019),"interior-elm")
        for j,xx in enumerate((-.059,0,.059)):
            a.box(label+f" alternating short fret {j}",(xx,1.185+(j%2)*.043,0),(.014,.082,.021),"interior-turned")
        transform_leaf(asset,a,px,pz,yaw)
    for x in (-.119,.119):
        for y in (.405,1.046):
            asset.box(f"Hinge strap {x}:{y}",(x,y,-.010),(.046,.032,.013),"old-iron")
            pin(asset,f"Hinge pin {x}:{y}",(x,y,-.001),.008,.051,"old-iron",6)
    for x in (-.323,.323):
        asset.box(f"Screen rear stabilizer {x}",(x,.026,-.117),(.065,.052,.202),"dark-joinery")
    return asset


def book(asset,name,x,y,z,w,h,d,cover):
    asset.box(name+" page block",(x,y,z),(w-.006,h-.007,d-.011),"book-paper")
    asset.box(name+" wrapped spine",(x,y,z+d*.5-.006),(w,h,.012),cover)
    for sign in (-1,1):
        asset.box(name+f" cover board {sign}",(x+sign*(w*.5-.004),y,z),(.008,h,d),cover)
    for dy in (-.25,.25):
        asset.box(name+f" binding thread {dy}",(x,y+dy*h,z+d*.5+.0007),(w+.001,.008,.004),"book-thread")


def shelf():
    asset=Asset(SHELF,(.74,1.545,.55))
    for sx in (-1,1):
        for sz in (-1,1):
            x,z=sx*.313,sz*.209
            asset.box(f"Wooden foot socket {sx}:{sz}",(x,.046,z),(.098,.092,.101),"interior-turned")
            asset.box(f"Continuous rack post {sx}:{sz}",(x,.749,z),(.066,1.46,.068),"interior-elm")
            for y in (.148,.530,1.045,1.476):
                asset.box(f"Visible shelf pin {sx}:{sz}:{y}",(x,y,z+sz*.036),(.024,.020,.012),"interior-worn")
    for j,y in enumerate((.148,.530,1.045,1.523)):
        trim_board(asset,f"Three planks shelf {j+1}",y,0,0,.74 if j==3 else .647,.55 if j==3 else .478,
                   "interior-elm","interior-worn")
        if j<3:
            asset.box(f"Rail below shelf {j+1}",(0,y-.042,.191),(.611,.045,.049),"dark-joinery")
            asset.box(f"Open back ledge {j+1}",(0,y+.115,-.214),(.622,.044,.044),"interior-turned")
    for x in (-.309,.309):
        asset.box(f"Shaped crown joint {x}",(x,1.429,0),(.085,.122,.468),"interior-turned")
    for j,(x,y,colour) in enumerate(((.216,.279,"book-blue"),(.259,.266,"book-walnut"),
                                   (-.252,1.158,"book-walnut"),(-.202,1.171,"book-blue"))):
        source=.170 if y<.5 else 1.067
        book(asset,f"Stitched upright volume {j}",x,y,.018,.044,2*(y-source),.194,colour)
    for j,y in enumerate((.574,.603)):
        # Stack the lower broad volume flat and vary its rim like folded paper.
        asset.box(f"Flat volume spine {j}",(.203,y,.032),(.168,.027,.200),"book-blue" if j else "book-walnut")
        asset.box(f"Flat volume page edges {j}",(.209,y,.048),(.152,.015,.188),"book-paper")
    return asset


def tea():
    asset=Asset(TEA,(.74,.425,.55))
    for sx in (-1,1):
        for sz in (-1,1):
            leg(asset,f"Splayed hoof foot {sx}:{sz}",((0,sx*.299,sz*.203,.072,.069),
                (.037,sx*.301,sz*.205,.071,.067),(.095,sx*.294,sz*.198,.051,.053),
                (.326,sx*.271,sz*.176,.053,.055),(.370,sx*.267,sz*.174,.066,.058)),"interior-elm")
            for height in (.309,.342):
                asset.box(f"Peg end {sx}:{sz}:{height}",(sx*.277,height,sz*.210),(.018,.017,.012),"interior-worn")
    for s in (-1,1):
        asset.box(f"Long aproned stretcher {s}",(0,.326,s*.189),(.543,.073,.043),"interior-turned")
        asset.box(f"End aproned stretcher {s}",(s*.274,.326,0),(.044,.073,.388),"interior-turned")
    for z in (-.164,0,.164):
        asset.box(f"Separate top slat {z}",(0,.4025,z),(.680,.045,.161),"tea-board")
    for s in (-1,1):
        asset.box(f"Mitred low table end {s}",(s*.357,.403,0),(.026,.044,.500),"tea-border")
        asset.box(f"Mitred low table side {s}",(0,.402,s*.261),(.74,.043,.028),"tea-border")
        asset.box(f"Worn edge highlight {s}",(0,.407,s*.274),(.69,.009,.002),"interior-worn")
    return asset


def lamp():
    asset=Asset(LAMP,(.40,1.50,.40))
    for s in (-1,1):
        asset.box(f"Cross-foot lengthwise grounded end {s}",(s*.116,.034,0),(.168,.068,.073),"lantern-dark")
        asset.box(f"Cross-foot transverse grounded end {s}",(0,.034,s*.116),(.073,.068,.168),"lantern-dark")
    asset.box("Square plinth mortise",(0,.063,0),(.111,.126,.111),"dark-joinery")
    asset.box("Tall household post",(0,.443,0),(.061,.798,.061),"interior-elm")
    asset.box("Under-saddle pinned scarf",(0,.809,0),(.096,.083,.102),"lantern-dark")
    for s in (-1,1):
        beam_between(asset,f"Short bracket from pole to shade {s}",(0,.786,0),(s*.126,.874,0),.040,.045,"lantern-dark")
    for y,dim in ((.889,.351),(1.326,.369),(1.374,.389)):
        asset.box(f"Square shade frame perimeter {y}",(0,y,0),(dim,.037,dim),"lantern-dark")
    for s in (-1,1):
        asset.box(f"Frosted linen paper face {s}",(0,1.108,s*.154),(.309,.416,.012),"lantern-paper")
        asset.box(f"Frosted linen paper end {s}",(s*.154,1.108,0),(.012,.416,.297),"lantern-paper")
        for v in (-.154,-.052,.052,.154):
            asset.box(f"Slender vertical front stave {s}:{v}",(v,1.109,s*.166),(.015,.415,.016),"lantern-dark")
            if abs(v)<.100:
                asset.box(f"Slender vertical side stave {s}:{v}",(s*.166,1.109,v),(.016,.415,.015),"lantern-dark")
        asset.box(f"Lower brass binding face {s}",(0,.901,s*.177),(.354,.012,.008),"lantern-gilt")
        asset.box(f"Lower brass binding side {s}",(s*.177,.901,0),(.008,.012,.347),"lantern-gilt")
    leg(asset,"Profile of shallow wood hood",((1.362,0,0,.370,.370),(1.392,0,0,.352,.352),
        (1.431,0,0,.073,.073)),"lantern-dark")
    pin(asset,"Turned little top knob",(0,1.471,0),.028,.058,"lantern-gilt",8)
    return asset


def chair():
    asset=Asset(CHAIR,(.74,1.155,.55))
    for sx in (-1,1):
        for sz in (-1,1):
            leg(asset,f"Sturdy outer leg {sx}:{sz}",((0,sx*.326,sz*.234,.065,.068),
                (.044,sx*.324,sz*.234,.064,.067),(.382,sx*.301,sz*.203,.061,.058),
                (.432,sx*.297,sz*.201,.066,.066)),"chair-elm")
        beam_between(asset,f"Raked back stile {sx}",(sx*.295,.420,-.205),(sx*.293,1.127,-.245),
            .059,.049,"chair-elm")
        leg(asset,f"Forward arm support {sx}",((.419,sx*.289,.201,.048,.046),
            (.634,sx*.292,.190,.050,.045)),"chair-elm")
        beam_between(asset,f"Worn arm rail {sx}",(sx*.292,.651,-.207),(sx*.292,.634,.244),
            .065,.048,"chair-edge")
        asset.box(f"Side tenoned rail {sx}",(sx*.314,.166,0),(.047,.048,.436),"chair-elm")
        asset.box(f"Side under seat rail {sx}",(sx*.300,.375,0),(.051,.064,.421),"chair-elm")
        for z in (-.235,.235):
            asset.box(f"Seat joint pin {sx}:{z}",(sx*.295,.372,z),(.023,.016,.013),"chair-edge")
    for s in (-1,1):
        asset.box(f"Crosstie {s}",(0,.175 if s>0 else .207,s*.213),(.600,.046,.045),"chair-elm")
        asset.box(f"Seat apron {s}",(0,.386,s*.215),(.611,.065,.055),"chair-elm")
    trim_board(asset,"Recessed four-board seat",.422,0,0,.665,.492,"chair-elm","chair-edge")
    asset.box("Rear shoulder brace",(0,.551,-.221),(.564,.043,.038),"chair-elm")
    leg(asset,"Splined broad back board",((.552,0,-.219,.167,.035),(.650,0,-.226,.151,.039),
        (.924,0,-.234,.130,.037),(1.082,0,-.240,.168,.041),(1.127,0,-.245,.176,.039)),"chair-elm")
    for x in (-.040,0,.040):
        beam_between(asset,f"Carved centre back line {x}",(x,.601,-.199),(x,1.095,-.220),.007,.008,"chair-edge")
    crest=((-.362,1.132),(-.283,1.115),(-.185,1.122),(-.108,1.141),
           (.108,1.141),(.185,1.122),(.283,1.115),(.362,1.132))
    for j,((x0,y0),(x1,y1)) in enumerate(zip(crest,crest[1:])):
        beam_between(asset,f"Shaped crest rail {j}",(x0,y0-.010,-.241),(x1,y1-.010,-.241),
            .043,.048,"chair-edge")
    return asset


def white(work):
    for asset in (screen(),shelf(),tea(),lamp(),chair()):
        folder=work/asset.name
        folder.mkdir(parents=True,exist_ok=True)
        editor=Asset(asset.name,asset.size)
        model=surface.Geometry()
        for part in asset.parts:
            edges=Counter((face[i-1],v) for face in part["faces"] for i,v in enumerate(face))
            assert all(n==1 and edges[b,a]==1 for (a,b),n in edges.items()),part["name"]
            faces=[]
            for face in part["faces"]:
                model.face([part["vertices"][i] for i in face],"bdb6a9")
                if len(face)<=4:
                    faces.append(face)
                else:
                    faces.extend((face[0],face[j],face[j+1]) for j in range(1,len(face)-1))
            editor.parts.append(dict(part,faces=faces))
        blockbench_white(editor,folder/"white.bbmodel")
        path=work.parent/"white-assets"/PATHS[asset.name]
        path.parent.mkdir(parents=True,exist_ok=True)
        model.export(path)
        source={"id":asset.name,"size":asset.size,"parts":asset.parts,"bakeProfile":PROFILES[asset.name]}
        (folder/"white-mesh.json").write_text(json.dumps(source),encoding="utf-8")


def unwrap(work):
    for name,rel in PATHS.items():
        white_path=work.parent/"white-assets"/rel
        white_data=white_path.read_bytes()
        maps(work,(name,),PATHS,PACK,packer=pack_charts)
        checker=work.parent/"checker-assets"/rel
        checker.parent.mkdir(parents=True,exist_ok=True)
        white_path.replace(checker)
        white_path.write_bytes(white_data)


if __name__=="__main__":
    cli=argparse.ArgumentParser(description=__doc__)
    cli.add_argument("stage",choices=("white","maps","finish"))
    cli.add_argument("--work",required=True,type=Path)
    options=cli.parse_args()
    if options.stage=="white":
        white(options.work)
    elif options.stage=="maps":
        unwrap(options.work)
    else:
        for key in PATHS:
            resolution=(512,256,384) if key in (SCREEN,SHELF) else (384,256,384)
            finish(options.work,(key,),PATHS,resolution)
