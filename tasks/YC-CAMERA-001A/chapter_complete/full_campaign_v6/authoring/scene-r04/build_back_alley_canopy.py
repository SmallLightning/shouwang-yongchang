"""Build and install the fitted B-AWNING model in the existing V6 prop batch."""
import argparse
import base64
from collections import Counter
import io
import json
import math
from pathlib import Path

import numpy as np
from PIL import Image

from build_props import Asset, GAME, beam_between, finish, maps, surface, write_bbmodel
from build_road_props import cord, join_rings, pack_charts, solid
from build_market_stall_frames import ring
from blend_perimeter_slopes import replace_image
from refinish_work_yards import image_view


KEY = "B-AWNING"
PATH = Path("scene_new/layout_r02/B-AWNING.glb")
BATCH = Path("scene_new/layout_r02/map-batch.glb")
MAP = Path("LayoutR02Data.lua")
COLLISION = Path("SceneCollision.lua")
PLAN = Path("authoring/map-r02/layout-r02-additions.json")
CENTER = (49.85, .034, 77.75)
YAW = -6
POST_X, POST_Z = .64, .42
PROFILE = ((0,1.785),(.195,1.676),(.402,1.566),(.525,1.527))
surface.MATERIALS.update({
    "awning-stone": ((135,134,120),.94,"stone"),
    "awning-damp-wood": ((86,62,42),.89,"wood"),
    "awning-wood": ((111,80,59),.88,"wood"),
    "awning-peg": ((144,106,74),.83,"wood"),
    "awning-bamboo": ((167,132,88),.86,"wood"),
    "awning-linen": ((162,144,117),.95,"cloth"),
    "awning-seam": ((144,122,90),.92,"cloth"),
    "awning-hem": ((91,105,110),.96,"cloth"),
    "awning-patch": ((119,103,83),.95,"cloth"),
    "awning-tie": ((158,125,84),.94,"cloth"),
})


def roof(x,z):
    a=abs(z)
    height=float(np.interp(a,*zip(*PROFILE)))
    return height-.021*math.sin((x+.80)/1.6*math.pi*3)**2*a/.525


def cloth(asset,name,xs,zs,height,thickness,role):
    top=[(x,height(x,z),z) for z in zs for x in xs]
    points=top+[(x,y-thickness,z) for x,y,z in top]
    w,h=len(xs),len(zs)
    offset=len(top)
    faces=[]
    for j in range(h-1):
        for i in range(w-1):
            k=j*w+i
            face=(k,k+1,k+w+1,k+w)
            faces.extend((face,tuple(v+offset for v in face[::-1])))
    boundary=([i for i in range(w)]+[j*w+w-1 for j in range(1,h)]+
              [((h-1)*w)+i for i in range(w-2,-1,-1)]+[j*w for j in range(h-2,0,-1)])
    faces.extend((a,b,b+offset,a+offset) for a,b in zip(boundary,boundary[1:]+boundary[:1]))
    solid(asset,name,points,faces,role)


def model():
    a=Asset(KEY,(1.60,1.80,1.05))
    for sx in (-1,1):
        for sz in (-1,1):
            x,z=sx*POST_X,sz*POST_Z
            mark=f"{sx:+d}/{sz:+d}"
            stone=[ring(x,z,y,w,d,.012) for y,w,d in
                   ((0,.122,.119),(.021,.141,.138),(.071,.130,.127),(.096,.114,.115))]
            join_rings(a,"Dressed river stone "+mark,stone,"awning-stone")
            post=[ring(x,z,y,w,d,.006) for y,w,d in
                  ((.084,.093,.093),(.108,.101,.099),(.253,.097,.094))]
            join_rings(a,"Dark post shoe "+mark,post,"awning-damp-wood")
            post=[ring(x,z,y,w,d,.006) for y,w,d in
                  ((.249,.095,.092),(1.412,.086,.085),(1.481,.090,.088))]
            join_rings(a,"Hewn post "+mark,post,"awning-wood")
            beam_between(a,"Set-in knee "+mark,(x,1.217,z),(x-sx*.238,1.449,z),
                         .049,.052,"awning-wood")
            a.box("Square through-peg "+mark,(x,1.465,z+sz*.049),(.030,.034,.023),"awning-peg")
    for sign in (-1,1):
        z=sign*POST_Z
        a.box(f"Eave tie {sign:+}",(0,1.468,z),(1.489,.083,.093),"awning-wood")
        x=sign*POST_X
        a.box(f"Gable tie {sign:+}",(x,1.471,0),(.079,.069,.859),"awning-wood")
        a.box(f"Ridge upright {sign:+}",(x,1.614,0),(.061,.240,.061),"awning-wood")
    a.box("Squared ridge rail",(0,1.767,0),(1.60,.066,.067),"awning-wood")
    cloth(a,"Continuous pitched linen",[-.793,-.54,-.275,0,.275,.54,.793],
          [-.514,-.414,-.218,0,.218,.414,.514],roof,.017,"awning-linen")
    for side in (-1,1):
        zs=sorted((side*.477,side*.525))
        cloth(a,f"Indigo folded drip edge {side:+}",[-.80,-.58,-.33,-.075,.17,.43,.63,.80],
              zs,lambda x,z:roof(x,z)+.002,.028,"awning-hem")
    for i,x in enumerate((-.70,-.233,.233,.70)):
        for sign in (-1,1):
            zh=sign*.480
            first=(x,1.765,sign*.029)
            last=(x,roof(x,zh)+.004,zh)
            cord(a,f"Split bamboo rafter {i}-{sign:+}",first,last,.020,.018,"awning-bamboo",8)
            direction=np.asarray(last)-first
            direction/=np.linalg.norm(direction)
            for j,f in enumerate((.24,.64)):
                middle=np.asarray(first)+(np.asarray(last)-first)*f
                cord(a,f"Rafter whipping {i}-{sign:+}-{j}",middle-.012*direction,middle+.012*direction,
                     .023,.023,"awning-tie")
    for k,x in enumerate((-.45,.01,.45)):
        cloth(a,f"Folded canvas seam {k+1}",[x-.006,x+.006],
              [-.477,-.35,-.17,0,.17,.35,.477],lambda x,z:roof(x,z)+.003,.006,"awning-seam")
    cloth(a,"Darned cloth repair",[.328,.407,.485],[.271,.349,.422],
          lambda x,z:roof(x,z)+.0035,.007,"awning-patch")
    for sign in (-1,1):
        for x in (-.47,.47):
            z=sign*.443
            for k,dx in enumerate((-.008,.008)):
                cord(a,f"Eave tie tail {sign:+}/{x:+.2f}/{k}",(x,1.479,z),
                     (x+dx,1.402+.018*k,z+sign*.017),.009,.006,"awning-tie")
    return a


def white(work):
    a=model()
    folder=work/KEY
    folder.mkdir(parents=True,exist_ok=True)
    target=folder/"white.bbmodel"
    write_bbmodel(a,target)
    data=json.loads(target.read_text(encoding="utf-8"))
    chip=io.BytesIO()
    Image.new("RGB",(16,16),(214,211,204)).save(chip,format="PNG")
    png="data:image/png;base64,"+base64.b64encode(chip.getvalue()).decode("ascii")
    data["textures"]=[{"name":"Clay","id":"0","uuid":"2d944ade-c35f-50ef-9812-63b35a7685f6",
                       "width":16,"height":16,"uv_width":16,"uv_height":16,
                       "source":png,"mode":"bitmap","saved":True}]
    for element in data["elements"]:
        for face in element["faces"].values():
            face["texture"]=0
    target.write_text(json.dumps(data,ensure_ascii=False),encoding="utf-8")
    (folder/"white-mesh.json").write_text(json.dumps({"id":KEY,"parts":a.parts,"size":a.size,
        "bakeProfile":(.0039,.0011,.018,.0075,.018)},ensure_ascii=False),encoding="utf-8")


def texture_maps(work):
    (work.parent/"white-assets"/PATH).parent.mkdir(parents=True,exist_ok=True)
    surface.PAD=2
    maps(work,(KEY,),{KEY:PATH.as_posix()},settings={KEY:(512,(130,114,100,86,80,74,68,62,56,50,44,38,32,26,20))},
         details=lambda *_:None,packer=pack_charts)


def collision():
    boxes=[]
    for x in (-POST_X,POST_X):
        for z in (-POST_Z,POST_Z):
            boxes += [[x,.048,z,.141,.096,.138],[x,.784,z,.099,1.40,.098]]
    boxes += [[0,1.468,z,1.489,.083,.093] for z in (-POST_Z,POST_Z)]
    boxes += [[x,1.471,0,.079,.069,.859] for x in (-POST_X,POST_X)]
    boxes.append([0,1.767,0,1.60,.066,.067])
    for sign in (-1,1):
        for (z,y),(edge,drop) in zip(PROFILE,PROFILE[1:]):
            grade=sign*(drop-y)/(edge-z)
            boxes.append([0,(y+drop)/2-.009,sign*(z+edge)/2,edge-z+.005,.031,1.60,-90,grade])
    return [[round(v,7) for v in b] for b in boxes]


def verify_footings(xyz):
    # Terrain only, separate from the baked props that sit above it.
    tri=xyz.reshape(-1,3,3)
    angle=math.radians(YAW)
    rot=np.array(((math.cos(angle),0,-math.sin(angle)),(0,1,0),(math.sin(angle),0,math.cos(angle))))
    a,b,c=tri[:,0],tri[:,1]-tri[:,0],tri[:,2]-tri[:,0]
    d=b[:,0]*c[:,2]-b[:,2]*c[:,0]
    ok=np.abs(d)>1e-8
    a,b,c,d=a[ok],b[ok],c[ok],d[ok]
    samples=[]
    for sx in (-1,1):
        for sz in (-1,1):
            for ix in range(-4,5):
                for iz in range(-4,5):
                    if abs(ix)+abs(iz)>7:
                        continue
                    x,y,z=np.array((sx*POST_X+ix*.0155,0,sz*POST_Z+iz*.01525)) @ rot + CENTER
                    u=((x-a[:,0])*c[:,2]-(z-a[:,2])*c[:,0])/d
                    v=(b[:,0]*(z-a[:,2])-b[:,2]*(x-a[:,0]))/d
                    inside=(u>=-1e-6)&(v>=-1e-6)&(u+v<=1+1e-6)
                    heights=a[:,1]+u*b[:,1]+v*c[:,1]
                    assert inside.any() and abs(max(heights[inside])-y)<1e-6,(sx,sz,x,z)
                    samples.append((x,z,max(heights[inside])))
    return samples,rot


def pack_batched(work,baseline,out):
    baked=work.parent/"candidate-assets"/PATH
    new=surface.GLB(baked)
    old=surface.GLB(baseline/PATH)
    model=surface.GLB(baseline/BATCH)
    terrain,props=model.d["meshes"][0]["primitives"]
    other=props["attributes"]
    current=new.d["meshes"][0]["primitives"][0]["attributes"]
    before=old.d["meshes"][0]["primitives"][0]["attributes"]
    uv=model.read(other["TEXCOORD_0"])
    chosen=((uv>[0,0])&(uv<[.25,.50])).all(axis=1)
    assert (chosen.reshape(-1,3).all(1)==chosen.reshape(-1,3).any(1)).all()
    np.testing.assert_allclose(uv[chosen],old.read(before["TEXCOORD_0"])/[4,2],atol=1e-6)
    samples,rot=verify_footings(model.read(terrain["attributes"]["POSITION"]))
    old_world=np.array((CENTER[0],0,CENTER[2]))
    np.testing.assert_allclose(model.read(other["POSITION"])[chosen],
                               old.read(before["POSITION"])@rot+old_world,atol=1e-5,rtol=0)
    preserved={}
    for key,index in other.items():
        values=model.read(index)
        preserved[key]=values[~chosen]
        replacement=new.read(current[key])
        if key=="TEXCOORD_0":
            replacement=replacement/[4,2]
            assert ((replacement>[0,0])&(replacement<[.25,.50])).all()
        else:
            replacement[:,:3]=replacement[:,:3]@rot
            if key=="POSITION": replacement+=CENTER
        packed=np.ascontiguousarray(np.concatenate((preserved[key],replacement)).astype("<f4"))
        accessor=model.d["accessors"][index]
        view=model.d["bufferViews"][accessor["bufferView"]]
        assert not view.get("byteStride") and not accessor.get("byteOffset")
        replace_image(model,view,packed.tobytes())
        accessor.update(count=len(packed),min=packed.min(0).tolist(),max=packed.max(0).tolist())
    for name in ("baseColorTexture","metallicRoughnessTexture","normalTexture"):
        def slot(holder,part):
            material=holder.d["materials"][part["material"]]
            return material["normalTexture"] if name=="normalTexture" else material["pbrMetallicRoughness"][name]
        view,atlas=image_view(model,slot(model,props))
        _,patch=image_view(new,slot(new,new.d["meshes"][0]["primitives"][0]))
        h,w=atlas.shape[:2]
        assert (h//2,w//4)==patch.shape[:2]
        atlas[:h//2,:w//4]=patch
        f=io.BytesIO()
        Image.fromarray(atlas).save(f,format="PNG",compress_level=6)
        replace_image(model,view,f.getvalue())
    model.d["asset"].setdefault("extras",{})["yongchangBackAlleyCanopy"]=1
    assembly=out/BATCH
    assembly.parent.mkdir(parents=True,exist_ok=True)
    model.save(assembly)
    reread=surface.GLB(assembly)
    untouched=surface.GLB(baseline/BATCH)
    for index in terrain["attributes"].values():
        np.testing.assert_array_equal(reread.read(index),untouched.read(index))
    for key,index in other.items():
        np.testing.assert_array_equal(reread.read(index)[:len(preserved[key])],preserved[key])
    assert len(reread.d["meshes"][0]["primitives"])==2
    (out/PATH).write_bytes(baked.read_bytes())
    return {"feet_samples":len(samples),"foot_surface_h":CENTER[1],"total_primitives":2,
            "original_canopy_triangles":int(chosen.sum()//3),
            "canopy_triangles":len(new.read(current["POSITION"]))//3,
            "other_prop_triangles_unchanged":len(preserved["POSITION"])//3,
            "terrain_triangles_unchanged":len(reread.read(terrain["attributes"]["POSITION"]))//3}


def install_source(baseline,out):
    from build_layout import lua
    path=baseline/PLAN
    data=json.loads(path.read_text(encoding="utf8"))
    p, = [p for p in data["placements"] if p["id"]==KEY]
    p["base_y"]=CENTER[1]
    p["collision"]=collision()
    rows=path.read_text(encoding="utf8").splitlines()
    i,=[i for i,row in enumerate(rows) if '"id":"B-AWNING"' in row]
    rows[i]="    "+json.dumps(p,ensure_ascii=False,separators=(",",":"))+","
    dst=out/PLAN;dst.parent.mkdir(parents=True,exist_ok=True)
    dst.write_text("\n".join(rows)+"\n",encoding="utf8")
    path=baseline/MAP
    raw=path.read_text(encoding="utf8")
    start=raw.index('{["id"]="B-AWNING"')
    end=raw.index(',{["id"]="B-SHELF"',start)
    updated={"id":KEY,"pos":list(CENTER),"yaw":YAW,"zone":"village","scale":1,"path":PATH.as_posix(),"boxes":collision()}
    (out/MAP).write_text(raw[:start]+lua(updated)+raw[end:],encoding="utf8")
    old=(baseline/COLLISION).read_bytes()
    tag=b'["net-rack"]=true}'
    assert old.count(tag)==1
    (out/COLLISION).write_bytes(old.replace(tag,b'["net-rack"]=true,["B-AWNING"]=true}'))


if __name__=="__main__":
    cli=argparse.ArgumentParser(description=__doc__)
    cli.add_argument("stage",choices=("white","maps","finish"))
    cli.add_argument("--work",type=Path,required=True)
    cli.add_argument("--baseline",type=Path,default=GAME)
    cli.add_argument("--output",type=Path)
    opts=cli.parse_args()
    if opts.stage=="white":
        white(opts.work)
    elif opts.stage=="maps":
        texture_maps(opts.work)
    else:
        assert opts.output and opts.output.resolve()!=opts.baseline.resolve()
        finish(opts.work,(KEY,),{KEY:PATH.as_posix()},runtime_sizes=(512,256,256))
        result=pack_batched(opts.work,opts.baseline,opts.output)
        install_source(opts.baseline,opts.output)
        (opts.output.parent/"batch-geometry-check.json").write_text(json.dumps(result,indent=2)+"\n",encoding="utf-8")
        print(result)
