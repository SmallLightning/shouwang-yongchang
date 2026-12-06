"""Create the four estate courtyard furnishings from their design sheets."""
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

STONE, TREE, LOTUS, LAMP = "stone-table-set", "pomegranate-bonsai", "celadon-lotus-vat", "lotus-palace-lamp"
PATHS = {
    STONE: "v2models/furn-stone.glb",
    TREE: "v3models/furn-bonsai.glb",
    LOTUS: "v3models/furn-lotus.glb",
    LAMP: "v6models/palace-lamp.glb",
}
PROFILE = {
    STONE:(.0045,.0015,.032,.011,.023),
    TREE:(.0022,.0013,.025,.007,.014),
    LOTUS:(.0022,.0008,.024,.006,.014),
    LAMP:(.0024,.0009,.022,.007,.016),
}
PACK={
    STONE:(384,(225,208,192,176,158,142,128)),
    TREE:(640,(210,195,182,170,158,146,133,121)),
    LOTUS:(512,(202,185,171,158,145,131,118)),
    LAMP:(384,(215,197,180,165,150,136,124,111)),
}
SURFACES = {
    "granite-light":((153,149,132),.92,"stone"),
    "granite-shadow":((126,123,111),.96,"stone"),
    "granite-foot":((119,122,101),.96,"stone"),
    "pome-clay":((129,83,60),.92,"stone"),
    "pome-lip":((150,104,77),.89,"stone"),
    "pome-soil":((71,56,44),.99,"stone"),
    "pome-bark":((108,76,51),.94,"wood"),
    "pome-bark-lit":((126,90,57),.91,"wood"),
    "pome-leaf":((83,107,59),.92,"wood"),
    "pome-young":((110,123,65),.92,"wood"),
    "pome-shade":((65,86,53),.93,"wood"),
    "pome-skin":((156,65,47),.86,"stone"),
    "pome-crown":((142,102,53),.94,"wood"),
    "vat-rim":((110,143,140),.72,"stone"),
    "vat-belly":((91,131,130),.79,"stone"),
    "vat-interior":((67,104,101),.85,"stone"),
    "vat-water":((66,102,105),.57,"cloth"),
    "vat-foot":((137,100,74),.93,"stone"),
    "lotus-leaf":((82,119,64),.91,"wood"),
    "lotus-stem":((67,95,54),.94,"wood"),
    "lotus-petal":((203,148,148),.91,"cloth"),
    "lotus-inner":((221,179,173),.92,"cloth"),
    "lotus-heart":((178,141,78),.92,"stone"),
    "lamp-stone":((91,95,89),.94,"stone"),
    "lamp-frame":((90,62,42),.9,"wood"),
    "lamp-lacquer":((113,70,52),.83,"wood"),
    "lamp-trim":((139,111,66),.77,"wood"),
    "lamp-paper":((187,152,101),.9,"cloth"),
}
surface.MATERIALS.update(SURFACES)


def profile(asset,name,origin,sections,role,segments=8,depth=1,loop=False):
    x,y,z=origin
    pts=[(x+r*math.cos(a*math.tau/segments),y+lift,z+depth*r*math.sin(a*math.tau/segments))
         for lift,r in sections for a in range(segments)]
    faces=[] if loop else [tuple(range(segments))]
    for band in range(len(sections) if loop else len(sections)-1):
        p=band*segments
        next_ring=(band+1)%len(sections)*segments
        for i in range(segments):
            j=(i+1)%segments
            faces.append((p+i,next_ring+i,next_ring+j,p+j))
    if not loop:
        faces.append(tuple(reversed(range(len(pts)-segments,len(pts)))))
    asset.add(name,pts,faces,role)


def stone():
    asset=Asset(STONE,(.74,.665,.55))
    profile(asset,"Grounded dressed octagonal base",(0,0,0),[(0,.170),(.037,.177),(.090,.160),(.115,.125)],
            "granite-foot",8,.86)
    profile(asset,"Tapered quarried pedestal",(0,0,0),[(.112,.118),(.155,.109),(.470,.077),(.520,.113)],
            "granite-shadow",8,.84)
    profile(asset,"Keyed spreading table corbel",(0,0,0),[(.509,.102),(.532,.146),(.557,.201),(.581,.235)],
            "granite-shadow",8,.83)
    profile(asset,"Chamfered water-worn table slab",(0,0,0),[(.571,.234),(.597,.266),(.646,.266),(.665,.243)],
            "granite-light",8,.88)
    for sign in (-1,1):
        x,z=sign*.273,sign*.095
        profile(asset,f"Worn stool seat {sign}",(x,0,z),[(.197,.075),(.219,.091),(.256,.092),(.271,.081)],
                "granite-light",8)
        for xx in (-.052,.052):
            for zz in (-.052,.052):
                asset.box(f"Planted stool leg {sign}:{xx}:{zz}",(x+xx,.108,z+zz),(.034,.216,.034),"granite-shadow")
        for zz in (-.054,.054):
            asset.box(f"Lower stool rail {sign}:{zz}",(x,.072,z+zz),(.109,.031,.029),"granite-foot")
    return asset


def taper(asset,name,a,b,r0,r1,role,segments=7):
    a,b=np.asarray(a),np.asarray(b)
    u=b-a
    u=u/np.linalg.norm(u)
    guide=np.array([0.,0.,1.])
    side=np.cross(u,guide)
    side/=np.linalg.norm(side)
    cross=np.cross(u,side)
    pts=[(p+r*(math.cos(t*math.tau/segments)*side+math.sin(t*math.tau/segments)*cross)).tolist()
         for p,r in ((a,r0),(b,r1)) for t in range(segments)]
    faces=[tuple(reversed(range(segments))),tuple(range(segments,2*segments))]
    for t in range(segments):
        n=(t+1)%segments
        faces.append((t,n,n+segments,t+segments))
    asset.add(name,pts,faces,role)


def bonsai():
    asset=Asset(TREE,(.875,1.26,.52))
    for x in (-.254,.254):
        for z in (-.147,.147):
            asset.box(f"Four ceramic feet {x}:{z}",(x,.020,z),(.103,.040,.092),"pome-clay")
    asset.box("Recessed earthenware pot bottom",(0,.059,0),(.61,.052,.415),"pome-clay")
    asset.box("Dark soil within the rim",(0,.166,0),(.603,.183,.398),"pome-soil")
    for sign in (-1,1):
        asset.box(f"Long planter wall {sign}",(0,.160,sign*.212),(.650,.209,.044),"pome-clay")
        asset.box(f"Short planter wall {sign}",(sign*.317,.160,0),(.038,.209,.417),"pome-clay")
        asset.box(f"Cut planter long lip {sign}",(0,.261,sign*.220),(.688,.045,.060),"pome-lip")
        asset.box(f"Cut planter short lip {sign}",(sign*.335,.261,0),(.045,.045,.399),"pome-lip")
    trunk=[((-.067,.241,.020),.078),((-.045,.420,-.012),.058),
           ((.063,.598,.006),.049),((-.060,.765,-.022),.038),
           ((.039,.901,.030),.024),((.000,1.061,-.014),.017),((.071,1.155,-.044),.010)]
    for i,((a,r),(b,s)) in enumerate(zip(trunk,trunk[1:])):
        taper(asset,f"Old twisted trunk segment {i}",a,b,r,s,"pome-bark" if i%2 else "pome-bark-lit")
    for i,z in enumerate((-.131,.138,.006)):
        target=((-1)**i*.195,.249,z)
        taper(asset,f"Root emerging into soil {i}",(-.063,.327,.013),target,.035,.013,"pome-bark")
    fans=[
      ((.056,.56,.012),(.262,.640,.082),(.343,.735,.101)),
      ((-.023,.720,-.020),(-.247,.772,.079),(-.360,.840,.109)),
      ((.018,.897,.027),(.246,.935,-.094),(.357,1.019,-.116)),
      ((.000,1.046,-.015),(-.172,1.111,-.070),(-.249,1.183,-.096)),
      ((.043,1.098,-.037),(.125,1.165,.020),(.203,1.194,.127)),
    ]
    for i,(a,b,c) in enumerate(fans):
        taper(asset,f"Living branch {i}",a,b,.023,.015,"pome-bark")
        taper(asset,f"Leaf-bearing branch tip {i}",b,c,.015,.009,"pome-bark-lit")
        x,y,z=c
        for j,(dx,dz,dy) in enumerate(((0,0,0),(-.051,.012,.018),(.053,.009,.041),
                        (-.035,-.064,.005),(.027,-.060,.022),(-.027,.058,.014),(.022,.066,-.014))):
            if not -0.403<x+dx<.405: continue
            asset.box(f"Staggered foliage pad {i}:{j}",(x+dx,min(y+dy,1.238),z+dz),
                    (.062+(j%3)*.012,.032+(j%2)*.008,.070+(j%2)*.010),
                    ("pome-leaf","pome-young","pome-shade")[(i+j)%3])
        taper(asset,f"Fruit pedicel {i}",c,(x,y-.054,z),.008,.005,"pome-bark")
        profile(asset,f"Hanging pomegranate {i}",(x,y-.107,z),
                [(0,.023),(.014,.036),(.052,.037),(.067,.023)],"pome-skin",8)
        pin(asset,f"Dry fruit crown {i}",(x,y-.110,z),.014,.014,"pome-crown",5)
    return asset


def lotus_leaf(asset,name,x,y,z,r,phase):
    # The open wedge joins the rim to the centre; the two leaf skins are closed.
    n=12
    fan=[(0.,0.)]+[(r*math.cos(phase+t*(math.tau-.53)/n),r*math.sin(phase+t*(math.tau-.53)/n)) for t in range(n+1)]
    ring=len(fan)
    vertices=[(x+u,y+d+(0 if not j else .016),z+v)
              for d in (0.,-.016) for j,(u,v) in enumerate(fan)]
    faces=[]
    for j in range(1,ring-1):
        faces.extend(((0,j+1,j),(ring,ring+j,ring+j+1)))
    for j in range(ring):
        k=(j+1)%ring
        faces.append((j,k,ring+k,ring+j))
    asset.add(name,vertices,faces,"lotus-leaf")


def lotus():
    asset=Asset(LOTUS,(.64,.70,.62))
    profile(asset,"Unglazed raised foot ring",(0,0,0),[(0,.193),(.045,.198),(.062,.208)],"vat-foot",20,.97)
    profile(asset,"Thrown ceramic shell and inner shoulder",(0,0,0),
            [(.043,.200),(.106,.238),(.207,.290),(.340,.315),(.420,.296),(.489,.284),
             (.497,.274),(.466,.262),(.358,.266),(.216,.250),(.088,.175)],
            "vat-belly",20,.97)
    profile(asset,"Rolled celadon rim",(0,0,0),
            [(.424,.277),(.433,.311),(.474,.320),(.492,.300),(.484,.273),(.451,.265)],
            "vat-rim",20,.97,loop=True)
    profile(asset,"Set water surface below lip",(0,0,0),[(.432,.271),(.440,.269)],"vat-water",20,.97)
    for i,(x,y,z,r,phase) in enumerate(((-.090,.469,-.097,.129,.38),(.102,.484,.061,.113,2.02),
                                (-.039,.451,.121,.064,.08))):
        taper(asset,f"Floating leaf stem {i}",(x,.43,z),(x,y,z),.008,.006,"lotus-stem",5)
        lotus_leaf(asset,f"Notched lotus leaf {i}",x,y,z,r,phase)
    cx,cz=.098,-.101
    taper(asset,"Stem carrying blossom",(cx,.424,cz),(cx-.012,.613,cz+.014),.011,.008,"lotus-stem",6)
    cx,cz=cx-.012,cz+.014
    profile(asset,"Green outer calyx",(cx,.595,cz),[(0,.028),(.019,.046),(.031,.036)],"lotus-stem",8)
    for row,(count,r,top) in enumerate(((7,.059,.682),(5,.036,.699))):
        for j in range(count):
            a=math.tau*(j+row*.4)/count
            ca,sa=math.cos(a),math.sin(a)
            start=(cx+ca*.019,.612+row*.010,cz+sa*.019)
            end=(cx+ca*r,top-(j%3)*.006,cz+sa*r)
            taper(asset,f"Upright cupped petal {row}:{j}",start,end,.020-row*.004,.006,"lotus-petal" if row==0 else "lotus-inner",5)
    pin(asset,"Seed cup inside petals",(cx,.657,cz),.018,.022,"lotus-heart",7)
    return asset


def lamp():
    asset=Asset(LAMP,(.44,1.193,.44))
    profile(asset,"Octagonal grounded dark stone foot",(0,0,0),
            [(0,.212),(.043,.215),(.078,.191),(.105,.147),(.143,.133)],"lamp-stone")
    profile(asset,"Mortise collar above stone",(0,0,0),[(.137,.091),(.184,.092),(.222,.072)],"lamp-frame")
    asset.box("Slender lantern post",(0,.402,0),(.074,.406,.074),"lamp-frame")
    asset.box("Carved waist collar",(0,.378,0),(.092,.052,.092),"lamp-lacquer")
    profile(asset,"Carved support under shade",(0,0,0),[(.564,.052),(.595,.081),(.625,.124),(.646,.179)],"lamp-frame")
    profile(asset,"Lower pinning ring",(0,0,0),[(.637,.174),(.674,.180)],"lamp-trim")
    profile(asset,"Screen of paper panels",(0,0,0),[(.661,.151),(.989,.157)],"lamp-paper")
    profile(asset,"Upper joinery ring",(0,0,0),[(.980,.175),(1.018,.183)],"lamp-trim")
    for j in range(8):
        a=j*math.tau/8
        x,z=.155*math.cos(a),.155*math.sin(a)
        taper(asset,f"Fine dark corner stave {j}",(x,.657,z),(x,.996,z),.013,.013,"lamp-frame",4)
    profile(asset,"Stepped sloping lacquer cap",(0,0,0),
            [(1.003,.184),(1.021,.21),(1.046,.210),(1.082,.154),(1.099,.154),(1.153,.061)],
            "lamp-lacquer")
    profile(asset,"Top knob",(0,0,0),[(1.151,.044),(1.178,.042),(1.193,.034)],"lamp-frame")
    return asset


def paint_mark(source,base):
    if source["id"]!=LAMP:
        return
    for part in source["parts"]:
        if part["role"]!="lamp-paper":
            continue
        for face,chart in zip(part["faces"],part["uvs"],strict=True):
            xyz=np.asarray(part["vertices"])[face,:]
            if np.ptp(xyz[:,1])<.17:continue
            uv=np.asarray(chart)*source["atlasSize"]
            lo=np.maximum(np.floor(uv.min(0)).astype(int),0)
            hi=np.minimum(np.ceil(uv.max(0)).astype(int),source["atlasSize"])
            xx,yy=np.meshgrid(np.arange(lo[0],hi[0])+.5,np.arange(lo[1],hi[1])+.5)
            axis=xyz[0,[0,2]]-xyz[-1,[0,2]]
            norm=np.linalg.norm(axis)
            if norm<.01: axis=xyz[0,[0,2]]-xyz[1,[0,2]];norm=np.linalg.norm(axis)
            u=(xyz[:,[0,2]]-xyz[:,[0,2]].mean(0))@axis/norm
            fit=np.linalg.lstsq(np.column_stack((uv,np.ones(len(uv)))),np.column_stack((u,xyz[:,1])),rcond=None)[0]
            x,y=np.moveaxis(np.stack((xx,yy,np.ones_like(xx)),axis=-1)@fit,-1,0)
            center=np.clip(1-(x/.009)**2-((y-.766)/.025)**2,0,1)
            d=y-.745
            left=np.clip(1-((x+.015+d*.5)/.009)**2-((d-.015)/.018)**2,0,1)
            right=np.clip(1-((x-.015-d*.5)/.009)**2-((d-.015)/.018)**2,0,1)
            tint=np.maximum.reduce([center,left,right])
            strength=np.clip(tint*2.4,0,.70)[:,:,None]
            region=base[lo[1]:hi[1],lo[0]:hi[0]]
            region[:]=np.round(region*(1-strength)+np.array([113,72,50])*strength).astype(np.uint8)


def white(work):
    for asset in (stone(),bonsai(),lotus(),lamp()):
        folder=work/asset.name
        folder.mkdir(parents=True,exist_ok=True)
        # Blockbench's editable mesh faces are triangles or quads. Keep the
        # stone and ceramic caps visible in its viewport as well as Dora.
        editor=Asset(asset.name,asset.size)
        for part in asset.parts:
            faces=[]
            for face in part["faces"]:
                if len(face)<=4:
                    faces.append(face)
                else:
                    faces.extend((face[0],face[j],face[j+1]) for j in range(1,len(face)-1))
            editor.parts.append(dict(part,faces=faces))
        blockbench_white(editor,folder/"white.bbmodel")
        model=surface.Geometry()
        for part in asset.parts:
            edges=Counter((face[i-1],v) for face in part["faces"] for i,v in enumerate(face))
            assert all(n==1 and edges[b,a]==1 for (a,b),n in edges.items()),part["name"]
            for face in part["faces"]:
                model.face([part["vertices"][i] for i in face],"bdb6a9")
        path=work.parent/"white-assets"/PATHS[asset.name]
        path.parent.mkdir(parents=True,exist_ok=True)
        model.export(path)
        source={"id":asset.name,"size":asset.size,"parts":asset.parts,"bakeProfile":PROFILE[asset.name]}
        (folder/"white-mesh.json").write_text(json.dumps(source),encoding="utf-8")


def unwrap(work):
    for name,rel in PATHS.items():
        white=work.parent/"white-assets"/rel
        original=white.read_bytes()
        maps(work,(name,),PATHS,PACK,paint_mark,pack_charts)
        checker=work.parent/"checker-assets"/rel
        checker.parent.mkdir(parents=True,exist_ok=True)
        white.replace(checker);white.write_bytes(original)


if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("stage",choices=("white","maps","finish"))
    parser.add_argument("--work",required=True,type=Path)
    options=parser.parse_args()
    if options.stage=="white":
        white(options.work)
    elif options.stage=="maps":
        unwrap(options.work)
    else:
        for key in PATHS:
            finish(options.work,(key,),PATHS,(384,256,384))
