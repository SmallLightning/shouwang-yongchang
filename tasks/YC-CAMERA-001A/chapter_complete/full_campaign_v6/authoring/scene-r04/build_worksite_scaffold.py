"""Build the construction scaffold on the existing six-post mount."""
import argparse
from collections import Counter
import json
from pathlib import Path

from build_props import Asset, beam_between, finish, maps, np, surface, write_bbmodel
from build_road_props import pack_charts
from build_roof_flues import export_white

KEY = "worksite-scaffold"
MODEL = Path("scene_new/props_r04/worksite-scaffold.glb")
OLD = "scene_new/70-worksite-scaffold-color.glb"
POST_X = (-1.65, 0, 1.65)
POST_Z = (-.70, .70)
DECK_TOP = 1.443
surface.MATERIALS.update({
    "scaffold-oak": ((120, 88, 59), .88, "wood"),
    "scaffold-pine": ((142, 107, 71), .86, "wood"),
    "scaffold-endgrain": ((163, 129, 86), .89, "wood"),
    "scaffold-rope": ((163, 133, 87), .95, "cloth"),
    "scaffold-stone": ((117, 116, 108), .96, "stone"),
    "scaffold-iron": ((74, 66, 55), .83, "stone"),
})


def ring(x, z, width, depth, cut, y):
    a, b = width / 2, depth / 2
    return [(x + u, y, z + v) for u, v in (
        (-a+cut,-b), (-a,-b+cut), (-a,b-cut), (-a+cut,b),
        (a-cut,b), (a,b-cut), (a,-b+cut), (a-cut,-b),
    )]


def footing(asset, name, x, z, w, d, h):
    vertices = []
    for inset, y in ((.008, 0), (0, .025), (.014, h)):
        vertices.extend(ring(x,z,w-inset*2,d-inset*2,.032,y))
    faces = [tuple(range(7,-1,-1)),tuple(range(16,24))]
    for layer in (0,8):
        faces.extend((layer+i,layer+(i+1)%8,layer+(i+1)%8+8,layer+i+8) for i in range(8))
    asset.add(name,vertices,faces,"scaffold-stone")


def lash(asset, x, y, z, width, depth):
    for offset in (-.017, 0, .017):
        vertices = []
        for level in (y+offset-.006, y+offset+.006):
            vertices.extend(ring(x,z,width,depth,.017,level))
        faces=[tuple(range(7,-1,-1)),tuple(range(8,16))]
        faces.extend((i,(i+1)%8,(i+1)%8+8,i+8) for i in range(8))
        asset.add("Hemp joint wrap",vertices,faces,"scaffold-rope")


def build():
    asset = Asset(KEY,(3.52,2.08,1.64))
    boxes = []

    def timber(name, center, size, role, solid=True):
        asset.box(name,center,size,role)
        if solid:
            boxes.append((*center,*size))

    for x in POST_X:
        for z in POST_Z:
            footing(asset,"Chiselled post base",x,z,.192,.226,.102)
            boxes.append((x,.051,z,.192,.102,.226))
            timber("Post seated in stone",(x,1.071,z),(.114,1.958,.114),"scaffold-oak")
            timber("Worn end grain",(x,2.059,z),(.105,.042,.105),"scaffold-endgrain",False)
            for y in (.280,1.246,1.749,1.979):
                lash(asset,x,y,z,.149,.162)
            timber("Pinned deck bearer",(x,1.242,z+(.067 if z>0 else -.067)),(.031,.035,.024),"scaffold-iron",False)

        timber("Lower transverse tie",(x,.280,0),(.085,.087,1.46),"scaffold-oak")
        if x!=POST_X[-1]:
            timber("Deck joist",(x,1.328,0),(.114,.112,1.45),"scaffold-oak")
        else:
            for z in (-.506,.506):
                timber("Split joist beside ladder", (x,1.328,z),(.114,.112,.405),"scaffold-oak")
            timber("Sill under ladder landing",(1.394,1.328,0),(.104,.112,1.41),"scaffold-oak")

    for z in POST_Z:
        timber("Long deck bearer",(0,1.275,z*.94),(3.48,.150,.104),"scaffold-oak")
        for y in (1.749,1.979):
            timber("Continuous rail",(0,y,z),(3.42,.067,.065),"scaffold-pine")
        sign = 1 if z > 0 else -1
        a,b=(-1.650,.155 if sign>0 else 1.329,z),(1.650,1.329 if sign>0 else .155,z)
        beam_between(asset,"Full bay diagonal",a,b,.081,.076,"scaffold-pine")
        grade=(b[1]-a[1])/(b[0]-a[0])
        boxes.append((0,(a[1]+b[1])/2,z,3.30,.081*np.sqrt(1+grade*grade),.076,0,grade))

    for y in (1.749,1.979):
        timber("Closed far-end rail",(-1.65,y,0),(.062,.067,1.39),"scaffold-pine")
    for i in range(11):
        x=-1.604+i*.292
        timber("Fitted deck board",(x,DECK_TOP-.039,0),(.289,.078,1.365),
               "scaffold-pine" if i%4!=2 else "scaffold-endgrain",False)
    boxes.append((-.144,DECK_TOP-.039,0,3.209,.078,1.365))
    for z in (-.519,.519):
        timber("Cut board beside ladder",(1.608,DECK_TOP-.039,z),(.289,.078,.327),"scaffold-pine")

    for z in (-.28,.28):
        footing(asset,"Ladder foot stone",1.65,z,.195,.152,.061)
        boxes.append((1.65,.0305,z,.195,.061,.152))
        beam_between(asset,"Ladder stringer",(1.659,.053,z),(1.464,1.475,z),.081,.075,"scaffold-oak")
    for y in (.238,.489,.740,.991,1.242):
        x=1.659+(y-.053)*(1.464-1.659)/(1.475-.053)
        timber("Tenoned ladder rung",(x,y,0),(.061,.058,.594),"scaffold-endgrain")
    boxes.append((1.556,.74,0,.274,1.386,.632))
    for part in asset.parts:
        edges=Counter(tuple(sorted((face[i-1],v))) for face in part["faces"] for i,v in enumerate(face))
        assert set(edges.values())=={2},part["name"]
    return asset,boxes


def white(work):
    root=work.parent
    stage=root/"white-assets"
    folder=work/KEY
    folder.mkdir(parents=True,exist_ok=True)
    path=stage/MODEL
    path.parent.mkdir(parents=True,exist_ok=True)
    asset,boxes=build()
    (folder/"white-mesh.json").write_text(json.dumps({
        "id":KEY,"size":asset.size,"parts":asset.parts,"bakeProfile":(.0036,.0015,.024,.014,.029),
    }),encoding="utf-8")
    write_bbmodel(asset,folder/"white.bbmodel")
    export_white(asset,path)
    def fmt(row): return " {"+",".join(f"{v:.7f}" for v in row)+"},"
    (stage/"WorksiteScaffoldCollision.lua").write_text(
        "-- Measured solid parts in the existing scaffold model coordinates.\nreturn {\n"+
        "\n".join(map(fmt,boxes))+"\n}\n",encoding="utf-8")
    before=root/"before-assets"
    for name in ("V6SceneData.lua","SceneCollision.lua"):
        original=(before/name).read_bytes()
        content=original.replace(b"\r\n",b"\n")
        if name=="V6SceneData.lua":
            assert content.count(OLD.encode())==1
            content=content.replace(OLD.encode(),MODEL.as_posix().encode())
        else:
            old=b'["worksite-scaffold"]={{0,1.407,0,3.50,.074,1.36}},'
            assert content.count(old)==1
            content=content.replace(old,b'["worksite-scaffold"]=require("WorksiteScaffoldCollision"),')
            start=content.index(b'for _,x in ipairs({-1.65,0,1.65})')
            end=content.index(b'for _,x in ipairs({-1.5,1.5})',start)
            assert content[start:end].count(b'parts["worksite-scaffold"]')==1
            content=content[:start]+content[end:]
        if b"\r\n" in original:
            content=content.replace(b"\n",b"\r\n")
        (stage/name).write_bytes(content)
    vertices=np.concatenate([np.asarray(v["vertices"]) for v in asset.parts])
    assert abs(vertices[:,1].min())<1e-9 and vertices[:,1].max()<=2.081
    (root/"geometry-fit.json").write_text(json.dumps({
        "mount":[36.2,0,90.8],"scale":.92,"yaw":0,"base_count":8,"deck_top_local":DECK_TOP,
        "bounds":[vertices.min(0).tolist(),vertices.max(0).tolist()],"solid_components":len(boxes),
    },indent=2),encoding="utf-8")


def uv(work):
    base=work.parent/"white-assets"/MODEL
    neutral=base.read_bytes()
    paths={KEY:MODEL}
    maps(work,(KEY,),paths,{KEY:(1024,(160,144,132,116,100,88,70))},lambda *args:None,pack_charts)
    checker=work.parent/"checker-assets"/MODEL
    checker.parent.mkdir(parents=True,exist_ok=True)
    checker.write_bytes(base.read_bytes())
    base.write_bytes(neutral)


if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("stage",choices=("white","maps","finish"))
    parser.add_argument("--work",type=Path,required=True)
    args=parser.parse_args()
    if args.stage=="finish":
        finish(args.work,(KEY,),{KEY:MODEL},runtime_sizes=(768,512,512))
    else:
        {"white":white,"maps":uv}[args.stage](args.work)
