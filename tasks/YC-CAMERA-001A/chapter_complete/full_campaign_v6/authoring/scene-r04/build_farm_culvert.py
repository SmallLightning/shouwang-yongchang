"""Fit two shallow culvert mouths to the F1 channel where it crosses the later fort wall."""
import argparse
from collections import Counter
import json
from pathlib import Path

from build_props import Asset, finish, maps, np, surface, write_bbmodel
from build_farm_terraces import ORIGIN, solid_strip
from build_road_props import pack_charts
from build_roof_flues import export_white
from install_farm_terraces import compact, textures

KEY="farm-culvert-covered"
ROOT=Path(__file__).resolve().parents[2]
BASE=Path("scene_new/props_r04/farm-terraces.glb")
OPEN=Path("scene_new/props_r04/farm-culvert-open.glb")
COVERED=Path("scene_new/props_r04/farm-culvert-covered.glb")
# Both sections are beyond the measured wall/ditch intersection at X=140.65–145.75.
WEST,EAST=139.95,146.50
surface.MATERIALS.update({
    "culvert-rim":((128,123,107),.92,"stone"),
    "culvert-foot":((112,111,94),.96,"stone"),
    "culvert-cover":((142,137,117),.85,"stone"),
    "culvert-wet":((69,72,56),.94,"stone"),
    "paddy-wrapped-soil":((115,103,70),.97,"stone"),
    "culvert-turf":((111,119,82),.98,"cloth"),
})


def fit():
    layout=json.loads((ROOT/"authoring/map-r02/layout-r02-additions.json").read_bytes())
    points=np.array(next(s["polygon"] for s in layout["surfaces"] if s["id"]=="F1"),dtype=float)
    near,far=points[:5],points[5:][::-1]

    def place(x,v,y):
        low=np.interp(x,near[:,0],near[:,1])
        high=np.interp(x,far[:,0],far[:,1])
        return float(x-ORIGIN[0]),float(y),float(low+(high-low)*v-ORIGIN[2])

    a=Asset(KEY,(EAST-WEST,.18,2))
    contact=[]

    def mouth(x,sign,label):
        def point(u,t,y):return place(x+u*sign,t,y)
        def strip(name,stations,role,write=True):
            sections=[[(point(u,t,y)) for t,y in settings] for u,settings in stations]
            solid_strip(a,label+" "+name,sections,role,contact if write else None)

        def stone(name,u0,u1,t0,t1,y0,y1,role,walk=True):
            verts=[point(u,t,y) for y in (y0,y1) for u,t in ((u0,t0),(u0,t1),(u1,t1),(u1,t0))]
            faces=[(3,2,1,0),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)]
            if sign<0: faces=[face[::-1] for face in faces]
            a.add(label+" "+name,verts,faces,role)
            if walk:
                i,j,k,l=faces[1]
                contact.extend(([verts[i],verts[j],verts[k]],[verts[i],verts[k],verts[l]]))

        for label_side,columns in (("north",(0,.14,.30)),("south",(.70,.86,1))):
            heights=((.011,.123,.032),(.012,.118,.030),(.011,.110,.047),(.009,.080,.064),(.006,.022,.018))
            if label_side=="south":heights=tuple(h[::-1] for h in heights)
            stations=[(u,list(zip(columns,h))) for u,h in zip((0,.13,.27,.50,.78),heights)]
            strip(label_side+" tapered soil shoulder",stations,"paddy-wrapped-soil")

        channel=[]
        solid_strip(a,label+" water gliding under the slab",
            [[point(u,.22,y),point(u,.78,y)] for u,y in ((0,.048),(.19,.048),(.42,.047),(.53,.043))],
            "paddy-drain-water",channel)
        contact.extend([(x,y-.02,z) for x,y,z in face] for face in channel)
        for t0,t1 in ((.107,.31),(.69,.893)):
            stone("low cheek toe",.112,.248,t0,t1,.015,.108,"culvert-foot")
            stone("bearing cheek",.238,.555,t0,t1,.018,.126,"culvert-rim")
        stone("stone sill",.156,.225,.303,.697,.018,.060,"culvert-wet")
        stone("flat slab with open underside",.235,.570,.115,.885,.098,.164,"culvert-cover")
        stone("shaded throat back",.477,.538,.301,.699,.016,.103,"culvert-wet",False)
        strip("low sod over buried throat",
            [(u,[(.03,edge),(.23,top),(.50,top),(.77,top),(.97,edge)])
             for u,edge,top in ((.561,.027,.153),(.680,.024,.092),(.823,.012,.039),(1.02,.004,.004))],
            "culvert-turf")

    mouth(WEST,1,"West inlet")
    mouth(EAST,-1,"East outlet")
    for part in a.parts:
        edges=Counter(tuple(sorted((face[j-1],v))) for face in part["faces"] for j,v in enumerate(face))
        assert set(edges.values())=={2},part["name"]
    return a,contact


def clip(poly,plane,left):
    out=[]
    if len(poly)==0:
        return np.empty((0,12),dtype=np.float32)
    for a,b in zip(poly,np.roll(poly,-1,axis=0)):
        inside_a=a[0]<=plane if left else a[0]>=plane
        inside_b=b[0]<=plane if left else b[0]>=plane
        if inside_a:
            out.append(a)
        if inside_a!=inside_b:
            cut=a+(b-a)*((plane-a[0])/(b[0]-a[0]))
            cut[0]=plane
            for start in (3,8):
                v=cut[start:start+3]
                v/=np.linalg.norm(v)
            cut[11]=a[11]
            out.append(cut)
    return np.asarray(out)


def triangles(poly):
    for j in range(1,len(poly)-1):
        tri=poly[[0,j,j+1]]
        if np.linalg.norm(np.cross(tri[1,:3]-tri[0,:3],tri[2,:3]-tri[0,:3]))>1e-8:
            yield tri


def partition(root,output):
    source=surface.GLB(root/"before-assets"/BASE)
    p,=source.d["meshes"][0]["primitives"]
    keys=("POSITION","NORMAL","TEXCOORD_0","TANGENT")
    widths=(3,3,2,4)
    original={k:source.read(p["attributes"][k]) for k in keys}
    vertices=np.column_stack(tuple(original.values())).reshape(-1,3,12)
    low,high=WEST-ORIGIN[0],EAST-ORIGIN[0]
    tile=(vertices[:,:,6].max(1)<.501)&(vertices[:,:,7].min(1)>.499)
    part=tile&(vertices[:,:,0].max(1)>low)&(vertices[:,:,0].min(1)<high)
    assert 100<part.sum()<460,int(part.sum())
    outside=list(vertices[~part])
    opening=[]
    for row in vertices[part]:
        outside.extend(triangles(clip(row,low,True)))
        outside.extend(triangles(clip(row,high,False)))
        opening.extend(triangles(clip(clip(row,low,False),high,True)))

    def attrs(rows):
        stream=np.concatenate(rows)
        return dict(zip(keys,np.split(stream,np.cumsum(widths)[:-1],axis=1)))

    target=output/BASE
    target.parent.mkdir(parents=True,exist_ok=True)
    data=attrs(outside)
    p["attributes"]={k:source.acc(v,f"VEC{v.shape[1]}") for k,v in data.items()}
    compact(source)
    source.save(target)

    exposed=attrs(opening)
    exposed["TEXCOORD_0"]=exposed["TEXCOORD_0"]*2-(0,1)
    assert exposed["TEXCOORD_0"].min()>-.002 and exposed["TEXCOORD_0"].max()<1.002
    atlas=[]
    p,=source.d["meshes"][0]["primitives"]
    for bitmap in textures(source,p):
        w,h=bitmap.size
        atlas.append(np.asarray(bitmap.crop((0,h//2,w//2,h))))
    dst=output/OPEN
    surface.export(dst,[(exposed,atlas)])
    legacy=surface.GLB(dst)
    material,=legacy.d["materials"]
    material["doubleSided"]=True
    legacy.save(dst)
    stats={"cut_x_H":[WEST,EAST],"untouched_triangles":int((~part).sum()),
           "repartitioned_original_triangles":int(part.sum()),"open_patch_triangles":len(opening),
           "remaining_triangles":len(outside),"atlas_bytes":dst.stat().st_size}
    (root/"partition.json").write_text(json.dumps(stats,indent=2),encoding="utf-8")


def white(work):
    a,contact=fit()
    root=work.parent
    target=root/"white-assets"
    dst=target/COVERED
    dst.parent.mkdir(parents=True,exist_ok=True)
    export_white(a,dst)
    partition(root,target)
    folder=work/KEY;folder.mkdir(parents=True,exist_ok=True)
    write_bbmodel(a,folder/"white.bbmodel")
    (folder/"white-mesh.json").write_text(json.dumps({
        "id":KEY,"size":a.size,"parts":a.parts,"bakeProfile":(.0027,.0014,.021,.009,.023),
    }),encoding="utf-8")
    vertices=np.concatenate([np.asarray(p["vertices"]) for p in a.parts])
    assert vertices[:,1].max()<=.165
    z0,z1=vertices[:,2].min()-.14,vertices[:,2].max()+.14
    rows=["-- Walkable triangles from the two fitted farm culvert mouths.",
          f"return {{cut={{{WEST-ORIGIN[0]:.7f},{EAST-ORIGIN[0]:.7f},{z0:.7f},{z1:.7f}}},faces={{"]
    for face in contact:
        rows.append(" {"+",".join(f"{v:.7f}" for vert in face for v in vert)+"},")
    (target/"FarmCulvertData.lua").write_text("\n".join(rows+["}}",""]),encoding="utf-8")
    (root/"geometry-fit.json").write_text(json.dumps({
        "origin":ORIGIN.tolist(),"cut_x": [WEST,EAST],"maximum_height":float(vertices[:,1].max()),
        "walkable_triangles":len(contact),"covered_bounds_local":[WEST-ORIGIN[0],EAST-ORIGIN[0],z0,z1],
    },indent=2),encoding="utf-8")


def unwrap(work):
    root=work.parent
    base=root/"white-assets"/COVERED
    original=base.read_bytes()
    maps(work,(KEY,),{KEY:COVERED},{KEY:(768,(280,240,205,180,155,126,100,80))},lambda *args:None,pack_charts)
    preview=root/"checker-assets"/COVERED
    preview.parent.mkdir(parents=True,exist_ok=True)
    preview.write_bytes(base.read_bytes())
    base.write_bytes(original)


if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("stage",choices=("white","maps","finish"))
    parser.add_argument("--work",type=Path,required=True)
    args=parser.parse_args()
    if args.stage=="finish":
        finish(args.work,(KEY,),{KEY:COVERED},runtime_sizes=(640,384,384))
    else:
        {"white":white,"maps":unwrap}[args.stage](args.work)
