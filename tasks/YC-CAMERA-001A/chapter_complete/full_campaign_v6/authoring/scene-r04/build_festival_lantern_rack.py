"""Build the spare dragon-lantern section and the wooden rack that supports it."""
import argparse
import base64
from collections import Counter
import io
import json
import math
from pathlib import Path

from PIL import Image

from build_props import Asset, beam_between, finish, maps, np, surface, write_bbmodel
from build_road_props import pack_charts
from build_roof_flues import export_white

KEY = "festival-lantern-rack"
MODEL = Path("scene_new/73-festival-frame-color.glb")
HEIGHT = .452
SIDES = 14
surface.MATERIALS.update({
    "rack-oak": ((111, 78, 51), .89, "wood"),
    "rack-edge": ((143, 104, 69), .91, "wood"),
    "rack-bamboo": ((184, 138, 80), .91, "wood"),
    "rack-rope": ((99, 66, 43), .97, "cloth"),
    "rack-silk-painted": ((157, 47, 36), .94, "cloth"),
})


def shell(asset, name, stations, thickness, role, arc=None):
    angles = np.linspace(-math.pi, math.pi, SIDES, endpoint=False) if arc is None else np.radians(arc)
    vertices = []
    for t in (0, thickness):
        for z, x, h in stations:
            vertices.extend(((x-t)*math.cos(a), HEIGHT+(h-t)*math.sin(a), z) for a in angles)
    n = len(angles)
    half = n*len(stations)
    outside, inside, ends = [], [], []
    for i in range(n if arc is None else n-1):
        j = (i+1)%n
        for k in range(len(stations)-1):
            a,b,c,d=k*n+i,k*n+j,(k+1)*n+j,(k+1)*n+i
            outside.append((a,b,c,d))
            inside.append(tuple(v+half for v in (d,c,b,a)))
        a,b=half-n+i,half-n+j
        ends.extend(((i,i+half,j+half,j),(a,b,b+half,a+half)))
    if arc is not None:
        assert len(stations) == 2
        ends.extend(((0,n,n+half,half),(n-1,n-1+half,2*n-1+half,2*n-1)))
    asset.add(name, vertices, outside+inside+ends, role)


def build():
    asset = Asset(KEY, (.4435,.66274,1.2866))
    for z in (-.515,.515):
        for side in (-1,1):
            x0,x1=side*.155,side*.112
            asset.box("Square oak foot "+str((side,z)), (x0,.022,z), (.072,.044,.089),"rack-oak")
            beam_between(asset,"Splayed oak leg "+str((side,z)),(x0,.034,z),(x1,.217,z),.06,.076,"rack-oak")
            asset.box("Exposed trestle tenon "+str((side,z)),(x1,.22,z+math.copysign(.048,z)),(.078,.065,.028),"rack-edge")
        asset.box("Trestle stretcher "+str(z),(0,.101,z),(.276,.033,.060),"rack-edge")
        asset.box("Wooden cradle bearing "+str(z),(0,.236,z),(.325,.047,.094),"rack-edge")
        shell(asset,"Hollowed cradle saddle "+str(z),[(z-.041,.209,.208),(z+.041,.209,.208)],.036,"rack-oak",arc=range(-158,-21,17))
    for side in (-1,1):
        x=side*.114
        asset.box("Longitudinal rack rail "+str(side),(x,.209,0),(.056,.057,1.204),"rack-edge")
        ends=(.110,.208) if side>0 else (.208,.110)
        beam_between(asset,"Diagonal side brace "+str(side),(x,ends[0],-.536),(x,ends[1],.536),.037,.042,"rack-oak")
        for z0 in (-.535,.535):
            z1=z0+math.copysign(.070,z0)
            beam_between(asset,"Diagonal retaining tie "+str((side,z0)),(side*.19,.278,z0),(side*.170,.401,z1),.012,.013,"rack-rope")

    profile=[(z,r,r) for z,r in ((-.620,.171),(-.545,.177),(-.30,.187),(0,.192),
                                (.30,.187),(.545,.177),(.620,.171))]
    shell(asset,"Continuous silk lantern shell",profile,.010,"rack-silk-painted")
    for z,x,y in profile:
        if abs(z) == .545:
            continue
        shell(asset,"Split bamboo hoop "+str(z),[(z-.016,x+.009,y+.009),(z+.016,x+.009,y+.009)],.014,"rack-bamboo")
        for angle in (-.55,.67,2.48,3.66):
            center=(math.cos(angle)*(x+.010),HEIGHT+math.sin(angle)*(y+.010),z)
            asset.box("Lashing across hoop "+str((z,angle)),center,(.014,.016,.035),"rack-rope")
    for end in (-1,1):
        for j,row in enumerate((-.052,.052)):
            asset.box("Exposed end bamboo brace "+str((end,j)), (0,HEIGHT+row,end*.606),(.314,.019,.018),"rack-bamboo")

    points=np.array([p for part in asset.parts for p in part["vertices"]])
    spans=np.ptp(points,axis=0)
    assert abs(points[:,1].min())<1e-8 and np.all(spans <= asset.size),spans
    for part in asset.parts:
        counts=Counter(tuple(sorted((face[i-1],x))) for face in part["faces"] for i,x in enumerate(face))
        assert set(counts.values()) == {2},part["name"]
    return asset


def paint_wave(source, colors):
    atlas=surface.PROP_ATLAS
    for part in source["parts"]:
        if part["name"]!="Continuous silk lantern shell":
            continue
        for i,(indices,uv) in enumerate(zip(part["faces"],part["uvs"])):
            xyz=np.array([part["vertices"][i] for i in indices])
            chart=np.asarray(uv)*atlas
            start=np.maximum(0,np.floor(chart.min(0))).astype(int)
            end=np.minimum(atlas,np.ceil(chart.max(0))+1).astype(int)
            x0,y0=start
            x1,y1=end
            area=colors[y0:y1,x0:x1]
            if i>=6*SIDES:
                area[:]=np.rint(area * (.65 if i<12*SIDES else .81))
                continue
            yy,xx=np.mgrid[y0:y1,x0:x1]
            points=np.stack((xx+.5,yy+.5),axis=-1)-chart[0]
            axes=np.stack((chart[1]-chart[0],chart[3]-chart[0]),axis=0)
            local=points@np.linalg.inv(axes)
            world=xyz[0]+local[:,:,:1]*(xyz[1]-xyz[0])+local[:,:,1:]*(xyz[3]-xyz[0])
            phase=2*math.pi*world[:,:,2]/.42
            dy=world[:,:,1]-HEIGHT
            crest=.034*np.sin(phase)+.008*np.sin(2*phase+.8)
            strength=np.clip((.026-np.abs(dy-crest))*180,0,1)
            strength*=np.clip((.632-np.abs(world[:,:,2]))*220,0,1)
            grain=(area.mean(axis=-1,keepdims=True)-83)*.29
            gold=np.clip(np.array((198,137,61))+grain,0,255)
            area[:]=np.rint(area*(1-strength[:,:,None])+gold*strength[:,:,None]).astype("uint8")


def prepare(work):
    asset=build()
    folder=work/KEY
    folder.mkdir(parents=True,exist_ok=True)
    project_file=folder/"white.bbmodel"
    write_bbmodel(asset,project_file)
    project=json.loads(project_file.read_text(encoding="utf8"))
    tile=io.BytesIO()
    Image.new("RGB",(16,16),(211,205,192)).save(tile,format="PNG")
    project["textures"]=[{"id":"0","name":"Neutral workshop clay","width":16,"height":16,
       "uv_width":16,"uv_height":16,"mode":"bitmap","saved":True,"uuid":"50afcf50-2a8f-52d4-adc4-8d4730485213",
       "source":"data:image/png;base64,"+base64.b64encode(tile.getvalue()).decode()}]
    for element in project["elements"]:
        for face in element["faces"].values():
            face["texture"]=0
        element.setdefault("origin",[0,0,0])
    project_file.write_text(json.dumps(project,ensure_ascii=False),encoding="utf8")
    (folder/"white-mesh.json").write_text(json.dumps({"id":KEY,"size":asset.size,"parts":asset.parts,
        "bakeProfile":(.0015,.00055,.009,.0018,.0056)}),encoding="utf8")
    target=work.parent/"white-assets"/MODEL
    target.parent.mkdir(parents=True,exist_ok=True)
    export_white(asset,target)


def unwrap(work):
    white=work.parent/"white-assets"/MODEL
    original=white.read_bytes()
    checker=work.parent/"checker-assets"/MODEL
    checker.parent.mkdir(parents=True,exist_ok=True)
    maps(work,(KEY,),{KEY:MODEL},{KEY:(768,(270,240,212,186,162,140,128,110,92))},paint_wave,pack_charts)
    checker.write_bytes(white.read_bytes())
    white.write_bytes(original)


if __name__=="__main__":
    cli=argparse.ArgumentParser(description=__doc__)
    cli.add_argument("step",choices=("white","maps","finish"))
    cli.add_argument("--work",type=Path,required=True)
    args=cli.parse_args()
    if args.step=="finish":
        finish(args.work,(KEY,),{KEY:MODEL},runtime_sizes=(512,256,512))
    else:
        {"white":prepare,"maps":unwrap}[args.step](args.work)
