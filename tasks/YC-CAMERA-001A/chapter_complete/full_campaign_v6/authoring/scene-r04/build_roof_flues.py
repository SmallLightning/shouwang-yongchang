"""Build the two open, roof-fitted flues and their editable sources."""
import argparse
from collections import Counter
import csv
import json
from pathlib import Path

from PIL import Image

from build_props import Asset, finish, maps, np, surface, write_bbmodel
from build_road_props import pack_charts


SITES={"market":"market-row-01", "smith":"smith-main"}
KEYS=tuple(site+"-roof-flue" for site in SITES)
PATHS={key:f"scene_new/props_r04/{key}.glb" for key in KEYS}
SETTINGS={key:(1024,(230,210,190,172,150,132,115,98)) for key in KEYS}
END_WALLS=(("market-row-01_left",-1),("market-row-03_right",1))
surface.MATERIALS.update({
    "flue-mortar":((91,86,77),.97,"stone"),
    "flue-clay":((130,117,102),.921,"stone"),
    "flue-clay-ash":((115,113,105),.935,"stone"),
    "flue-clay-warm":((140,119,103),.92,"stone"),
    "flue-dark-ember":((80,77,70),.96,"stone"),
    "flue-soot":((55,53,49),.96,"stone"),
    "flue-coping":((132,130,118),.91,"stone"),
    "flue-glazed-tile":((65,83,88),.86,"tile"),
})


def local_roof(path, origin):
    model=surface.GLB(path)
    prim,=model.d["meshes"][0]["primitives"]
    vertices=model.read(prim["attributes"]["POSITION"])-origin
    return vertices[model.read(prim["indices"]).reshape(-1,3)]


def height_at(triangles, x, z):
    lower=triangles.min(1)
    upper=triangles.max(1)
    eligible=(x>=lower[:,0]-1e-5)&(x<=upper[:,0]+1e-5)&(z>=lower[:,2]-1e-5)&(z<=upper[:,2]+1e-5)
    top=[]
    for t in triangles[eligible]:
        uv=t[1:,[0,2]]-t[0,[0,2]]
        if abs(np.linalg.det(uv))<1e-8:
            continue
        f=(np.array([x,z])-t[0,[0,2]])@np.linalg.inv(uv)
        if min(f)>=-1e-5 and sum(f)<=1.00001:
            top.append(float(t[0,1]+f@(t[1:,1]-t[0,1])))
    if not top:
        raise ValueError(f"Roof aperture area outside tiled mesh at {x:.3f}, {z:.3f}")
    return max(top)


def ring(x,z):
    return ((-x,-z),(-x,z),(x,z),(x,-z))


def tube(asset,name,outer,inner,bottom,top,role):
    corners=(ring(*outer),ring(*inner))
    vertices=[]
    for f in (bottom,top):
        vertices.extend((x,f(x,z),z) for shape in corners for x,z in shape)
    faces=[]
    for i in range(4):
        j=(i+1)%4
        faces.extend(((i,j,j+8,i+8),(j+4,i+4,i+12,j+12),
                      (i+8,j+8,j+12,i+12),(j,i,i+4,j+4)))
    asset.add(name,vertices,faces,role)


def brick_courses(asset,base,cap,salt):
    height=cap-base
    courses=max(4,round(height/.083))
    h=height/courses
    colors=("flue-clay","flue-clay-ash","flue-clay","flue-clay-warm")
    for row in range(courses):
        top=row>=courses-2
        y=base+(row+.5)*h
        for direction in range(4):
            face_z=direction%2==0
            sign=-1 if direction<2 else 1
            span=.185 if face_z else .145
            edges=(-span,-.067,.066,span) if row%2 else (-span,-.105,.019,.127,span)
            for i,(lo,hi) in enumerate(zip(edges,edges[1:])):
                cross=(lo+hi)/2
                raised=.002*((row+2*direction+i*3)%4)
                depth=.027
                role=("flue-dark-ember" if (row+i)%3 else "flue-clay-ash") if top else colors[(row*13+i*7+direction+salt)%4]
                label=f"Worked clay course {row+1} face {direction+1} brick {i+1}"
                if face_z:
                    asset.box(label,(cross,y,sign*(.159+raised)),(hi-lo-.004,h-.006,depth),role)
                else:
                    asset.box(label,(sign*(.179+raised),y,cross),(depth,h-.006,hi-lo-.004),role)


def build(key,roof,path,origin,top,salt):
    geometry=local_roof(path,origin)
    positions=[(x,z) for x in (-.27,0,.27) for z in (-.24,0,.24)]
    levels=[height_at(geometry,x,z) for x,z in positions]
    ax,az,by=np.linalg.lstsq(np.array([[x,z,1] for x,z in positions]),levels,rcond=None)[0]
    offsets=[y-(ax*x+az*z+by) for (x,z),y in zip(positions,levels)]
    def plane(x,z):
        return float(ax*x+az*z+by)
    low=float(min(-.025,min(levels)-.045))
    upper=top-.071
    asset=Asset(key,(.58,top-low,.51))
    tube(asset,"Masonry liner with open shaft",(.174,.153),(.094,.073),
         lambda x,z:low, lambda x,z:upper+.006,"flue-mortar")
    tube(asset,"Soot-dark inner throat",(.108,.088),(.090,.070),
         lambda x,z:upper-.285,lambda x,z:upper+.010,"flue-soot")
    tube(asset,"Keyed coping around the open outlet",(.217,.185),(.095,.076),
         lambda x,z:upper,lambda x,z:top,"flue-coping")
    tubes_base=max(low,plane(0,0)+.017)-.046
    brick_courses(asset,tubes_base,upper,salt)
    # The weather collar crosses actual tile crests. Its underside has a deeper
    # skirt where the tile channel dips, while the shaft continues into the roof.
    gap=max(offsets)+.016
    reach=gap-min(offsets)+.023
    tube(asset,"Sloped fired-clay weather collar",(.270,.240),(.159,.138),
         lambda x,z:plane(x,z)+gap-reach,
         lambda x,z:plane(x,z)+gap,"flue-glazed-tile")
    for part in asset.parts:
        edges=Counter(tuple(sorted((face[i-1],v)))
                      for face in part["faces"] for i,v in enumerate(face))
        assert set(edges.values())=={2},part["name"]
    result={"roof":roof,"original_origin_local":origin.tolist(),"mouth_local":[0,top,0],
            "roof_samples_local":levels,"base_local":low,"slope_x_z":[float(ax),float(az)],
            "flashing_top_clearance_H":float(gap-max(offsets)),
            "flashing_bottom_overlap_H":float(reach-gap+min(offsets)),
            "aperture_H":[.190,.152],"parts":len(asset.parts)}
    return asset,result


def clip(poly,axis,limit,sign):
    if not len(poly):
        return np.empty((0,poly.shape[1]))
    kept=[]
    for p,q in zip(poly,np.roll(poly,-1,axis=0)):
        a,b=(p[axis]-limit)*sign,(q[axis]-limit)*sign
        if a>=0:
            kept.append(p)
        if a*b<0:
            kept.append(p+(q-p)*(a/(a-b)))
    return np.asarray(kept).reshape(-1,poly.shape[1])


def roof_aperture(source,target,origin):
    model=surface.GLB(source)
    part,=model.d["meshes"][0]["primitives"]
    keys=["POSITION",*(key for key in part["attributes"] if key!="POSITION")]
    column=[model.read(part["attributes"][key]) for key in keys]
    shapes=[a.shape[1] for a in column]
    values=np.concatenate(column,axis=1)
    indices=model.read(part["indices"]).reshape(-1,3)
    x,_,z=origin
    planes=((0,x-.123,1),(0,x+.123,-1),(2,z-.108,1),(2,z+.108,-1))
    parts=[]
    remapped=[]
    appended=len(values)
    cut_count=0
    for tri in indices:
        poly=values[tri]
        outside=[]
        for axis,limit,sign in planes:
            outside.append(clip(poly,axis,limit,-sign))
            poly=clip(poly,axis,limit,sign)
            if not len(poly):
                break
        if len(poly)<3:
            remapped.append(tri)
            continue
        cut_count+=1
        for p in outside:
            for j in range(1,len(p)-1):
                t=p[[0,j,j+1]]
                delta=t[1:,:3]-t[0,:3]
                if np.linalg.norm(np.cross(*delta))<1e-9:
                    continue
                remapped.append([appended,appended+1,appended+2])
                parts.extend(t)
                appended+=3
    assert cut_count>0 and parts
    values=np.concatenate((values,parts),axis=0)
    triangles=np.asarray(remapped)
    assert np.array_equal(values[triangles,:3].reshape(-1,3).min(0),column[0].min(0))
    assert np.array_equal(values[triangles,:3].reshape(-1,3).max(0),column[0].max(0))
    for key,start,width in zip(keys,np.cumsum([0,*shapes[:-1]]),shapes):
        attr=values[:,start:start+width].copy()
        if key in ("NORMAL","TANGENT"):
            directions=attr[len(column[0]):,:3]
            directions/=np.linalg.norm(directions,axis=1,keepdims=True)
            if key=="TANGENT":
                attr[len(column[0]):,3]=np.where(attr[len(column[0]):,3]>=0,1,-1)
        part["attributes"][key]=model.acc(attr,f"VEC{width}")
    part["indices"]=model.acc(triangles,"SCALAR",5125)
    target.parent.mkdir(parents=True,exist_ok=True)
    model.save(target)
    outcome=local_roof(target,origin)
    for a in (-.08,0,.08):
        for b in (-.06,0,.06):
            try:
                height_at(outcome,a,b)
            except ValueError:
                continue
            raise ValueError(f"Tile still covers the aperture at {a},{b}")
    return {"affected_original_faces":cut_count,"original_faces":len(indices),
            "output_faces":len(triangles),"open_aperture_probes":9}


def fit_gable_lip(source,target,side):
    model=surface.GLB(source)
    part,=model.d["meshes"][0]["primitives"]
    position=part["attributes"]["POSITION"]
    vertices=model.read(position)
    high=vertices[:,1].max()
    edge=np.isclose(vertices[:,1],high)&np.isclose(vertices[:,0]*side,1.725)
    assert edge.any()
    original=vertices.copy()
    # Narrow only the top plaster return. The outer wall fit and collision
    # footprint are still set by the original vertical face at the ground.
    vertices[edge,0]=1.702*side
    assert np.array_equal(vertices.min(0),original.min(0))
    assert np.array_equal(vertices.max(0),original.max(0))
    part["attributes"]["POSITION"]=model.acc(vertices,"VEC3")
    model.save(target)
    return {"vertices":int(edge.sum()),"outer_top_before_H":1.725,"outer_top_after_H":1.702,
            "gable_tile_edge_H":1.709,"preserved_model_aabb":True}


def export_white(asset,path):
    points=[]
    normals=[]
    for part in asset.parts:
        vertices=np.array(part["vertices"])
        for face in part["faces"]:
            for j in range(1,len(face)-1):
                v=vertices[[face[0],face[j],face[j+1]]]
                normal=np.cross(v[1]-v[0],v[2]-v[0])
                normal/=np.linalg.norm(normal)
                points.extend(v)
                normals.extend([normal]*3)
    model=surface.GLB()
    model.d["nodes"]=[{"mesh":0,"name":asset.name}]
    model.d["materials"]=[{"pbrMetallicRoughness":{
        "baseColorFactor":[.70,.67,.61,1],"metallicFactor":0,"roughnessFactor":.9}}]
    attrs={key:model.acc(values,"VEC3") for key,values in (("POSITION",points),("NORMAL",normals))}
    model.d["meshes"]=[{"primitives":[{"attributes":attrs,"material":0}]}]
    model.save(path)


def white(work):
    path=work.parent/"flue-before"/"flues.tsv"
    with path.open(encoding="utf-8-sig",newline="") as handle:
        rows={row["site"]:row for row in csv.DictReader(handle,delimiter="\t")}
    report={}
    for salt,((site,roof),key) in enumerate(zip(SITES.items(),KEYS)):
        row=rows[site]
        origin=np.array([float(row[f"local_{axis}"]) for axis in "xyz"])
        roof_path=Path("models")/(roof+"_roof.glb")
        source=work.parent/"before-assets"/roof_path
        asset,description=build(key,roof,source,origin,float(row["scale_y"]),salt)
        folder=work/key
        folder.mkdir(parents=True,exist_ok=True)
        preview=work.parent/"white-assets"/PATHS[key]
        preview.parent.mkdir(parents=True,exist_ok=True)
        export_white(asset,preview)
        write_bbmodel(asset,folder/"white.bbmodel")
        (folder/"white-mesh.json").write_text(json.dumps({
            "id":key,"size":asset.size,"parts":asset.parts,
            "bakeProfile":(.004,.001,.026,.016,.036)
        }),encoding="utf-8")
        target=work.parent/"white-assets"/roof_path
        description["roof_through_cut"]=roof_aperture(source,target,origin)
        report[site]=description
    report["market_end_wall_lips"]={}
    for name,side in END_WALLS:
        relative=Path("models")/(name+".glb")
        result=fit_gable_lip(work.parent/"before-assets"/relative,
                            work.parent/"white-assets"/relative,side)
        report["market_end_wall_lips"][name]=result
    (work.parent/"flue-fit.json").write_text(json.dumps(report,indent=2),encoding="utf-8")


def unwrap(work):
    root=work.parent
    neutral={path:(root/"white-assets"/path).read_bytes() for path in PATHS.values()}
    maps(work,KEYS,PATHS,SETTINGS,lambda source,pixels: None,pack_charts)
    for path,original in neutral.items():
        checker=root/"checker-assets"/path
        checker.parent.mkdir(parents=True,exist_ok=True)
        preview=root/"white-assets"/path
        checker.write_bytes(preview.read_bytes())
        preview.write_bytes(original)


def export_finished(work):
    finish(work,KEYS,PATHS)
    for key in KEYS:
        folder=work/key
        model=json.loads((folder/"mesh.json").read_text(encoding="utf-8"))
        with Image.open(folder/"basecolor.png") as bitmap:
            color=np.asarray(bitmap.convert("RGB").resize((768,768),Image.Resampling.LANCZOS))
        with Image.open(folder/"orm.png") as bitmap:
            orm=np.asarray(bitmap.convert("RGB").resize((512,512),Image.Resampling.BOX))
        with Image.open(folder/"normal.png") as bitmap:
            normal=np.array(bitmap.convert("RGB").resize((512,512),Image.Resampling.LANCZOS),
                            dtype=np.float32)/127.5-1
        normal/=np.maximum(np.linalg.norm(normal,axis=2,keepdims=True),1e-6)
        pixels=np.rint(np.clip((normal*.5+.5)*255,0,255)).astype("uint8")
        output=work.parent/"candidate-assets"/PATHS[key]
        surface.export(output,[(surface.attributes(surface.prop_faces(model)),(color,orm,pixels))])


if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("stage",choices=("white","maps","finish"))
    parser.add_argument("--work",type=Path,required=True)
    args=parser.parse_args()
    if args.stage=="white":
        white(args.work)
    elif args.stage=="maps":
        unwrap(args.work)
    else:
        export_finished(args.work)
