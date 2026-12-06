"""Make the fitted smithy equipment and the construction shelter."""

import argparse
from collections import Counter
import json
import math
from pathlib import Path

import numpy as np

from build_props import Asset, beam_between, finish, maps, surface, write_bbmodel
from build_quality_props import pin
from build_folk_assets import loft, vessel


FORGE,ANVIL,WHEEL,SHELTER="smith-hearth","smith-anvil","smith-grindstone","worksite-shelter"
PATHS={FORGE:"models/smith-main-forge.glb",ANVIL:"scene_new/46-anvil-color.glb",
       WHEEL:"scene_new/48-grindstone-color.glb",SHELTER:"scene_new/worksite-shelter.glb"}
FORGE_BATCHES=("scene_new/tactical-scene.glb","scene_new/explore-outlying-buildings.glb")
CANVAS_MODELS=("quality_models/survey-canvas.glb","scene_new/static-decor.glb")
SETTINGS={name:(size,(180,150,132,110,96,80,68,56,48,40,32,26)) for name,size
          in ((FORGE,1024),(ANVIL,512),(WHEEL,768),(SHELTER,1024))}
BAKE={FORGE:(.006,.0017,.035,.013,.029),ANVIL:(.0035,.0008,.018,.008,.017),
      WHEEL:(.004,.0015,.024,.010,.021),SHELTER:(.006,.0014,.050,.013,.029)}
surface.MATERIALS.update({
    "hearth-schist":((106,108,100),.94,"stone"),
    "hearth-schist-light":((127,122,105),.93,"stone"),
    "hearth-soot":((68,66,56),.96,"stone"),
    "fireclay":((146,105,74),.95,"stone"),
    "ash-grey":((117,100,80),.96,"stone"),
    "coal":((60,51,46),.98,"stone"),
    "banked-coal":((182,78,34),.96,"stone"),
    "ember":((238,135,50),.94,"stone"),
    "bellows-hide":((102,72,54),.92,"cloth"),
    "saddle-leather":((122,88,56),.90,"cloth"),
    "tool-oak":((126,91,59),.89,"wood"),
    "tool-edge":((95,71,50),.9,"wood"),
    "iron-scale":((79,80,77),.82,"stone"),
    "iron-cheek":((93,94,90),.81,"stone"),
    "polished-iron":((143,143,135),.66,"stone"),
    "wheel-stone":((155,151,130),.93,"stone"),
    "wheel-edge":((138,138,125),.91,"stone"),
    "tray-earthen":((117,91,71),.90,"stone"),
    "swale-water":((87,111,99),.79,"stone"),
    "shelter-wood":((136,105,68),.89,"wood"),
    "shelter-shadow":((117,88,54),.91,"wood"),
    "shelter-rope":((162,138,92),.94,"cloth"),
    "shelter-canvas":((161,145,110),.95,"cloth"),
    "shelter-worn":((149,134,101),.94,"cloth"),
})


def rect_frames(asset,label,x,y,z,width,depth,height,thick,role):
    for sign in (-1,1):
        asset.box(f"{label} long side {sign}",(x+sign*(width-thick)/2,y,z),
                  (thick,height,depth),role)
        asset.box(f"{label} short side {sign}",(x,y,z+sign*(depth-thick)/2),
                  (width-2*thick,height,thick),role)


def capture_hood(asset):
    def rim(x,y,z,w,d):
        return [(x+u*w/2,y,z+v*d/2) for u,v in ((-1,-1),(1,-1),(1,1),(-1,1))]
    low=rim(-.18,1.168,.068,.708,.932)
    high=rim(-.188,1.416,-.504,.296,.253)
    inner_low=rim(-.18,1.168,.068,.632,.856)
    inner_high=rim(-.188,1.416,-.504,.216,.173)
    faces=[]
    for i in range(4):
        j=(i+1)%4
        faces.extend(((i,i+4,j+4,j),(i+8,j+8,j+12,i+12),
                      (i,j,j+8,i+8),(i+4,i+12,j+12,j+4)))
    asset.add("Open capture hood over the coals",low+high+inner_low+inner_high,faces,"hearth-soot")


def forge():
    asset=Asset(FORGE,(1.06,2.05,1.82))
    tx,tz=-.18,.115
    asset.box("Continuous grounded hearth core",(tx,.250,tz),(.625,.50,.930),"hearth-soot")
    for i,(y,h,w,d) in enumerate(((.0,.143,.686,1.02),(.145,.157,.677,1.01),(.304,.173,.680,1.012))):
        for ix in range(2):
            for iz in range(3):
                role="hearth-schist-light" if (ix+iz+i)%3==0 else "hearth-schist"
                shift=(-1)**(i+iz)*.022
                left=tx-w*.5 if not ix else tx+shift+.004
                right=tx+shift-.004 if not ix else tx+w*.5
                asset.box(f"Hearth course {i+1} stone {ix+1}.{iz+1}",
                          ((left+right)*.5,y+h*.5,tz+(iz-1)*d/3),
                          (right-left,h,d/3-.007),role)
    asset.box("Fire bowl bottom",(tx,.504,tz),(.438,.031,.595),"ash-grey")
    rect_frames(asset,"Open firebrick rim",tx,.546,tz,.690,1.025,.116,.092,"fireclay")
    for i,(x,y,z,w) in enumerate(((-.327,.547,-.1,.09),(-.207,.539,-.041,.08),(-.113,.544,.062,.102),
                                 (-.312,.535,.101,.13),(-.180,.540,.144,.10),(-.069,.538,.247,.08),
                                 (-.307,.541,.296,.10),(-.201,.550,.303,.09),(-.36,.538,.17,.12),
                                 (-.09,.535,-.066,.06),(-.20,.535,.387,.075))):
        asset.box(f"Banked coal {i+1}",(x,y,z),(w,.045+(.007*(i%3)),.069+.007*(i%4)),
                  ("coal","banked-coal","coal","ember")[i%4],.09*(-1)**i)
    for sz in (-1,1):
        asset.box(f"Grounded airbox runner {sz}",(.362,.038,tz+sz*.264),(.270,.076,.065),"tool-edge")
    asset.box("Airbox hardwood floor",(.362,.109,tz),(.288,.070,.609),"tool-oak")
    for i in range(5):
        y=.153+i*.044
        rect_frames(asset,f"Leather bellows fold {i+1}",.362,y,tz,
                    (.286 if i%2 else .249),(.590 if i%2 else .534),.041,.046,
                    "bellows-hide" if i%2 else "saddle-leather")
    asset.box("Bellows top panel",(.362,.340,tz),(.289,.045,.613),"tool-oak")
    asset.box("Stationary wooden handle",(.367,.375,.421),(.180,.055,.144),"tool-edge")
    beam_between(asset,"Clay tuyere joining hearth",(.345,.208,-.095),(.118,.441,-.095),
                 .067,.065,"fireclay")
    beam_between(asset,"Rear hood frame post",(-.482,.566,-.355),(-.482,1.184,-.407),.055,.075,"iron-scale")
    beam_between(asset,"Right hood frame post",(.122,.566,-.355),(.122,1.184,-.407),.055,.075,"iron-scale")
    capture_hood(asset)
    rect_frames(asset,"Open masonry flue",-.188,1.695,-.504,.296,.253,.573,.040,"hearth-schist")
    rect_frames(asset,"Spigot joining the roof stack",-.188,1.952,-.504,.341,.282,.160,.051,"hearth-schist-light")
    return asset


def iron_prism(asset,label,section,width,role):
    pts=[(x,y,z) for z in (-width/2,width/2) for x,y in section]
    end=len(section)
    faces=[tuple(reversed(range(end))),tuple(range(end,2*end))]
    for i in range(end):
        j=(i+1)%end
        faces.append((i,j,j+end,i+end))
    asset.add(label,pts,faces,role)


def anvil():
    asset=Asset(ANVIL,(.633,.377,.26))
    asset.box("Seated hardwood sacrificial board",(.0,.022,0),(.292,.044,.246),"tool-oak")
    for x in (-.086,.086):
        for z in (-.092,.092):
            pin(asset,f"Bearing peg {x:+.3f} {z:+.3f}",(x,.048,z),.012,.022,"iron-cheek",8)
    iron_prism(asset,"Flared forged foot",
               [(-.128,.041),(.142,.041),(.135,.089),(.072,.127),(-.072,.127),(-.132,.085)],
               .180,"iron-scale")
    iron_prism(asset,"Pinched waist holding face",
               [(-.073,.123),(.073,.123),(.067,.208),(.106,.255),(-.103,.255),(-.066,.208)],
               .133,"iron-scale")
    iron_prism(asset,"Pressed face and clipped heel",
               [(-.270,.287),(-.144,.252),(.139,.248),(.193,.276),(.207,.333),
                (.176,.348),(-.224,.350),(-.273,.325)],.218,"iron-cheek")
    iron_prism(asset,"Tapered outboard working end",
               [(.122,.272),(.327,.305),(.351,.332),(.313,.352),(.153,.350)],
               .162,"iron-cheek")
    asset.box("Wear-polished face plate",(.017,.352,0),(.403,.026,.212),"polished-iron")
    asset.box("Shoulder of clipped working end",(.217,.341,0),(.102,.028,.155),"iron-cheek")
    return asset


def axle(asset,name,x0,x1,y,z,r0,r1,role):
    # The lathe axis is the X axis. Rotate a Z-oriented loft as a whole.
    temp=Asset(name,())
    loft(temp,name,[(x0,y,-z,r0,r0),(x1,y,-z,r1,r1)],role,12)
    item=temp.parts[0]
    asset.add(name,[(x,y,-z) for z,y,x in item["vertices"]],item["faces"],role)


def grindstone():
    asset=Asset(WHEEL,(.624,.562,.536))
    for i,x in enumerate((-.192,.192)):
        asset.box(f"Skid rail {i+1}",(x,.036,0),(.082,.072,.522),"tool-edge")
        for k,z in enumerate((-.171,.171)):
            beam_between(asset,f"Mortised frame leg {i}.{k}",(x,.05,z),(x,.322,z*.23),
                         .071,.066,"tool-oak")
        asset.box(f"Yoke axle bearer {i+1}",(x,.338,0),(.099,.091,.209),"tool-oak")
        asset.box(f"Axle keeper copper saddle {i+1}",(x,.383,0),(.047,.039,.098),"iron-cheek")
    asset.box("Stable assembly end stretcher",(0,.142,.197),(.462,.070,.059),"tool-edge")
    asset.box("Catch tray base",(0,.153,-.011),(.211,.050,.339),"tray-earthen")
    rect_frames(asset,"Water catch edge",0,.196,-.011,.212,.344,.063,.034,"tray-earthen")
    asset.box("Still water at tray base",(0,.188,-.011),(.150,.012,.280),"swale-water")
    axle(asset,"Continuous iron axle",-.254,.262,.350,0,.022,.022,"iron-cheek")
    axle(asset,"Worn stone wheel inner edge",-.098,-.077,.350,0,.177,.203,"wheel-edge")
    axle(asset,"Sanded stone wheel tread",-.077,.077,.350,0,.203,.203,"wheel-stone")
    axle(asset,"Worn stone wheel outer edge",.077,.098,.350,0,.203,.177,"wheel-edge")
    for s in (-1,1):
        a,b=sorted((s*.100,s*.127))
        axle(asset,f"Axle coupling {s}",a,b,.350,0,.039,.039,"iron-cheek")
    beam_between(asset,"Offset crank arm",(.247,.350,0),(.260,.463,-.027),
                 .025,.023,"iron-scale")
    axle(asset,"Hand-turned wooden crank grip",.254,.311,.463,-.027,.027,.025,"tool-oak")
    return asset


def shelter():
    asset=Asset(SHELTER,(3.55,2.323,3.6))
    for side in (-1,1):
        z=side*1.5
        for X in (-1.50,1.50):
            asset.box(f"Footing {X:+.1f} {side}",(X,.066,z),(.206,.132,.204),"stone-gray")
            asset.box(f"Pitched shelter upright {X:+.1f} {side}",(X,1.093,z),(.119,1.964,.119),"shelter-wood")
            for d in (-.035,.026):
                pin(asset,f"Rope lashing {X:+.1f} {side} {d:+.3f}",(X,2.029+d,z),.084,.022,"shelter-rope",8)
            orient=-1 if X>0 else 1
            beam_between(asset,f"Eave brace {X:+.1f} {side}",(X,1.774,z),(X+orient*.55,2.059,z),
                         .059,.070,"shelter-shadow")
            beam_between(asset,f"Roof spar {X:+.1f} {side}",(X,2.072,z),(0,2.247,z),
                         .059,.073,"shelter-shadow")
        asset.box(f"Tied cross brace {side}",(0,2.036,z),(3.141,.105,.13),"shelter-wood")
    for X in (-1.5,1.5):
        asset.box(f"Continuous eave purlin {X:+.1f}",(X,2.07,0),(.091,.092,3.38),"shelter-shadow")
    asset.box("Continuous ridge carrier",(0,2.25,0),(.087,.091,3.51),"shelter-wood")
    rows=[(-1.77,2.115),(-1.53,2.151),(-.78,2.217),(0,2.323),(.78,2.217),(1.53,2.151),(1.77,2.115)]
    for i,(a,b) in enumerate(zip((-1.80,-1.19,-.595,0,.595,1.19),( -1.19,-.595,0,.595,1.19,1.80))):
        points=[(x,y,a+.002) for x,y in rows]+[(x,y,b-.002) for x,y in rows]
        points+=[(x,y-.025,z) for x,y,z in points]
        length=len(rows);layer=2*length
        faces=[]
        for k in range(length-1):
            faces.extend(((k,k+length,k+length+1,k+1),
                          (k+1+layer,k+length+1+layer,k+length+layer,k+layer),
                          (k,k+1,k+1+layer,k+layer),
                          (k+length+layer,k+length+1+layer,k+length+1,k+length)))
        faces.extend(((0,layer,layer+length,length),(length-1,layer-1,2*layer-1,layer+length-1)))
        role="shelter-worn" if i in (1,4) else "shelter-canvas"
        asset.add(f"Joined hemp cloth breadth {i+1}",points,faces,role)
    for sign in (-1,1):
        for j,z in enumerate((-1.61,-.79,0,.78,1.61)):
            beam_between(asset,f"Tied eave loop {sign}:{j}",(sign*1.49,2.060,z),
                         (sign*1.663,2.122,z),.016,.020,"shelter-rope")
    return asset


def white(work):
    for asset in (forge(),anvil(),grindstone(),shelter()):
        out=work/asset.name
        out.mkdir(parents=True,exist_ok=True)
        write_bbmodel(asset,out/"white.bbmodel")
        shape=surface.Geometry()
        for part in asset.parts:
            edge=Counter(tuple(sorted((face[j-1],i))) for face in part["faces"] for j,i in enumerate(face))
            if any(n!=2 for n in edge.values()):
                raise ValueError(f"{part['name']} on {asset.name} has open edges")
            for face in part["faces"]:
                shape.face([part["vertices"][i] for i in face],"bdb8ae")
        path=work.parent/"white-assets"/PATHS[asset.name]
        path.parent.mkdir(parents=True,exist_ok=True)
        shape.export(path)
        (out/"white-mesh.json").write_text(json.dumps({"id":asset.name,"parts":asset.parts,
            "size":asset.size,"bakeProfile":BAKE[asset.name]}),encoding="utf-8")


def detach_shelters(work):
    root=work.parent
    result={}
    for name in ("works","raised"):
        path=f"stages/{name}.glb"
        glb=surface.GLB(root/"before-assets"/path)
        found=np.zeros(5,dtype=int)
        for primitive in glb.d["meshes"][0]["primitives"]:
            indices=glb.read(primitive["indices"]).reshape(-1,3)
            tri=glb.read(primitive["attributes"]["POSITION"])[indices]
            post=np.zeros(len(tri),dtype=bool)
            for i,(x,z) in enumerate(( (24,87),(24,90),(27,87),(27,90) )):
                member=((np.abs(tri[:,:,0]-x).max(1)<.061)&
                        (np.abs(tri[:,:,2]-z).max(1)<.061)&
                        (tri[:,:,1].min(1)>-.0001)&(tri[:,:,1].max(1)<2.2401))
                found[i]+=member.sum()
                post|=member
            roof=((tri[:,:,0].min(1)>23.724)&(tri[:,:,0].max(1)<27.276)&
                  (tri[:,:,2].min(1)>86.699)&(tri[:,:,2].max(1)<90.301)&
                  (tri[:,:,1].min(1)>2.099)&(tri[:,:,1].max(1)<2.324)&~post)
            found[4]+=roof.sum()
            remove=post|roof
            if remove.any():
                keep=indices[~remove].flatten()
                accessor=glb.d["accessors"][primitive["indices"]]
                view_id=accessor["bufferView"]
                view=glb.d["bufferViews"][view_id]
                if (accessor.get("byteOffset",0) or view.get("byteStride") or
                    view["byteLength"]!=indices.nbytes or
                    sum(item.get("bufferView")==view_id for item in glb.d["accessors"])!=1):
                    raise ValueError(f"{name}: expected a dedicated stage index buffer")
                start=view.get("byteOffset",0)
                glb.buf[start:start+keep.nbytes]=keep.tobytes()
                accessor.update(count=len(keep),min=[int(keep.min())],max=[int(keep.max())])
                view["byteLength"]=keep.nbytes
        if list(found)!=[28,28,28,28,36]:
            raise ValueError(f"{name}: original shelter topology changed: {found.tolist()}")
        output=root/"candidate-assets"/path
        output.parent.mkdir(parents=True,exist_ok=True)
        glb.save(output)
        result[name]={"old_post_triangles":found[:4].tolist(),"old_roof_triangles":int(found[4]),
                      "centre_xz":[25.5,88.5],"old_footprint":[23.725,27.275,86.70,90.30]}
    (root/"shelter-detachment.json").write_text(json.dumps(result,indent=2),encoding="utf-8")


def sync_forge_batches(work):
    root=work.parent
    anchor=np.array((121.33404,.12,47.77667))
    proxy=(
        ((-.526,0,-.397),(.168,.604,.626)),
        ((-.395,1.41,-.666),(.019,3.12,-.342)),
        ((.218,0,-.191),(.506,.365,.421)),
        ((-.53,1.168,-.398),(.173,1.416,.534)),
    )
    for path in FORGE_BATCHES:
        glb=surface.GLB(root/"before-assets"/path)
        count=0
        for primitive in glb.d["meshes"][0]["primitives"]:
            attributes=primitive["attributes"]
            positions=glb.read(attributes["POSITION"])
            triangles=glb.read(primitive["indices"]).reshape(-1,3)
            relative=positions[triangles]-anchor
            inside=((relative>=(-.531,-.001,-.636)) &
                    (relative<=(.531,.691,.636))).all(axis=(1,2))
            if not inside.any():
                continue
            old_ids=np.unique(triangles[inside])
            if (len(old_ids)!=96 or inside.sum()!=48 or
                np.intersect1d(old_ids,triangles[~inside]).size):
                raise ValueError(f"{path}: old forge does not occupy four private boxes")
            normals=glb.read(attributes["NORMAL"])
            tangents=glb.read(attributes["TANGENT"])
            for ids,(low,high) in zip(old_ids.reshape(4,24),proxy):
                if ((np.isin(triangles,ids)).all(axis=1)).sum()!=12:
                    raise ValueError(f"{path}: unexpected forge triangulation")
                original=positions[ids]
                scale=(np.asarray(high)-low)/np.ptp(original,axis=0)
                positions[ids]=(original-original.min(axis=0))*scale+low+anchor
                normals[ids]/=scale
                normals[ids]/=np.linalg.norm(normals[ids],axis=1,keepdims=True)
                tangents[ids,:3]*=scale
                tangents[ids,:3]/=np.linalg.norm(tangents[ids,:3],axis=1,keepdims=True)
            for key,values in (("POSITION",positions),("NORMAL",normals),("TANGENT",tangents)):
                accessor=glb.d["accessors"][attributes[key]]
                view=glb.d["bufferViews"][accessor["bufferView"]]
                if accessor.get("byteOffset",0) or view.get("byteStride") or view["byteLength"]!=values.nbytes:
                    raise ValueError(f"{path}: expected dedicated {key} data")
                offset=view.get("byteOffset",0)
                glb.buf[offset:offset+values.nbytes]=values.tobytes()
                accessor.update(min=values.min(0).tolist(),max=values.max(0).tolist())
            count+=1
        if count!=1:
            raise ValueError(f"{path}: expected one baked forge")
        output=root/"candidate-assets"/path
        output.parent.mkdir(parents=True,exist_ok=True)
        glb.save(output)


def clear_canvas_from_cart_lane(work):
    root=work.parent
    source=surface.GLB(root/"before-assets"/CANVAS_MODELS[0])
    source_id=source.d["meshes"][0]["primitives"][0]["attributes"]["POSITION"]
    original=source.read(source_id)
    if len(original)!=200:
        raise ValueError("survey canvas topology has changed")
    for path in CANVAS_MODELS:
        glb=surface.GLB(root/"before-assets"/path)
        matched=0
        for mesh in glb.d["meshes"]:
            for primitive in mesh["primitives"]:
                index=primitive["attributes"]["POSITION"]
                points=glb.read(index)
                if not np.array_equal(original,points):
                    continue
                accessor=glb.d["accessors"][index]
                view=glb.d["bufferViews"][accessor["bufferView"]]
                if accessor.get("byteOffset",0) or view.get("byteStride") or view["byteLength"]!=points.nbytes:
                    raise ValueError(f"{path}: expected a private canvas position buffer")
                points[:,2]+=.32
                start=view.get("byteOffset",0)
                glb.buf[start:start+points.nbytes]=points.tobytes()
                accessor.update(min=points.min(0).tolist(),max=points.max(0).tolist())
                matched+=1
        if matched!=1:
            raise ValueError(f"{path}: expected one survey canvas vertex block")
        output=root/"candidate-assets"/path
        output.parent.mkdir(parents=True,exist_ok=True)
        glb.save(output)


if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("stage",choices=("white","maps","finish","detach","lod","canvas"))
    parser.add_argument("--work",required=True,type=Path)
    args=parser.parse_args()
    if args.stage=="white":
        white(args.work)
    elif args.stage=="maps":
        maps(args.work,tuple(PATHS),PATHS,SETTINGS,lambda data,base: None)
    elif args.stage=="finish":
        finish(args.work,tuple(PATHS),PATHS)
    elif args.stage=="detach":
        detach_shelters(args.work)
    elif args.stage=="lod":
        sync_forge_batches(args.work)
    else:
        clear_canvas_from_cart_lane(args.work)
