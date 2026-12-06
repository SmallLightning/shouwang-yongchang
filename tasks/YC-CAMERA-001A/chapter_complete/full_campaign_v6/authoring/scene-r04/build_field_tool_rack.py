"""Build the field tool rack and fit three village props in the shared layout batch."""
import argparse
import base64
import io
import json
import math
from pathlib import Path

import numpy as np
from PIL import Image

from build_back_alley_canopy import BATCH, MAP, COLLISION, PLAN, image_view, replace_image
from build_props import Asset, GAME, beam_between, finish, maps, surface, write_bbmodel
from build_road_props import cord, join_rings, pack_charts, solid, spin
from build_market_stall_frames import ring
from build_layout import lua


KEY="F-FRAME"
PATH=Path("scene_new/layout_r02/F-FRAME.glb")
SHIFTS={
    "C-SHED":(2,(85.5,0,29.52),(85.5,.018,29.52),0),
    "E-BENCH":(5,(100.55,0,87.5),(100.64,.018,87.38),10),
    KEY:(6,(150.4,0,102.65),(150.4,.034,102.65),6),
}
surface.MATERIALS.update({
    "field-stone":((123,124,115),.94,"stone"),
    "field-oak":((119,87,60),.88,"wood"),
    "field-wet-oak":((91,71,52),.91,"wood"),
    "field-wear":((151,114,80),.83,"wood"),
    "field-bamboo":((167,137,91),.91,"wood"),
    "field-rope":((159,132,87),.94,"cloth"),
    "field-basket":((153,119,77),.94,"cloth"),
    "field-iron":((97,96,90),.74,"stone"),
    "field-iron-edge":((116,115,105),.70,"stone"),
})


def bent(asset,name,positions,radius,role,sides=6,closed=False):
    points=np.asarray(positions,dtype=float)
    rings=[]
    for i,center in enumerate(points):
        if closed:
            fore,aft=points[(i+1)%len(points)],points[i-1]
        else:
            fore,aft=points[min(i+1,len(points)-1)],points[max(0,i-1)]
        axis=surface.unit(fore-aft)
        ref=np.array((1,0,0) if abs(axis[0])<.86 else (0,0,1))
        u=surface.unit(np.cross(axis,ref));v=np.cross(axis,u)
        rings.append([center+radius*(math.cos(t)*u+math.sin(t)*v)
                      for t in (j*math.tau/sides for j in range(sides))])
    join_rings(asset,name,rings,role,closed=closed)


def blade(asset,x):
    angles=((-1,.438),(-.82,.505),(-.30,.536),(0,.558),(.30,.536),(.82,.505),(1,.438),(.60,.428),(-.60,.428))
    loops=[[(x+u*.084*d,y,.063+z) for u,y in angles]
           for z,d in ((-.009,.91),(.009,1))]
    join_rings(asset,"Parked hoe blade",loops,"field-iron")
    points=[(x+u*.084,y,.074) for u,y in ((-.89,.439),(-.60,.434),(.60,.434),(.89,.439))]
    bent(asset,"Worn blade lip",points,.004,"field-iron-edge")


def scoop(asset):
    heights=(.393,.429,.482,.541,.595,.638,.670,.692)
    widths=(.155,.155,.150,.140,.119,.094,.061,.022)
    n=8
    def point(i,j):
        t=j/(n-1)*2-1
        return (-.03+t*widths[i], heights[i], .105-.035*t*t+.019*(i/7)**2)
    grid=[point(i,j) for i in range(len(heights)) for j in range(n)]
    size=len(grid)
    vertices=grid+[(x,y,z-.012) for x,y,z in grid]
    faces=[]
    for i in range(len(heights)-1):
        for j in range(n-1):
            k=i*n+j;face=(k,k+1,k+1+n,k+n)
            faces.extend((face,tuple(a+size for a in reversed(face))))
    border=(list(range(n))+[i*n+n-1 for i in range(1,len(heights))]+
            [(len(heights)-1)*n+j for j in range(n-2,-1,-1)]+[i*n for i in range(len(heights)-2,0,-1)])
    faces.extend((a,b,b+size,a+size) for a,b in zip(border,border[1:]+border[:1]))
    solid(asset,"Shallow woven bamboo scoop",vertices,faces,"field-basket")
    for j in (0,7):
        bent(asset,f"Bent scoop rim {j}",[point(i,j) for i in range(len(heights))],.012,"field-bamboo")
    bent(asset,"Wrapped leading lip",[point(0,j) for j in range(n)],.011,"field-bamboo")
    for i in (1,3,5):
        samples=[(x,y,z+.005) for x,y,z in (point(i,j) for j in range(n))]
        bent(asset,f"Bamboo transverse strand {i}",samples,.0039,"field-bamboo",5)
    cord(asset,"Scoop palm grip",(-.03,.685,.124),(-.03,.858,.058),.017,.012,"field-bamboo")
    for i in range(3):
        y=.711+i*.014
        cord(asset,f"Scoop grip whipping {i}",(-.03,y,.11-i*.006),(-.03,y+.009,.108-i*.006),
             .021,.021,"field-rope")


def model():
    a=Asset(KEY,(1.30,1.0,.42))
    for side in (-1,1):
        x=side*.52
        for fore in (-1,1):
            z=.134*fore
            join_rings(a,f"Squared stone bearing {side:+}/{fore:+}",
                       [ring(x,z,y,w,d,.012) for y,w,d in
                        ((0,.118,.119),(.017,.137,.132),(.055,.122,.124),(.065,.112,.116))],"field-stone")
            beam_between(a,f"Runner brace {side:+}/{fore:+}",(x,.132,z),(x,.30,fore*.019),
                         .049,.045,"field-oak")
        a.box(f"Tenoned runner {side:+}",(x,.097,0),(.122,.078,.42),"field-wet-oak")
        join_rings(a,f"Rough squared upright {side:+}",
                   [ring(x,0,y,w,.091,.007) for y,w in ((.121,.094),(.147,.101),(.77,.092),(.981,.097),(1,.087))],
                   "field-oak")
        for y in (.345,.927):
            a.box(f"Visible mortise peg {side:+}/{y}",(x,y,.051),(.024,.038,.022),"field-wear")
    a.box("Pegged top rail",(0,.923,0),(1.30,.079,.083),"field-oak")
    a.box("Swing keeper rail",(0,.342,-.026),(1.153,.087,.065),"field-wet-oak")
    for i,x in enumerate((-.372,-.032,.165,.366)):
        bent(a,f"Irregular wooden tool rest {i+1}",[(x,.954,-.039),(x,.909,-.022),(x,.873,.027),
            (x,.864,.067),(x,.886,.093),(x,.95,.097)],.020,"field-wear")
    cord(a,"Hoe ash handle",(-.372,.530,.062),(-.372,.863,.065),.013,.014,"field-wear")
    for i in range(3):
        y=.547+i*.015
        cord(a,f"Hoe ferrule tie {i}",(-.372,y,.062),(-.372,y+.009,.062),.018,.018,"field-rope")
    blade(a,-.372)
    scoop(a)
    spin(a,"Planted wooden seeding dibble",(.366,.383,.059),
         [(0,.008,.008),(.056,.013,.014),(.334,.023,.022),(.430,.023,.022),(.458,.018,.017)],"field-oak",8)
    cord(a,"Dibble grip crosspiece",(.306,.792,.058),(.427,.792,.058),.023,.022,"field-wear",8)
    bent(a,"Dibble hanging loop on the hook",[(.352,.814,.076),(.350,.851,.073),
         (.353,.889,.077),(.366,.904,.079),(.379,.890,.077),(.383,.849,.073),
         (.381,.814,.076)],.006,"field-rope")
    for i in range(3):
        x=.34+.016*i
        a.box(f"Turned binding on repaired runner {i}",(x+.156,.103,-.14),(.013,.087,.020),"field-rope")
    return a


def white(work):
    a=model()
    p=work/KEY
    p.mkdir(parents=True,exist_ok=True)
    f=p/"white.bbmodel"
    write_bbmodel(a,f)
    document=json.loads(f.read_text(encoding="utf8"))
    buf=io.BytesIO();Image.new("RGB",(16,16),(213,209,201)).save(buf,"PNG")
    document["textures"]=[{"name":"Clay","id":"0","uuid":"2d944ade-c35f-50ef-9812-63b35a7685f6",
        "width":16,"height":16,"uv_width":16,"uv_height":16,"mode":"bitmap","saved":True,
        "source":"data:image/png;base64,"+base64.b64encode(buf.getvalue()).decode("ascii")}]
    for el in document["elements"]:
        for face in el["faces"].values(): face["texture"]=0
    f.write_text(json.dumps(document,ensure_ascii=False),encoding="utf8")
    (p/"white-mesh.json").write_text(json.dumps({"id":KEY,"parts":a.parts,"size":a.size,
        "bakeProfile":(.0035,.00085,.015,.007,.016)},ensure_ascii=False),encoding="utf8")


def paint(work):
    (work.parent/"white-assets"/PATH).parent.mkdir(parents=True,exist_ok=True)
    surface.PAD=2
    maps(work,(KEY,),{KEY:PATH.as_posix()},settings={KEY:(512,(160,146,132,118,104,92,80,68,56,45,36,29,23))},
         details=lambda *_:None,packer=pack_charts)


def collisions(key):
    if key==KEY:
        result=[[x,.06,0,.133,.12,.42] for x in (-.52,.52)]
        result += [[x,.55,0,.102,.90,.093] for x in (-.52,.52)]
        result += [[0,.342,-.026,1.153,.087,.065],[0,.923,0,1.30,.079,.083],
                   [-.372,.648,.064,.152,.433,.063],[-.03,.604,.083,.302,.424,.072],
                   [.366,.616,.055,.122,.466,.062]]
    elif key=="C-SHED":
        result=[[x,.052,z,.115,.104,.115] for x in (-2.015,2.015) for z in (-1.07,1.07)]
        result += [[x,.949,z,.091,1.720,.091] for x in (-2.015,2.015) for z in (-1.07,1.07)]
        result.append([0,2.177,0,4.25,.046,.108])
        for sign in (-1,1):
            for (z,y),(end,high) in zip(((0,2.182),(.5568,1.984)),((.5568,1.984),(1.16,1.828))):
                result.append([0,(y+high)/2-.030,sign*(z+end)/2,end-z+.004,.065,4.25,-90,
                               sign*(high-y)/(end-z)])
    else:
        result=[[x,.1978,0,.098,.3956,.3456] for x in (-.7,.7)]
        result += [[0,.433,0,1.75,.054,.475],[0,.1978,0,1.3825,.064,.12]]
    return [[round(v,7) for v in b] for b in result]


def rotation(angle):
    c,s=math.cos(math.radians(angle)),math.sin(math.radians(angle))
    return np.array(((c,0,-s),(0,1,0),(s,0,c)))


def surface_check(terrain):
    t=terrain.reshape(-1,3,3)
    orig=t[:,0]
    u,v=t[:,1]-orig,t[:,2]-orig
    det=u[:,0]*v[:,2]-u[:,2]*v[:,0]
    keep=np.abs(det)>1.e-9
    orig,u,v,det=orig[keep],u[keep],v[keep],det[keep]
    dimensions={
        KEY:([(-.52,-.134),(-.52,.134),(.52,-.134),(.52,.134)],.059,.0595),
        "C-SHED":([(x,z) for x in (-2.015,2.015) for z in (-1.07,1.07)],.0575,.0575),
        "E-BENCH":([(-.7,0),(.7,0)],.049,.1728)
    }
    result={}
    for key,(_,_,pos,yaw) in SHIFTS.items():
        coords,w,d=dimensions[key]
        count=0
        for ul,vl in coords:
            for dx in np.linspace(-w,w,9):
                for dz in np.linspace(-d,d,9):
                    x,y,z=np.array((ul+dx,0,vl+dz))@rotation(yaw)+pos
                    a=((x-orig[:,0])*v[:,2]-(z-orig[:,2])*v[:,0])/det
                    b=(u[:,0]*(z-orig[:,2])-u[:,2]*(x-orig[:,0]))/det
                    inside=(a>=-1.e-6)&(b>=-1.e-6)&(a+b<=1+1.e-6)
                    height=(orig[:,1]+a*u[:,1]+b*v[:,1])[inside]
                    assert len(height) and abs(max(height)-y)<1.e-6,(key,x,z,y,height)
                    count+=1
        result[key]={"sampled_feet_points":count,"contact_H":pos[1]}
    return result


def replace_accessor(model,index,data):
    a=model.d["accessors"][index]
    bv=model.d["bufferViews"][a["bufferView"]]
    assert not bv.get("byteStride") and not a.get("byteOffset")
    packed=np.ascontiguousarray(data.astype("<f4"))
    replace_image(model,bv,packed.tobytes())
    a.update(count=len(packed),min=packed.min(0).tolist(),max=packed.max(0).tolist())


def assemble(work,baseline,candidate,*,asset_id=KEY,placements=SHIFTS,
             measure=surface_check,revision="yongchangFieldToolRack"):
    asset_path=Path("scene_new/layout_r02")/(asset_id+".glb")
    src=work.parent/"candidate-assets"/asset_path
    part=surface.GLB(src)
    model=surface.GLB(baseline/BATCH)
    reference=surface.GLB(baseline/BATCH)
    floor, props=model.d["meshes"][0]["primitives"]
    orig={k:model.read(i) for k,i in props["attributes"].items()}
    uv=orig["TEXCOORD_0"]
    selected={}
    metrics=measure(model.read(floor["attributes"]["POSITION"]))
    normalized=(4,2)
    for key,(tile,oldp,newp,yaw) in placements.items():
        shift=(tile%4,tile//4)
        mask=((uv*normalized>shift)&(uv*normalized<np.array(shift)+1)).all(axis=1)
        triangles=mask.reshape(-1,3)
        assert (triangles.all(1)==triangles.any(1)).all()
        relative=Path("scene_new/layout_r02")/(key+".glb")
        source=baseline/relative
        if key!=asset_id and not source.is_file():
            source=GAME/relative
        old=surface.GLB(source)
        attrs=old.d["meshes"][0]["primitives"][0]["attributes"]
        np.testing.assert_allclose(uv[mask],(old.read(attrs["TEXCOORD_0"])+shift)/normalized,atol=1.e-6)
        xyz=old.read(attrs["POSITION"])@rotation(yaw)+oldp
        np.testing.assert_allclose(orig["POSITION"][mask],xyz,atol=1e-5,rtol=0)
        metrics[key]["old_triangles"]=int(mask.sum()//3)
        selected[key]=mask
    keep=~selected[asset_id]
    tile=placements[asset_id][0]
    tile_column,tile_row=tile%4,tile//4
    patch=part.d["meshes"][0]["primitives"][0]
    for key,index in props["attributes"].items():
        values=orig[key].copy()
        patch_data=part.read(patch["attributes"][key])
        if key=="POSITION":
            for object_id,(_,oldp,newp,yaw) in placements.items():
                if object_id!=asset_id:
                    values[selected[object_id]]+=np.asarray(newp)-oldp
            patch_data=patch_data@rotation(placements[asset_id][3])+placements[asset_id][2]
        elif key=="TEXCOORD_0":
            patch_data=(patch_data+(tile_column,tile_row))/normalized
        else:
            patch_data[:,:3]=patch_data[:,:3]@rotation(placements[asset_id][3])
        packed=np.concatenate((values[keep],patch_data))
        replace_accessor(model,index,packed)
        if key!="POSITION":
            np.testing.assert_array_equal(model.read(index)[:keep.sum()],orig[key][keep])
    metrics[asset_id]["new_triangles"]=int(len(part.read(patch["attributes"]["POSITION"]))//3)
    for role in ("baseColorTexture","metallicRoughnessTexture","normalTexture"):
        def slot(holder,primitive):
            m=holder.d["materials"][primitive["material"]]
            return m[role] if role=="normalTexture" else m["pbrMetallicRoughness"][role]
        view,pixels=image_view(model,slot(model,props))
        _,patch_pixels=image_view(part,slot(part,patch))
        h,w=patch_pixels.shape[:2]
        assert pixels.shape[:2]==(2*h,4*w)
        pixels[tile_row*h:(tile_row+1)*h,tile_column*w:(tile_column+1)*w]=patch_pixels
        out=io.BytesIO();Image.fromarray(pixels).save(out,format="PNG",compress_level=6)
        replace_image(model,view,out.getvalue())
    model.d["asset"].setdefault("extras",{})[revision]=1
    (candidate/BATCH).parent.mkdir(parents=True,exist_ok=True)
    model.save(candidate/BATCH)
    (candidate/asset_path).write_bytes(src.read_bytes())
    recovered=surface.GLB(candidate/BATCH)
    for index in floor["attributes"].values():
        np.testing.assert_array_equal(recovered.read(index),reference.read(index))
    unaffected=~np.logical_or.reduce(list(selected.values()))
    np.testing.assert_array_equal(recovered.read(props["attributes"]["POSITION"])[:keep.sum()][unaffected[keep]],
                                  orig["POSITION"][unaffected])
    assert len(recovered.d["meshes"][0]["primitives"])==2
    metrics["total_primitives"]=2
    metrics["other_prop_triangles"]=int(unaffected.sum()//3)
    (candidate.parent/"mesh-and-ground.json").write_text(json.dumps(metrics,indent=2)+"\n",encoding="utf8")
    print(metrics)


def declarative(baseline,candidate):
    raw=(baseline/MAP).read_text(encoding="utf8")
    rows=(baseline/PLAN).read_text(encoding="utf8").splitlines()
    plan=json.loads((baseline/PLAN).read_bytes())
    for key,(_,prior,pos,yaw) in SHIFTS.items():
        start=raw.index('{["id"]="'+key+'"')
        stop=raw.index('},{["id"]',start)+1
        row={"id":key,"pos":list(pos),"yaw":yaw,"zone":"village","scale":1,
             "path":f"scene_new/layout_r02/{key}.glb","boxes":collisions(key)}
        raw=raw[:start]+lua(row)+raw[stop:]
        entry,=[p for p in plan["placements"] if p["id"]==key]
        assert entry["center"]==[prior[0],prior[2]]
        entry.update(center=[pos[0],pos[2]],base_y=pos[1],collision=collisions(key))
        i,=[i for i,row in enumerate(rows) if '"id":"'+key+'"' in row]
        rows[i]="    "+json.dumps(entry,ensure_ascii=False,separators=(",",":"))+","
    (candidate/MAP).write_text(raw,encoding="utf8")
    f=candidate/PLAN;f.parent.mkdir(parents=True,exist_ok=True)
    f.write_text("\n".join(rows)+"\n",encoding="utf8")
    raw=(baseline/COLLISION).read_bytes()
    landmark=b'["B-AWNING"]=true}'
    assert raw.count(landmark)==1
    (candidate/COLLISION).write_bytes(raw.replace(landmark,
        b'["B-AWNING"]=true,["C-SHED"]=true,["E-BENCH"]=true,["F-FRAME"]=true}'))


if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("stage",choices=("white","maps","finish"))
    parser.add_argument("--work",type=Path,required=True)
    parser.add_argument("--baseline",type=Path,default=GAME)
    parser.add_argument("--output",type=Path)
    opt=parser.parse_args()
    if opt.stage=="white":
        white(opt.work)
    elif opt.stage=="maps":
        paint(opt.work)
    else:
        assert opt.output and opt.output.resolve()!=opt.baseline.resolve()
        finish(opt.work,(KEY,),{KEY:PATH.as_posix()},runtime_sizes=(512,256,256))
        assemble(opt.work,opt.baseline,opt.output)
        declarative(opt.baseline,opt.output)
