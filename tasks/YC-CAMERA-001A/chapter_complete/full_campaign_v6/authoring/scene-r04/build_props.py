"""Build measured courtyard and fort props with editable white and final sources."""

import argparse
from collections import Counter
import json
import math
from pathlib import Path
import sys
import uuid

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

HERE = Path(__file__).resolve().parent
GAME = HERE.parents[1]
sys.path.insert(0, str(HERE.parent / "map-r02"))
import finish_layout as surface
from layout_parts import Asset


PIER = "water-gate-pier"
COPING = "water-gate-coping"
ARCH = "water-gate-arch"
TORCH = "fort-torch-support"
EXHIBIT = "heritage-exhibit"
MAT = "landing-sleeping-mat"
STAKES = "worksite-marker-stakes"
REEDS = "landing-reed-clump"
ASSETS = (PIER, COPING, ARCH, TORCH, EXHIBIT, MAT, STAKES, REEDS)
PATHS = {
    PIER: "scene_new/props_r04/water-gate-pier.glb",
    COPING: "scene_new/props_r04/water-gate-coping.glb",
    ARCH: "scene_new/props_r04/water-gate-arch.glb",
    TORCH: "scene_new/props_r04/fort-torch-support.glb",
    EXHIBIT: "stages/exhibit.glb",
    MAT: "scene_new/props_r04/landing-sleeping-mat.glb",
    STAKES: "scene_new/props_r04/worksite-marker-stakes.glb",
    REEDS: "scene_new/props_r04/landing-reed-clump.glb",
}
STONE = ("stone", "stone-gold", "stone-gray", "stone-pale")
SURFACES = {
    "stone-gold": ((143, 131, 111), .92, "stone"),
    "stone-gray": ((126, 128, 120), .93, "stone"),
    "stone-pale": ((149, 141, 127), .92, "stone"),
    "waterline": ((94, 94, 79), .97, "stone"),
    "mortar": ((101, 97, 85), .98, "stone"),
    "char-wood": ((77, 57, 44), .92, "wood"),
    "iron": ((72, 73, 72), .69, "stone"),
    "bronze": ((146, 111, 66), .69, "stone"),
    "sign-face": ((112, 83, 57), .86, "wood"),
    "woven-rush": ((172, 141, 86), .95, "cloth"),
    "mat-bound": ((126, 104, 63), .93, "cloth"),
    "marker-band": ((116, 63, 43), .92, "cloth"),
    "reed-blade": ((103, 117, 69), .91, "wood"),
    "reed-young": ((129, 137, 77), .89, "wood"),
    "reed-head": ((134, 113, 69), .93, "cloth"),
}
surface.MATERIALS.update(SURFACES)
paint_r02=surface.paint


def paint_props(role,w,h,density,seed):
    color,orm,relief=paint_r02(role,w,h,density,seed)
    if role in ("iron","bronze"):
        orm[:,:,2]=115 if role=="iron" else 84
    if role=="woven-rush":
        y,x=np.indices((h,w))
        cross=(x//4+y//4)%2
        rib=np.where(cross,x%4,y%4).astype("float32")
        woven=(np.sin((rib+.3)*math.pi/4)-.6)
        edge=np.minimum.reduce([x,y,w-1-x,h-1-y])
        rubbed=np.clip((edge-4)/13,0,1)
        color=np.clip(color.astype("float32")+(woven*13+rubbed*6-5)[:,:,None],0,255).astype("uint8")
        relief+=woven*.34
    return color,orm,relief


surface.paint=paint_props


def masonry_course(asset, label, y, height, w, d, xs, zs, palette):
    margin = .015
    for ix, (a, b) in enumerate(zip(xs, xs[1:])):
        for iz, (c, e) in enumerate(zip(zs, zs[1:])):
            asset.box(
                f"{label} {ix+1}.{iz+1}", (w*(a+b)/2, y+height/2, d*(c+e)/2),
                (w*(b-a)-margin, height, d*(e-c)-margin),
                palette[(ix*7+iz*3) % len(palette)],
            )


def pier():
    asset = Asset(PIER, (2.8, 2.24, 2.18))
    asset.box("Continuous mortar and keyed core", (0, 1.055, 0), (2.39, 2.11, 1.78), "mortar")
    xt = (-.5, -.19, .15, .5)
    xs = (-.5, -.28, .06, .32, .5)
    zt = (-.5, -.03, .5)
    zs = (-.5, -.25, .22, .5)
    for j, (y, h, w, d) in enumerate((
        (0, .238, 2.8, 2.18), (.25, .240, 2.70, 2.09),
        (.502, .285, 2.54, 1.96), (.799, .279, 2.49, 1.91),
        (1.090, .285, 2.47, 1.90), (1.387, .287, 2.48, 1.90),
        (1.686, .289, 2.54, 1.96), (1.987, .253, 2.72, 2.10),
    )):
        colors = ("waterline", "stone-gray", "waterline") if j==0 else STONE[j % 4:] + STONE[:j % 4]
        masonry_course(asset, f"Course {j+1}", y, h, w, d, xt if j%2 else xs, zs if j%2 else zt, colors)
    return asset


def coping():
    length=17.13215
    asset=Asset(COPING,(2.20,.34,length))
    asset.box("Continuous mortar", (0,.136,0), (1.95,.316,length-.014), "mortar")
    for name, y, h, w, divisions, palette in (
        ("Bed course",.0,.191,2.014,(-.5,-.35,-.20,-.06,.086,.232,.368,.5),("stone-gray","stone","stone-gold")),
        ("Drip edge",.188,.034,2.129,(-.5,-.332,-.17,.006,.185,.34,.5),("stone-gray",)),
        ("Coping stones",.216,.124,2.20,(-.5,-.368,-.221,-.072,.075,.219,.358,.5),("stone-pale","stone","stone-gold")),
    ):
        masonry_course(asset,name,y,h,w+.015,length+.014,(-.5,.5),divisions,palette)
    return asset


def arch():
    length=15.18215
    top=3.06
    asset=Asset(ARCH,(1.85,top,length))
    face_ids=((0,1,2,3),(4,7,6,5),(0,4,5,1),(1,5,6,2),(2,6,7,3),(3,7,4,0))
    stations=[(-length/2*math.cos(math.pi*i/16),.26+2.24*math.sin(math.pi*i/16)) for i in range(17)]
    xs,ys=zip(*stations)

    def profile(z):
        return float(np.interp(z,xs,ys))

    def section(name,z0,z1,depth,lower,upper,role):
        x=depth/2
        l0,l1=lower(z0),lower(z1)
        h0,h1=upper(z0),upper(z1)
        vertices=[(-x,l0,z0),(x,l0,z0),(x,l1,z1),(-x,l1,z1),
                  (-x,h0,z0),(x,h0,z0),(x,h1,z1),(-x,h1,z1)]
        asset.add(name,vertices,face_ids,role)

    def sill(z):
        return profile(z)+.355

    for i,(left,right) in enumerate(zip(xs,xs[1:])):
        section(f"Mortared arch core {i+1}",left+.0005,right-.0005,1.51,
                lambda z:profile(z)+.031,lambda z:top-.004,"mortar")
        section(f"Radial arch stone {i+1}",left+.006,right-.006,1.85,profile,
                lambda z:sill(z)+.004,("stone-gray","stone","stone-pale","stone-gray")[i%4])
    for row in range(3):
        cuts=list(xs)
        for i in range(1,len(cuts)-1):
            cuts[i]+=(.16 if (row+i)%2 else -.16)*min(xs[i]-xs[i-1],xs[i+1]-xs[i])
        for i,(left,right) in enumerate(zip(cuts,cuts[1:])):
            lower=lambda z:sill(z)+((top-sill(z))*row/3)+.003
            upper=lambda z:sill(z)+((top-sill(z))*(row+1)/3)-.003
            section(f"Spandrel course {row+1}.{i+1}",left+.005,right-.005,1.61,lower,
                    upper,("stone-gold","stone-pale","stone","stone-gold")[(i+row)%4])
    return asset


def beam_between(asset, name, a, b, width, thickness, role):
    delta=np.subtract(b,a)
    direction=delta/np.linalg.norm(delta)
    across=np.array([1.,0.,0.])-direction*direction[0]
    if np.linalg.norm(across)<1e-8:
        across=np.array([0.,0.,1.])-direction*direction[2]
    across/=np.linalg.norm(across)
    normal=np.cross(across,direction)
    points=[]
    for end in (a,b):
        for sx,sz in ((-1,-1),(1,-1),(1,1),(-1,1)):
            points.append((np.asarray(end)+sx*width/2*across+sz*thickness/2*normal).tolist())
    asset.add(name,points,[(0,1,2,3),(4,7,6,5),(0,4,5,1),(1,5,6,2),(2,6,7,3),(3,7,4,0)],role)


def torch():
    asset=Asset(TORCH, (.19,.52,.20))
    asset.box("Stone footing", (0,.026,0), (.19,.052,.20), "stone-gray")
    asset.box("Footing iron shoe", (0,.069,-.031), (.129,.044,.113), "iron")
    asset.box("Charred oak upright", (0,.267,-.050), (.104,.425,.066), "char-wood")
    for y in (.14,.364):
        asset.box("Iron strap "+str(y), (0,y,-.049), (.121,.027,.078), "iron")
        for x in (-.040,.040):
            asset.box(f"Square rivet {x} {y}", (x,y,-.005), (.013,.013,.013), "bronze")
    asset.box("Forged cantilever", (0,.410,-.011), (.066,.054,.136), "iron")
    beam_between(asset,"Diagonal tie",(0,.222,-.030),(0,.395,.045),.037,.036,"iron")
    asset.box("Square saddle bottom", (0,.465,0), (.106,.035,.103), "iron")
    for x in (-.047,.047):
        asset.box(f"Saddle cheek {x}", (x,.500,0), (.026,.040,.100), "iron")
    return asset


def exhibit():
    asset=Asset(EXHIBIT,(1.27,1.27,.1045))
    for x in (-.552,.552):
        asset.box(f"Post {x}", (x,.596,.004), (.105,1.192,.077), "beam")
        asset.box(f"Weathered post foot {x}", (x,.040,.004), (.106,.080,.078), "char-wood")
        for y in (.579,1.104):
            for z in (-.039,.048):
                asset.box(f"Square rivet {x} {y} {z}", (x,y,z), (.025,.025,.009), "bronze")
    asset.box("Shiplap board core", (0,.845,.011), (1.080,.55,.055), "wood")
    for z in (-.019,.041):
        asset.box(f"Recessed interpreted panel {z}", (0,.842,z), (1.028,.487,.009), "sign-face")
    for y in (.573,1.117):
        asset.box(f"Framing rail {y}", (0,y,.01), (1.16,.069,.086), "beam")
    asset.box("Capping timber", (0,1.201,.009), (1.21,.09,.091), "beam")
    asset.strip("Sloped rain cap",-.635,.635,[(-.04,1.27),(.011,1.255),(.0645,1.225)],.030,"wood-light")
    return asset


def sleeping_mat():
    asset=Asset(MAT,(1.06,.014,1.82))
    asset.box("Woven rush panel", (0,.0063,0), (1.025,.0126,1.786), "woven-rush")
    for axis in (-1,1):
        asset.box(f"Bound long edge {axis}", (axis*.519,.007,0), (.022,.014,1.82), "mat-bound")
        asset.box(f"Bound short edge {axis}", (0,.007,axis*.900), (1.015,.014,.020), "mat-bound")
        for i in range(8):
            z=(i-3.5)*.222
            asset.box(f"Edge stitch {axis} {i}", (axis*.508,.0136,z), (.018,.0008,.027), "woven-rush")
    return asset


def stakes():
    asset=Asset(STAKES,(.494,1.55,.060))
    for i,x in enumerate((-.22,0,.22)):
        asset.box(f"Shaft {i}", (x,.753,0), (.037,1.506,.040), "wood" if i%2 else "beam")
        asset.box(f"Planed crown {i}", (x,1.528,0), (.031,.044,.033), "wood-light")
        for band,y in enumerate((1.18,1.25)):
            asset.box(f"Pigment binding {i}.{band}", (x,y+(i-1)*.024,0),
                      (.050,.030,.051), "marker-band")
    return asset


def reeds():
    asset=Asset(REEDS,(.62,.68,.32))
    for i in range(7):
        x=(i-3)*.07
        z=(i%2-.5)*.13
        h=.44+(i%3)*.103
        sway=.09 if i%2 else -.08
        stem_end=(x+sway,h,z)
        beam_between(asset,f"Reed stem {i}",(x,0,z),stem_end,.016,.015,"reed-blade")
        for j in range(3):
            y=h*(.41+j*.144)
            base=(x+sway*y/h,y,z)
            sign=(-1)**(j+i)
            tip=(base[0]+sign*(.081+.01*(i%3)),y+.095-j*.011,z+(-1)**i*(.044+j*.013))
            elbow=np.add(np.multiply(base,.48),np.multiply(tip,.52))
            elbow[1]+=.015
            blade(asset,f"Leaf {i}.{j}",(base,elbow,tip),"reed-young" if (i+j)%3 else "reed-blade")
        if i in (1,5):
            beam_between(asset,f"Seedhead {i}",(stem_end[0],h-.04,z),(stem_end[0]+.020,h+.018,z),.021,.018,"reed-head")
    return asset


def blade(asset,name,path,role):
    a,b,c=np.asarray(path)
    direction=c-a
    direction/=np.linalg.norm(direction)
    across=np.cross(direction,np.array([0.,1.,0.]))
    across/=np.linalg.norm(across)
    normal=np.cross(across,direction)
    points=[]
    for center,w,d in ((a,.015,.006),(b,.024,.004),(c,.004,.002)):
        for sx,sz in ((-1,-1),(1,-1),(1,1),(-1,1)):
            points.append((center+sx*w/2*across+sz*d/2*normal).tolist())
    faces=[(0,1,2,3),(8,11,10,9)]
    for start in (0,4):
        for u in range(4):
            v=(u+1)%4
            p,q,r,s=start+u,start+v,start+u+4,start+v+4
            faces.extend(((p,r,s),(p,s,q)))
    asset.add(name,points,faces,role)


def write_bbmodel(asset, path):
    boxes=[]
    occurrences=Counter()
    for part in asset.parts:
        name=part["name"]
        occurrences[name]+=1
        part_id=uuid.uuid5(uuid.NAMESPACE_URL,asset.name+"/"+name)
        if occurrences[name]>1:
            part_id=uuid.uuid5(part_id,str(occurrences[name]))
        xyz=np.array(part["vertices"])*16
        if len(xyz)==8 and len(np.unique(xyz,axis=0))==8 and all(len(np.unique(xyz[:,i]))==2 for i in range(3)):
            boxes.append({"box_uv":False,"name":name,"from":xyz.min(0).tolist(),
                          "to":xyz.max(0).tolist(),"faces":{side:{"uv":[0,0,1,1],"texture":None}
                            for side in ("north","east","south","west","up","down")},"type":"cube",
                          "uuid":str(part_id)})
        else:
            face_data={}
            for index,face in enumerate(part["faces"]):
                ids=[f"v{k}" for k in face]
                face_data[f"f{index}"]={"vertices":ids,"uv":{key:[0,0] for key in ids},"texture":None}
            boxes.append({"name":name,"type":"mesh","vertices":{f"v{k}":v.tolist() for k,v in enumerate(xyz)},
                          "faces":face_data,"origin":[0,0,0],"rotation":[0,0,0],
                          "uuid":str(part_id)})
    path.write_text(json.dumps({"meta":{"format_version":"5.0","model_format":"free","box_uv":False},
        "name":asset.name,"resolution":{"width":16,"height":16},"elements":boxes,
        "outliner":[p["uuid"] for p in boxes],"textures":[]},ensure_ascii=False),encoding="utf-8")


def prepare_white(work):
    for asset in (pier(),coping(),arch(),torch(),exhibit(),sleeping_mat(),stakes(),reeds()):
        folder=work/asset.name
        folder.mkdir(parents=True,exist_ok=True)
        write_bbmodel(asset,folder/"white.bbmodel")
        shapes=surface.Geometry()
        for part in asset.parts:
            for face in part["faces"]:
                shapes.face([part["vertices"][i] for i in face],"bfb9ae")
        output=work.parent/"white-assets"/PATHS[asset.name]
        output.parent.mkdir(parents=True,exist_ok=True)
        shapes.export(output)
        (folder/"white-mesh.json").write_text(json.dumps({"id":asset.name,"parts":asset.parts,
                "size":asset.size}),encoding="utf-8")


def paint_panel(source, base):
    for part in source["parts"]:
        if part["role"]!="sign-face":
            continue
        for f, uv in zip(part["faces"],part["uvs"]):
            xyz=np.array([part["vertices"][i] for i in f])
            if np.ptp(xyz[:,0])<.5 or np.ptp(xyz[:,1])<.25:
                continue
            uv=np.array(uv)*surface.PROP_ATLAS
            start=np.ceil(uv.min(0)).astype(int);stop=np.floor(uv.max(0)).astype(int)+1
            x,y=start;w,h=stop-start
            chart=Image.fromarray(base[y:y+h,x:x+w])
            d=ImageDraw.Draw(chart)
            d.rectangle((0,0,w-1,h-1),outline=(166,133,88),width=max(1,h//25))
            d.rectangle((2,2,w-3,max(3,h//4)),fill=(178,148,105))
            d.line([(1,h*.80),(w*.26,h*.67),(w*.50,h*.74),(w*.70,h*.53),(w-2,h*.44)],
                   fill=(102,135,128),width=max(2,h//9))
            d.line([(w*.13,h*.56),(w*.35,h*.48),(w*.53,h*.49),(w*.77,h*.34)],fill=(214,178,113),width=max(1,h//21))
            for xx, yy in ((.13,.56),(.35,.48),(.53,.49),(.77,.34)):
                rr=max(1,h//22)
                d.rectangle((xx*w-rr,yy*h-rr,xx*w+rr,yy*h+rr),fill=(205,170,103))
            if uv[xyz[:,1].argmax(),1]>uv[xyz[:,1].argmin(),1]:
                chart=chart.transpose(Image.Transpose.FLIP_TOP_BOTTOM)
            base[y:y+h,x:x+w]=np.asarray(chart)


def maps(work,assets=ASSETS,paths=PATHS,settings=None,details=paint_panel,packer=None):
    for key in assets:
        folder=work/key
        data=json.loads((folder/"white-mesh.json").read_text(encoding="utf-8"))
        asset=Asset(key,data["size"])
        asset.parts=data["parts"]
        if settings:
            surface.PROP_ATLAS,densities=settings[key]
        else:
            surface.PROP_ATLAS={PIER:1024,COPING:1024,ARCH:1024,TORCH:256,EXHIBIT:512,MAT:512,STAKES:512,REEDS:512}[key]
            densities=(360,300,260,240,220,200,180,150,120,96,72,56,44,36,30,24) if key in (TORCH,STAKES,REEDS) else (150,120,96,72,56,44,36,30,24)
        base,orm,relief,density=surface.prop_uvs(asset,densities,packer)
        source={"id":key,"parts":asset.parts,"size":asset.size,"uvPixelsPerH":density,"atlasSize":surface.PROP_ATLAS}
        if "bakeProfile" in data:
            source["bakeProfile"]=data["bakeProfile"]
        (folder/"mesh.json").write_text(json.dumps(source),encoding="utf-8")
        details(source,base)
        Image.fromarray(base).save(folder/"basecolor.png")
        Image.fromarray(orm).save(folder/"orm.png")
        np.save(folder/"relief.npy",relief)
        checker=Image.new("RGB",(surface.PROP_ATLAS,)*2,(24,29,33))
        d=ImageDraw.Draw(checker)
        occupied=np.zeros((surface.PROP_ATLAS,)*2,np.uint8)
        max_distortion=1.
        for part in asset.parts:
            for face,uv in zip(part["faces"],part["uvs"]):
                uv=np.array(uv)*surface.PROP_ATLAS
                uv1=uv.astype(int)
                mask=Image.new("1",checker.size)
                ImageDraw.Draw(mask).polygon([tuple(a) for a in uv1],fill=1)
                sample=np.asarray(mask)
                if np.any(occupied[sample]):
                    raise ValueError(f"{key} UV overlaps")
                occupied[sample]=1
                xyz=np.array([part["vertices"][i] for i in face])
                k=np.linalg.norm(np.roll(uv,-1,axis=0)-uv,axis=1)/np.linalg.norm(np.roll(xyz,-1,axis=0)-xyz,axis=1)
                max_distortion=max(max_distortion,float(max(k)/min(k)))
                d.polygon([tuple(a) for a in uv1],fill=(57,70,80),outline=(243,197,113))
        assert max_distortion<1.001
        checker.save(folder/"UV.png")
        y,x=np.indices(occupied.shape)
        shade=np.where(((x//12+y//12)%2)==0,214,64)
        shade[occupied==0]=32
        check=np.repeat(shade[:,:,None],3,axis=2).astype(np.uint8)
        Image.fromarray(check).save(folder/"checker.png")
        Image.fromarray(occupied*255).save(folder/"uv-coverage.png")
        surface.export(work.parent/"white-assets"/paths[key],[(surface.attributes(surface.prop_faces(source)),
                       (check,np.asarray(Image.open(folder/"orm.png")),np.full_like(check,(128,128,255))))])
        (folder/"UV.json").write_text(json.dumps({"density_px_per_H":density,
            "occupied_pixels_percent":round(100*float(occupied.mean()),2),"max_stretch_ratio":max_distortion,
            "overlap_pixels":0}),encoding="utf-8")


def finish(work,assets=ASSETS,paths=PATHS,runtime_sizes=None):
    for key in assets:
        folder=work/key
        baked=np.asarray(Image.open(folder/"baked-normal.png").convert("RGB"))
        source=json.loads((folder/"mesh.json").read_text(encoding="utf-8"))
        coverage_mask=np.asarray(Image.open(folder/"uv-coverage.png").filter(ImageFilter.MinFilter(3)))>0
        emission=np.asarray(Image.open(folder/"ray-hit.png").convert("RGB"))
        coverage=float((emission[coverage_mask,0]>127).mean())
        xy_delta=np.max(abs(baked[coverage_mask,:2].astype("int16")-128),axis=1)
        assert coverage>.99 and np.count_nonzero(xy_delta>2)>max(30,round(len(xy_delta)*.001)),(key,coverage)
        normal=surface.encoded_normal(np.load(folder/"relief.npy"),.36,baked)
        Image.fromarray(normal).save(folder/"normal.png")
        arr=[]
        for index,name in enumerate(("basecolor","orm","normal")):
            with Image.open(folder/(name+".png")) as image:
                image=image.convert("RGB")
                if runtime_sizes:
                    size=runtime_sizes[index]
                    image=image.resize((size,size),Image.Resampling.BOX if name=="orm" else Image.Resampling.LANCZOS)
                pixels=np.asarray(image)
            if runtime_sizes and name=="normal":
                vector=pixels.astype(np.float32)/127.5-1
                vector/=np.maximum(np.linalg.norm(vector,axis=2,keepdims=True),1e-6)
                pixels=np.rint(np.clip((vector*.5+.5)*255,0,255)).astype("uint8")
            arr.append(pixels)
        output=work.parent/"candidate-assets"/paths[key]
        output.parent.mkdir(parents=True,exist_ok=True)
        surface.export(output,[(surface.attributes(surface.prop_faces(source)),tuple(arr))])
        (folder/"bake.json").write_text(json.dumps({"atlas":list(baked.shape[:2]),"covered_fraction":coverage,
            "checked_interior_texels":len(xy_delta),"baked_xy_change_gt_2_texels":int(np.count_nonzero(xy_delta>2))}),encoding="utf-8")


if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("stage",choices=("white","maps","finish"))
    parser.add_argument("--work",type=Path,required=True)
    options=parser.parse_args()
    {"white":prepare_white,"maps":maps,"finish":finish}[options.stage](options.work)
