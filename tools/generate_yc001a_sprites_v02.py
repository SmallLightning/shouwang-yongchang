"""Render the JPEG-directed YC-001A v02 with the v01 orthographic sprite renderer."""
from __future__ import annotations

import argparse
import math

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

import generate_yc001a_sprites as core

SEED = 2501102
OUTPUT = core.ROOT / "assets" / "yc-001a-v02"
SPAN = (.36, 6.03, -2.62, -.72)
BRIDGE_BASE, BRIDGE_RISE = .05, 1.62
MAIN = (-5.62, -3.12, -1.83, -.89)
WEST = (-8.05, -.76, -5.94, 1.65)
TREE_X, TREE_Y = -.34, -3.32
RNG = core.RNG
BASE_MESH = core.Mesh


class SunlitMesh(BASE_MESH):
    def face(self, points, color):
        at = len(self.polygons)
        super().face(points, color)
        if len(self.polygons) == at:
            return
        geometry, rgb = self.polygons[-1]
        self.polygons[-1] = (geometry, tuple(min(255, round(v*s)) for v,s in zip(rgb,(1.065,1.024,.95))))


def plank_wall(mesh, x, y, z, width, height):
    mesh.box(x,y,z,width,.042,height,"514737")
    for i in range(math.ceil(width/.171)):
        start = x + i*.171
        mesh.box(start,y+.039,z,min(.160,x+width-start),.024,height,core.muted("8d6648",.20))


def townhouse():
    x0,y0,x1,y1 = MAIN
    w,d = x1-x0,y1-y0
    mesh = SunlitMesh()
    mesh.box(x0-.081,y0-.087,0,w+.162,d+.18,.16,"b3a58b")
    mesh.box(x0,y0,.155,w,d,3.032,"e5dbc2")
    for r in range(3):
        for i in range(math.ceil(w/.29)):
            x=x0+i*.29+(r%2)*.11
            if x+.03<x1:
                mesh.box(x,y1,.035+r*.075,min(.267,x1-x),.032,.063,core.muted("aaa18a",.12))
    plank_wall(mesh,x0+.14,y1+.002,.26,w-.28,1.35)
    for x in (x0+.16,x0+1.15,x0+2.40,x1-.19):
        mesh.box(x,y1+.024,.21,.117,.158,1.62,"6b4934")
    core.window(mesh,x0+.29,y1+.066,.68,.66,.70)
    core.window(mesh,x0+1.39,y1+.065,.22,.85,1.42,door=True)
    core.window(mesh,x0+2.65,y1+.066,.65,.71,.80)
    core.window(mesh,x1+.01,y0+.52,.78,.70,.73,side=True)
    mesh.box(x0+.09,y1+.004,1.77,w-.18,.151,.13,"7b5437")
    core.roof(mesh,x0+.18,y1-.29,w-.36,.58,1.89)
    plank_wall(mesh,x0+.20,y1+.003,2.21,w-.40,.67)
    for x in (x0+.27,x0+1.57,x0+2.84):
        core.window(mesh,x,y1+.062,2.28,.59,.50)
    core.window(mesh,x1+.008,y0+.67,2.19,.72,.53,side=True)
    for z in (2.13,3.01):
        mesh.box(x0-.01,y1+.009,z,w+.02,.102,.084,"8a684b")
        mesh.box(x1+.002,y0,z,.089,d,.066,"8b6a49")
    eave = 3.23
    mid = (y0+y1)*.5
    mesh.face([(x1,y0,eave-.03),(x1,y1,eave-.03),(x1,mid,3.91)],"ece1c8")
    mesh.box(x1-.02,mid-.047,eave-.084,.047,.099,.63,"a28161")
    core.roof(mesh,x0,y0,w,d,eave)
    mesh.box(x0+1.36,y1+.062,.015,.93,.35,.083,"b0a38c")
    mesh.box(x0+1.44,y1+.078,.094,.77,.22,.074,"c9b99e")
    core.lantern(mesh,x1-.43,y1+.30,1.17)
    for x,y in ((x0+.22,y1+.25),(x1-.22,y1+.28)):
        mesh.box(x-.10,y-.082,.008,.204,.171,.18,"936246")
        mesh.box(x-.116,y-.094,.163,.234,.199,.046,"ad7a58")
        for _ in range(12):
            scale=RNG.uniform(.035,.074)
            mesh.box(x+RNG.uniform(-.11,.11),y+RNG.uniform(-.10,.10),
                     .179+RNG.uniform(.01,.10),scale,scale,RNG.uniform(.04,.15),
                     RNG.choice(("657948","71834c","839450","a29e5c")))
    return mesh


def willow():
    mesh = SunlitMesh()
    x,y = TREE_X,TREE_Y
    mesh.box(x-.11,y-.10,0,.22,.19,1.83,"7e664a")
    mesh.box(x-.093,y-.076,1.35,.162,.164,.66,"8d7755")
    for dx,dy,z in ((-.22,.18,1.39),(.19,.02,1.51),(.06,-.19,1.62),(-.15,-.19,1.49)):
        mesh.box(x+dx-.066,y+dy-.06,z,.14,.13,.60,"87764e")
    cells={}
    palette=("718c43","7a9749","94a958","a6b566","8a9c4c","607c3f")
    step=.145
    for cx,cy,cz,wx,wy,h in ((-.49,.03,2.24,.62,.57,.45),(.45,.24,2.17,.62,.62,.39),
                            (.28,-.47,2.32,.57,.54,.42),(-.31,-.46,2.38,.60,.52,.39),
                            (.06,.02,2.60,.59,.56,.42),(.06,.49,2.22,.43,.56,.40)):
        for i in range(math.floor((cx-wx)/step), math.ceil((cx+wx)/step)+1):
            for j in range(math.floor((cy-wy)/step), math.ceil((cy+wy)/step)+1):
                for k in range(math.floor((cz-h)/step), math.ceil((cz+h)/step)+1):
                    distance=((i*step-cx)/wx)**2+((j*step-cy)/wy)**2+((k*step-cz)/h)**2
                    if distance<RNG.uniform(.78,1.09):
                        cells[i,j,k]=RNG.choice(palette)
    for i,j in sorted({(i,j) for i,j,k in cells}):
        floor = min(k for xx,yy,k in cells if xx==i and yy==j)
        if (i/7.4)**2+(j/7.6)**2>.34 and RNG.random()<.73:
            strand=RNG.randint(2,7)
            for k in range(floor-strand,floor):
                cells[i,j,k]=RNG.choice(palette[:5])
    for (i,j,k),color in sorted(cells.items()):
        if all(coord in cells for coord in ((i+1,j,k),(i,j+1,k),(i,j,k+1))):
            continue
        mesh.box(x+i*step,y+j*step,k*step,step,step,step,core.muted(color,.071))
    return mesh


def height(x):
    t=(x-SPAN[0])/(SPAN[1]-SPAN[0])
    return BRIDGE_BASE+4*BRIDGE_RISE*max(0,t*(1-t))


def move(mesh, dy):
    delta=np.array([0,dy,0])
    mesh.polygons=[(points+delta,color) for points,color in mesh.polygons]
    return mesh


def scenery(shadows):
    left,top,right,bottom=core.GROUND_BOX
    scale=core.SCALE
    sx=np.arange(left,right,1/scale)[None,:]
    sy=np.arange(top,bottom,1/scale)[:,None]
    x=(29*sx+27*sy)/1642
    y=(-20*sx+38*sy)/1642
    canal=(x>.47)&(x<5.91)
    edge=np.minimum(abs(x-.48),abs(x-5.9))
    wave=np.sin(y*6.3+x*3.6+np.cos(y*2.2)*.54)
    light=13*np.exp(-edge*1.06)+4.1*np.sin(y*.71)+2.1*wave+1.75*np.cos(x*12.9-y*4)
    light-=18*np.exp(-((x-3.18)/1.60)**2-((y+1.40)/.85)**2)
    light-=11*np.exp(-((x-3.58)/.62)**2-((y-5.69)/.97)**2)
    turf=5.1*np.sin(x*.7+y*.54)+3.0*np.cos(x*3.1-y*.8)+1.9*np.sin(y*4.7+x*5.1)
    turf+=np.random.default_rng(SEED).uniform(-.66,.66,turf.shape)
    color=np.stack((np.where(canal,38+.44*light,126+turf),np.where(canal,105+light,142+turf),
                    np.where(canal,100+.85*light,94+turf*.73),np.full_like(turf,255)),axis=-1)
    base=Image.fromarray(np.clip(color,0,255).astype(np.uint8))
    overlay=Image.new("RGBA",base.size)
    draw=ImageDraw.Draw(overlay)

    def image_point(x,y,z=0):
        u,v=core.project(x,y,z)
        return round((u-left)*scale),round((v-top)*scale)

    for _ in range(470):
        x0=RNG.uniform(.60,5.68)
        y0=RNG.uniform(-30,30)
        length=RNG.uniform(.038,.33)
        if x0+length<5.78:
            draw.line((image_point(x0,y0,-.23),image_point(x0+length,y0,-.23)),
                      fill=(159,186,143,RNG.randint(12,57)),width=RNG.choice((1,2,2,3)))
    base=Image.alpha_composite(base,overlay)
    paving=SunlitMesh()
    stone=("bfb7a1","c8c0a8","beb39a","c8bba2","cfc6af","b4afa0","c5ba9f")
    paths=((-9.4,.454,-4.58,6.94),(5.91,9.50,-5.65,5.86),(-9.42,-8.57,-11.8,-4.58))
    for x0,x1,y0,y1 in paths:
        for row in range(math.ceil((y1-y0)/.42)):
            low=y0+row*.42+.013
            high=min(y1,y0+(row+1)*.42-.009)
            x=x0-RNG.uniform(.05,.46)
            while x<x1:
                length=RNG.uniform(.36,1.01)
                a,b=max(x+.012,x0),min(x+length-.013,x1)
                if b-a>.036 and high-low>.032:
                    core.tile(paving,a,b,low,high,RNG.uniform(.004,.015),core.muted(RNG.choice(stone),.066))
                x+=length
    for i in range(-54,62):
        y=i*.37
        for x in (.414,5.90):
            paving.box(x,y+.013,-.027,.093,.334,.075,core.muted("b3ac96",.08))
        for j in range(2):
            paving.box(.445,y+.016+(j%2)*.045,-.237+j*.107,.056,.300,.093,core.muted("908e77",.15))
    for x,y in ((-.15,2.54),(.28,2.63),(.17,5.58),(-.27,6.20),(-.72,-4.41),
                (-5.81,-1.53),(-7.95,2.0),(-8.8,4.48),(5.98,1.31),(5.98,-3.42),(5.99,4.79)):
        for _ in range(21):
            width=RNG.uniform(.028,.099)
            paving.box(x+RNG.uniform(-.14,.17),y+RNG.uniform(-.27,.27),.011,width,width*.86,
                       RNG.uniform(.045,.24),core.muted(RNG.choice(("78904c","869d55","929e60","668448")),.12))
    layers,_=core.raster(paving,core.GROUND_BOX,base)
    shade=Image.new("L",layers.size)
    shadows_draw=ImageDraw.Draw(shade)
    for mesh in shadows:
        for points,_ in mesh.polygons:
            x,y,z=points.T
            px,py=core.project(x+.31*z,y+.48*z)
            shadows_draw.polygon(list(zip((px-left).tolist(),(py-top).tolist())),fill=103)
    dark=Image.new("RGBA",layers.size,(49,58,46))
    dark.putalpha(shade.filter(ImageFilter.GaussianBlur(2.6)))
    return Image.alpha_composite(layers,dark)


def export(folder):
    core.Mesh=SunlitMesh
    core.BRIDGE=SPAN
    core.bridge_height=height
    RNG.seed(SEED)
    folder.mkdir(parents=True,exist_ok=True)
    main=townhouse()
    west=core.house(WEST,False)
    tree=willow()
    span,rail=core.bridge()
    dock=move(core.dock(),-1.10)
    craft=move(core.boat(),-1.10)
    for i in range(4):
        x=-.18+i*.163
        z=.043-i*.036
        for j in range(5):
            dock.box(x,3.63+j*.26,-.20,.181,.245,z+.20,core.muted("bbb198",.068))
    for x,y in ((.53,3.61),(2.44,4.84)):
        dock.box(x,y,-.08,.12,.123,.46,"8f6948")
        dock.box(x-.015,y-.008,.369,.149,.142,.037,"ba8b5c")

    ground=scenery((main,west,tree,span,dock))
    layers=[("ground", "ENV-001_ground_v02.png", core.GROUND_BOX, None, -200000)]
    ground.save(folder/layers[0][1])
    for key,stem,mesh,bounds,order in (
        ("span","stone-span",span,None,-180000),
        ("house-west","house-west",west,WEST,None),
        ("house-quay","house-quay",main,MAIN,None),
        ("tree","tree",tree,(TREE_X-.21,TREE_Y-.20,TREE_X+.23,TREE_Y+.22),None),
        ("pier","pier",dock,(-.18,3.57,2.65,5.00),None),
        ("boat","boat",craft,(3.17,4.64,4.16,6.86),None),
        ("rail","stone-rail",rail,(SPAN[0],SPAN[3]-.15,SPAN[1],SPAN[3]+.05),None),
    ):
        image,box=core.raster(mesh)
        name=f"ENV-001_{stem}_v02.png"
        image.save(folder/name)
        layers.append((key,name,box,bounds,order))
    hero_box=(-17,-36,18,13)
    layers.append(("hero","../yc-001a/CHAR-001_quay-traveller_v01.png",hero_box,None,None))

    manifest=[
        "-- Generated by tools/generate_yc001a_sprites_v02.py",
        "return {",
        "  projection = {" + ", ".join(map(str,core.PROJECTION)) + "},",
        "  bridge = {" + ", ".join(map(str,SPAN)) + "},",
        f"  bridgeBase = {BRIDGE_BASE},",
        f"  bridgeRise = {BRIDGE_RISE},",
        "  layers = {",
    ]
    for key,file,box,bounds,order in layers:
        x,y,right,bottom=box
        fields=[f'name = "{key}"',f'file = "{file}"',f'left = {x}',f'top = {y}',f'width = {right-x}',f'height = {bottom-y}']
        if bounds:
            fields.append("bounds = {" + ", ".join(map(str,bounds)) + "}")
        if order is not None:
            fields.append(f"order = {order}")
        manifest.append("    {" + ", ".join(fields) + "},")
    manifest.extend(("  },","}",""))
    (folder/"layout.lua").write_text("\n".join(manifest),encoding="utf-8",newline="\n")


if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output",type=core.Path,default=OUTPUT)
    target=parser.parse_args().output.resolve()
    if not target.is_relative_to(core.ROOT) or (target.exists() and any(target.iterdir())):
        parser.error("choose an empty output directory inside the project")
    export(target)
