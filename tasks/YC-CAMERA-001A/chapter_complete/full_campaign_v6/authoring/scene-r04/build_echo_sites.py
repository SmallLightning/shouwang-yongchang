"""Make the fitted physical details that the four village echoes describe."""

import argparse
from io import BytesIO
import json
import math
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw

from build_props import Asset, finish, maps, surface, write_bbmodel
from build_road_props import join_rings, pack_charts, spin


surface.MATERIALS.update({
    "echo-oak": ((111, 85, 57), .93, "wood"),
    "echo-oak-edge": ((133, 102, 67), .94, "wood"),
    "echo-rope": ((178, 147, 98), .97, "cloth"),
    "echo-threshold": ((150, 143, 125), .95, "stone"),
    "echo-swept": ((165, 155, 137), .83, "stone"),
    "echo-foundation": ((133, 129, 110), .97, "stone"),
    "echo-groove": ((88, 84, 72), .98, "stone"),
    "echo-line-cord": ((123, 108, 84), .96, "cloth"),
    "echo-bridge": ((167, 163, 151), .93, "stone"),
    "echo-bridge-edge": ((156, 153, 142), .93, "stone"),
    "echo-mortar": ((122, 120, 105), .97, "stone"),
})


def tube(asset, name, points, radius, material, ends=None):
    points = np.asarray(points)
    rings = []
    for i, point in enumerate(points):
        axis = surface.unit(points[min(i+1,len(points)-1)]-points[max(i-1,0)])
        hint = (0, 1, 0) if abs(axis[1]) < .9 else (0, 0, 1)
        across = surface.unit(np.cross(axis,hint))
        along = np.cross(axis,across)
        r = ends if ends and i == len(points)-1 else radius
        rings.append([point + r*(across*math.cos(a) + along*math.sin(a))
                      for a in np.linspace(0, math.tau, 8, endpoint=False)])
    join_rings(asset, name, rings, material)


def mooring():
    asset = Asset("echo-mooring", (1.16, .501, 1.43))
    spin(asset,"Pier cleat continuous oak tenon",(0,0,0),
         [(0,.111,.115),(.045,.112,.116),(.074,.097,.102),(.367,.093,.099),
          (.408,.126,.126),(.464,.122,.122),(.495,.098,.101)],
         "echo-oak",8,offset=math.pi/8)
    spin(asset,"Worked cleat horn with rounded tips",(0,.397,0),
         [(-.172,.024,.020),(-.161,.034,.028),(-.069,.035,.031),
          (.069,.035,.031),(.161,.034,.028),(.172,.024,.020)],"echo-oak-edge",8,"Z")
    angles=np.linspace(-.20, math.tau*2+.35, 28)
    tube(asset,"Doubled working rope around neck",
         [(.106*math.cos(a),.231+i*.00335,.109*math.sin(a))
          for i,a in enumerate(angles)],.018,"echo-rope")
    tube(asset,"Hitch crossing and weighted tail",
         [(.103,.267,.050),(.095,.317,.094),(.067,.339,.129),(.021,.306,.137),
          (-.017,.255,.128),(.015,.234,.150),(.080,.195,.165),(.135,.112,.140),
          (.184,.034,.104),(.245,.018,.085),(.306,.018,.101),(.362,.018,.137)],
         .018,"echo-rope",.013)
    # DockBerth.skiffBow transformed into the cleat's .82 scale placement.
    tie=np.array((-.101,.294,-.080))
    bow=(np.array((51.47,.390,51.18))-np.array((52.10,.035,52.20)))/.82
    points=[tie+(bow-tie)*t-np.array((0,.107*4*t*(1-t),0)) for t in np.linspace(0,1,13)]
    tube(asset,"Slack mooring lead to the existing skiff bow",points,.0135,"echo-rope")
    return asset


def stone(asset,name,outline,bottom,top,bevel,role):
    outline=np.asarray(outline,dtype=float)
    center=outline.mean(0)
    rings=[]
    for t,inset in ((0,.08),(.17,0),(.82,0),(1,bevel)):
        points=outline*(1-inset)+center*inset
        rings.append([(x,bottom+(top(x,z)-bottom)*t,z) for x,z in points])
    join_rings(asset,name,rings,role)


def rect(x0,x1,z0,z1,inset):
    return [(x0+inset,z0),(x1-inset,z0),(x1,z0+inset),(x1,z1-inset),
            (x1-inset,z1),(x0+inset,z1),(x0,z1-inset),(x0,z0+inset)]


def threshold():
    asset=Asset("echo-threshold",(1.70,.054,.235))
    xs=(-.849,-.76,-.52,-.27,0,.29,.56,.76,.849)
    heights=(.012,.017,.013,.006,.003,.006,.013,.017,.014)
    rings=[]
    for x,y in zip(xs,heights):
        edge=.008 if abs(x)>.84 else 0
        rings.append([(x,h,z)
                      for h,z in ((-.03,-.094+edge),(-.023,-.102+edge),(y-.005,-.102+edge),
                                  (y,-.091+edge),(y+.003,.093-edge),(y-.002,.106-edge),
                                  (-.023,.106-edge),(-.03,.098-edge))])
    join_rings(asset,"Continuous sill with worn centre",rings,"echo-swept")
    return asset


def foundation():
    asset=Asset("echo-foundation",(.92,.247,.47))
    # The line groove is flanked by two differently worn tooling faces.
    side_a=[(-.44,-.16),(-.38,-.224),(.32,-.222),(.445,-.159),(.458,-.010),(-.438,-.01)]
    side_b=[(-.438,.010),(.458,.010),(.41,.169),(.33,.224),(-.34,.228),(-.45,.157)]
    stone(asset,"Weathered datum west shoulder",side_a,-.022,lambda x,z:.229+.023*x,.075,"echo-foundation")
    stone(asset,"Weathered datum east shoulder",side_b,-.021,lambda x,z:.224+.019*x,.075,"echo-foundation")
    stone(asset,"Recessed ink groove backing",rect(-.417,.426,-.038,.037,.008),-.025,
          lambda x,z:.182+.021*x,.08,"echo-groove")
    tube(asset,"Waxed marking cord seated in groove",
         [(-.410,.189,-.004),(-.26,.192,-.001),(0,.198,.001),(.276,.205,.005),(.421,.209,.006)],
         .006,"echo-line-cord")
    for x in (-.262,.276):
        tube(asset,f"Scribed alignment mark at {x:g}",
             [(x,.223+x*.021,-.086),(x,.222+x*.021,-.034)],.006,"echo-groove")
    return asset


def bridge():
    asset=Asset("echo-bridge-joint",(.78,.172,.43))
    # This rake was sampled on the installed deck at local Z=7.4 H.
    def height(x,z):
        return -.33575*z + .0035
    west=[(-.397,-.15),(-.342,-.202),(-.056,-.203),(-.005,-.174),(.011,-.03),
          (-.012,.028),(.001,.098),(-.026,.186),(-.342,.201),(-.396,.154)]
    east=[(.023,-.175),(.055,-.204),(.332,-.203),(.383,-.155),(.386,.152),(.347,.201),
          (.036,.197),(.015,.108),(.001,.032),(.028,-.028)]
    stone(asset,"Upstream fitted cap",west,-.100,height,.02,"echo-bridge")
    stone(asset,"Downstream fitted cap",east,-.100,lambda x,z:height(x,z)+.0007,.022,"echo-bridge-edge")
    stone(asset,"Tapered mortar in hairline",rect(-.032,.048,-.181,.175,.009),-.100,
          lambda x,z:height(x,z)-.002,.1,"echo-mortar")
    return asset


BUILDERS={"echo-mooring":mooring,"echo-threshold":threshold,
          "echo-foundation":foundation,"echo-bridge-joint":bridge}
PATHS={key:f"scene_new/echoes/{key}.glb" for key in BUILDERS}


def bridge_deck_sample():
    # Transfer the surface textures from the original pavers at the exact fitted location.
    model=surface.GLB(Path(__file__).resolve().parents[2]/"scene_new/main-bridge-on-runtime-axis.glb")
    primitive=model.d["meshes"][0]["primitives"][0]
    a=primitive["attributes"]
    indices=model.read(primitive["indices"]).reshape(-1,3)
    faces=model.read(a["POSITION"])[indices]
    candidates=np.all((faces[:,:,1]>.8)&(faces[:,:,1]<2.5),axis=1)
    candidates&=(faces[:,:,2].min(1)<7.62)&(faces[:,:,2].max(1)>7.18)
    candidates&=(faces[:,:,0].min(1)<1.59)&(faces[:,:,0].max(1)>.76)
    uv=model.read(a["TEXCOORD_0"])[indices[candidates]]
    faces=faces[candidates]
    pbr=model.d["materials"][0]["pbrMetallicRoughness"]

    def load_texture(name):
        i=pbr[name]["index"]
        image=model.d["images"][model.d["textures"][i]["source"]]
        view=model.d["bufferViews"][image["bufferView"]]
        start=view.get("byteOffset",0)
        return np.asarray(Image.open(BytesIO(model.buf[start:start+view["byteLength"]])).convert("RGB"))

    images=[load_texture("baseColorTexture"),load_texture("metallicRoughnessTexture")]
    return faces,uv,images


def fit_bridge_maps(work):
    folder=work/"echo-bridge-joint"
    model=json.loads((folder/"mesh.json").read_text(encoding="utf-8"))
    faces,coords,textures=bridge_deck_sample()
    names=("basecolor","orm")
    target=[np.asarray(Image.open(folder/(name+".png")).convert("RGB")).copy() for name in names]
    size=target[0].shape[0]
    total=0
    for part in model["parts"]:
        for face,uv in zip(part["faces"],part["uvs"]):
            xyz=np.asarray(part["vertices"])[face,:]
            if xyz[:,1].max()<-.093 or np.ptp(xyz[:,0])<.014 or np.ptp(xyz[:,2])<.014:
                continue
            if np.max(np.abs(xyz[:,1]+.33575*xyz[:,2]-.0035))>.020:
                continue
            uv=np.array(uv)*size
            mask=Image.new("1",(size,size))
            ImageDraw.Draw(mask).polygon([tuple(p) for p in uv],fill=1)
            rows,cols=np.nonzero(np.asarray(mask))
            points=np.column_stack([cols+.5,rows+.5,np.ones(len(cols))])
            projection=np.linalg.lstsq(np.column_stack((uv,np.ones(len(uv)))),xyz,rcond=None)[0]
            fitted=points@projection
            world=fitted[:,[0,2]]+[1.18,7.4]
            best=np.full(len(cols),-np.inf)
            mapped=np.zeros((len(cols),2))
            for tri,texture in zip(faces,coords):
                cross=tri[:,[0,2]]
                basis=(cross[1:]-cross[0]).T
                if abs(np.linalg.det(basis))<1e-8:
                    continue
                weights=(world-cross[0])@np.linalg.inv(basis).T
                hit=(weights.min(1)>=-.0001)&(weights.sum(1)<=1.0001)
                y=tri[0,1]+weights@(tri[1:,1]-tri[0,1])
                hit&=(y>best)&(abs(y-(1.63444+fitted[:,1]))<.021)
                mapped[hit]=texture[0]+weights[hit]@(texture[1:]-texture[0])
                best[hit]=y[hit]
            good=np.isfinite(best)
            if not any(good):
                continue
            # Leave the incised center dark, but match all exterior stone to the surrounding deck.
            crack=np.clip((.045-abs(fitted[good,0]-.006))/.027,0,1)
            amount=(1-crack*.69)[:,None] if part["role"]=="echo-mortar" else (1-crack*.23)[:,None]
            for atlas,source in zip(target,textures):
                yy,xx=source.shape[:2]
                ix,iy=np.clip((mapped[good]*[xx,yy]).astype(int),0,[xx-1,yy-1]).T
                patch=atlas[rows[good],cols[good]]
                atlas[rows[good],cols[good]]=np.rint(amount*source[iy,ix]+(1-amount)*patch).astype("uint8")
            total+=int(good.sum())
    assert total>500, "Bridge joint did not project to the original stone surface"
    for name,atlas in zip(names,target):
        Image.fromarray(atlas).save(folder/(name+".png"))


def white(work):
    (work.parent/"white-assets/scene_new/echoes").mkdir(parents=True, exist_ok=True)
    for key,builder in BUILDERS.items():
        asset=builder()
        folder=work/key
        folder.mkdir(parents=True,exist_ok=True)
        write_bbmodel(asset,folder/"white.bbmodel")
        data={"id":key,"size":asset.size,"parts":asset.parts,
              "bakeProfile":(.00155,.00062,.018,.0038,.0075)}
        (folder/"white-mesh.json").write_text(json.dumps(data),encoding="utf-8")


if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("stage",choices=("white","maps","finish"))
    parser.add_argument("--work",type=Path,required=True)
    args=parser.parse_args()
    if args.stage=="white":
        white(args.work)
    elif args.stage=="maps":
        densities=(560,480,420,360,310,270,230,185,145,115,90)
        maps(args.work,BUILDERS,PATHS,{key:(512,densities) for key in BUILDERS},
             lambda source,base:None,pack_charts)
        fit_bridge_maps(args.work)
    else:
        finish(args.work,BUILDERS,PATHS)
