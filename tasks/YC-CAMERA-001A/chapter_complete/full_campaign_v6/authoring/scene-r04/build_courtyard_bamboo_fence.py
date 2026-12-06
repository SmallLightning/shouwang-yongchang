"""Rebuild the east courtyard's low bamboo fence and fit it to the surveyed yard."""
import argparse
import base64
import io
import json
import math
from pathlib import Path

import numpy as np
from PIL import Image

from build_props import Asset, GAME, finish, maps, surface, write_bbmodel
from build_road_props import join_rings, pack_charts, spin
from build_market_stall_frames import ring
from build_field_tool_rack import assemble, bent, rotation, BATCH, MAP, COLLISION, PLAN
from build_layout import lua

KEY="C-SCREEN"
PATH=Path("scene_new/layout_r02/C-SCREEN.glb")
POSITION=(96.3,.018,30.6)
YAW=-8
POSTS=(-1.485,0,1.485)
RAILS=(.208,.484)
PLACEMENT={KEY:(3,(96.3,0,30.6),POSITION,YAW)}
surface.MATERIALS.update({
    "fence-stone":((140,138,123),.93,"stone"),
    "fence-wood":((109,83,61),.88,"wood"),
    "fence-end":((145,112,80),.88,"wood"),
    "fence-cane":((145,126,94),.90,"wood"),
    "fence-pale":((161,145,113),.92,"wood"),
    "fence-dark":((124,108,84),.90,"wood"),
    "fence-moss":((118,115,74),.94,"wood"),
    "fence-rope":((162,131,86),.95,"cloth"),
})


def binding(asset,x,y,z,num):
    for k in (-1,1):
        # The two turns cross over the rail and return behind the post.
        path=[(x+.055*math.cos(t),y+k*.009+k*.014*math.sin(t),z+.051*math.sin(t))
              for t in (i*math.tau/8 for i in range(8))]
        bent(asset,f"Post lash {num}/{k:+d}",path,.0071,"fence-rope",sides=4,closed=True)


def model():
    a=Asset(KEY,(3.30,.65,.20))
    for i,x in enumerate(POSTS):
        join_rings(a,f"Ground stone sleeve {i+1}",
                   [ring(x,0,y,w,d,.012) for y,w,d in (
                       (0,.132,.152),(.025,.150,.175),(.079,.139,.162),(.097,.124,.143))],"fence-stone")
        join_rings(a,f"Hewn stake {i+1}",[ring(x,0,y,w,d,.009) for y,w,d in (
            (.081,.096,.104),(.111,.106,.108),(.56,.096,.096),(.632,.104,.101),
            (.650,.087,.090))],"fence-wood")
        a.box(f"Exposed pegged rail end {i+1}",(x,.488,.053),(.023,.026,.025),"fence-end")
        for j,y in enumerate(RAILS):
            binding(a,x,y,.022,f"{i+1}-{j+1}")
    for j,y in enumerate(RAILS):
        stations=[(-1.65,.022,.027)]
        for x in (-1.29,-.84,-.39,.11,.55,1.04,1.425):
            joint=x+(.021 if j==1 else 0)
            stations.extend(((joint-.019,.026,.030),(joint-.005,.034,.037),(joint+.013,.027,.030)))
        stations.append((1.65,.025,.026))
        spin(a,f"Continuous cane rail {j+1}",(0,y,.039),stations,
             "fence-cane",n=6,axis="X",offset=math.pi/6)
    for bay,side in enumerate((-1,1)):
        for i in range(12):
            x=side*(.116+i*.113+.007*math.sin(5*i+bay))
            width=(.043,.050,.073,.059,.055,.064)[(i+bay)%6]
            bottom=.108+.011*math.sin(i*2.71+bay)
            top=.548+.049*math.sin(i*2.04+bay*.64)
            tilt=.023*math.sin(i*4.93+1.08*bay)
            front=-.017+.009*math.cos(i*1.84+bay)
            role=(
                "fence-pale" if (i+2*bay)%5==1 else
                "fence-moss" if (i+bay)%7==3 else
                "fence-dark" if (i+bay)%6==4 else "fence-cane"
            )
            rings=[]
            for f in (0,.64,1):
                y=bottom+f*(top-bottom)
                rings.append(ring(x+tilt*f,front,y,width*(1-.09*f),.033+.004*f,.0045))
            join_rings(a,f"Split cane {bay+1}/{i+1}",rings,role)
            if (i+bay)%3==0:
                y=RAILS[i%2]
                px=x+tilt*(y-bottom)/(top-bottom)
                path=[(px+.041*math.cos(t),y+.012*math.sin(t+bay),.016+.054*math.sin(t))
                      for t in (k*math.tau/6 for k in range(6))]
                bent(a,f"Replaceable slat knot {bay+1}/{i+1}",path,.0057,"fence-rope",sides=4,closed=True)
    return a


def white(work):
    a=model()
    target=work/KEY
    target.mkdir(parents=True,exist_ok=True)
    f=target/"white.bbmodel"
    write_bbmodel(a,f)
    doc=json.loads(f.read_text(encoding="utf8"))
    buf=io.BytesIO()
    Image.new("RGB",(16,16),(216,213,206)).save(buf,"PNG")
    doc["textures"]=[{"name":"Clay","id":"0","uuid":"2d944ade-c35f-50ef-9812-63b35a7685f6",
        "width":16,"height":16,"uv_width":16,"uv_height":16,"mode":"bitmap","saved":True,
        "source":"data:image/png;base64,"+base64.b64encode(buf.getvalue()).decode("ascii")}]
    for el in doc["elements"]:
        for face in el["faces"].values():
            face["texture"]=0
    f.write_text(json.dumps(doc,ensure_ascii=False),encoding="utf8")
    (target/"white-mesh.json").write_text(json.dumps({"id":KEY,"parts":a.parts,"size":a.size,
                   "bakeProfile":(.0032,.00085,.014,.0065,.014)},ensure_ascii=False),encoding="utf8")


def paint(work):
    (work.parent/"white-assets"/PATH).parent.mkdir(parents=True,exist_ok=True)
    surface.PAD=2
    maps(work,(KEY,),{KEY:PATH.as_posix()},settings={KEY:(512,(120,108,96,86,76,68,60,54,48,42,36,29,24))},
         details=lambda *_:None,packer=pack_charts)


def contact(terrain):
    t=terrain.reshape(-1,3,3)
    q=t[:,0];b=t[:,1]-q;c=t[:,2]-q
    det=b[:,0]*c[:,2]-b[:,2]*c[:,0]
    selected=np.abs(det)>1e-9
    q,b,c,det=q[selected],b[selected],c[selected],det[selected]
    count=0
    turn=rotation(YAW)
    for stake in POSTS:
        for u in np.linspace(-.066,.066,9):
            for v in np.linspace(-.076,.076,9):
                x,y,z=np.array((stake+u,0,v))@turn+POSITION
                s=((x-q[:,0])*c[:,2]-(z-q[:,2])*c[:,0])/det
                t=(b[:,0]*(z-q[:,2])-b[:,2]*(x-q[:,0]))/det
                ok=(s>=-1e-6)&(t>=-1e-6)&(s+t<=1+1e-6)
                heights=(q[:,1]+s*b[:,1]+t*c[:,1])[ok]
                assert len(heights) and abs(max(heights)-y)<1.e-6,(x,z)
                count+=1
    return {KEY:{"contact_H":POSITION[1],"sampled_feet_points":count}}


def install_source(baseline,candidate):
    boxes=[]
    for x in POSTS:
        boxes.extend(([x,.0485,0,.150,.097,.175],[x,.366,0,.106,.568,.108]))
    boxes.extend([0,y,.039,3.3,.068,.074] for y in RAILS)
    layout=(baseline/MAP).read_text(encoding="utf8")
    lo=layout.index('{["id"]="C-SCREEN"')
    hi=layout.index(',{["id"]="C-BAMBOO"',lo)
    spec={"id":KEY,"pos":list(POSITION),"yaw":YAW,"zone":"village","scale":1,
          "path":PATH.as_posix(),"boxes":boxes}
    (candidate/MAP).write_text(layout[:lo]+lua(spec)+layout[hi:],encoding="utf8")
    plan=(baseline/PLAN).read_text(encoding="utf8")
    src,=[p for p in json.loads(plan)["placements"] if p["id"]==KEY]
    src.update(base_y=POSITION[1],collision=boxes)
    rows=plan.splitlines()
    i,=[i for i,v in enumerate(rows) if '"id":"C-SCREEN"' in v]
    rows[i]="    "+json.dumps(src,ensure_ascii=False,separators=(",",":"))+","
    path=candidate/PLAN
    path.parent.mkdir(parents=True,exist_ok=True)
    path.write_text("\n".join(rows)+"\n",encoding="utf8")
    raw=(baseline/COLLISION).read_bytes()
    marker=b'["F-FRAME"]=true}'
    assert raw.count(marker)==1
    (candidate/COLLISION).write_bytes(raw.replace(marker,b'["F-FRAME"]=true,["C-SCREEN"]=true}'))


if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("stage",choices=("white","maps","finish"))
    parser.add_argument("--work",type=Path,required=True)
    parser.add_argument("--baseline",type=Path,default=GAME)
    parser.add_argument("--output",type=Path)
    opts=parser.parse_args()
    if opts.stage=="white":
        white(opts.work)
    elif opts.stage=="maps":
        paint(opts.work)
    else:
        assert opts.output and opts.baseline.resolve()!=opts.output.resolve()
        finish(opts.work,(KEY,),{KEY:PATH.as_posix()},runtime_sizes=(512,256,256))
        assemble(opts.work,opts.baseline,opts.output,asset_id=KEY,placements=PLACEMENT,
                 measure=contact,revision="yongchangEastCourtyardFence")
        install_source(opts.baseline,opts.output)
