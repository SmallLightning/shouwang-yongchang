"""White, UV, baked and runtime sources for lightweight roadside props."""
import argparse
from collections import Counter
import json
import math
from pathlib import Path

import numpy as np
from PIL import Image

from build_props import Asset, finish, maps, surface, write_bbmodel
from build_heritage_wayfinding import material_maps


surface.MATERIALS.update({
    "road-bamboo": ((160,113,61),.89,"wood"),
    "road-binding": ((113,84,52),.97,"cloth"),
    "road-rope": ((185,151,94),.96,"cloth"),
    "road-weave-dark": ((126,87,50),.96,"cloth"),
    "road-linen": ((189,165,125),.98,"cloth"),
    "road-linen-lip": ((156,130,91),.96,"cloth"),
    "road-bedding": ((83,102,117),.97,"cloth"),
    "road-bedding-edge": ((61,79,94),.98,"cloth"),
    "road-pack": ((142,110,65),.97,"cloth"),
})


def solid(a,name,points,faces,material):
    points=np.asarray(points)
    planar=[]
    for face in faces:
        if len(face)==4:
            p,q,r,s=points[list(face)]
            normal=surface.unit(np.cross(q-p,r-p))
            if abs(np.dot(s-p,normal))>1e-6:
                i,j,k,l=face
                planar.extend(((i,j,k),(i,k,l)))
                continue
        planar.append(face)
    faces=planar
    volume=sum(np.dot(points[f[0]],np.cross(points[f[j]],points[f[j+1]]))
               for f in faces for j in range(1,len(f)-1))
    assert abs(volume)>1e-9,name
    if volume<0:
        faces=[f[::-1] for f in faces]
    edges=Counter(tuple(sorted((f[i-1],v))) for f in faces for i,v in enumerate(f))
    assert all(k==2 for k in edges.values()),name
    a.add(name,points.tolist(),faces,material)


def join_rings(a,name,rings,material,closed=False):
    n=len(rings[0])
    faces=[]
    for i in range(len(rings) if closed else len(rings)-1):
        start=i*n
        following=(i+1)%len(rings)*n
        for j in range(n):
            k=(j+1)%n
            faces.append((start+j,start+k,following+k,following+j))
    if not closed:
        faces.extend((tuple(reversed(range(n))),tuple(range((len(rings)-1)*n,len(rings)*n))))
    solid(a,name,[p for ring in rings for p in ring],faces,material)


def spin(a,name,origin,profile,material,n=10,axis="Y",offset=0,closed=False):
    def point(y,x,z):
        local={"Y":(x,y,z),"X":(y,-x,z),"Z":(x,-z,y)}[axis]
        return tuple(q+r for q,r in zip(origin,local))
    rings=[]
    for y,rx,rz in profile:
        rings.append([point(y,rx*math.cos(t+offset),rz*math.sin(t+offset))
                      for t in (i*math.tau/n for i in range(n))])
    join_rings(a,name,rings,material,closed)


def cord(a,name,first,last,r1,r2,material,n=6):
    first,last=np.asarray(first),np.asarray(last)
    axis=surface.unit(last-first)
    other=np.array((0,0,1) if abs(axis[2])<.92 else (0,1,0))
    across=surface.unit(np.cross(axis,other))
    up=np.cross(axis,across)
    rings=[[center+radius*(across*math.cos(i*math.tau/n)+up*math.sin(i*math.tau/n))
            for i in range(n)] for center,radius in ((first,r1),(last,r2))]
    join_rings(a,name,rings,material)


def yoke():
    a=Asset("road-yoke",(1.242,.49,.275))
    spin(a,"Long cambered bamboo",(0,.021,0),
         [(-.548,.014,.019),(-.525,.019,.022),(-.27,.019,.023),(-.05,.025,.025),
          (.05,.025,.025),(.27,.019,.023),(.525,.018,.022),(.548,.013,.019)],
         "road-bamboo",8,"X")
    a.box("Shoulder pad",(0,-.014,0),(.165,.038,.077),"road-binding")
    for side in (-1,1):
        x=.465*side
        spin(a,f"Basket walls and interior {side}",(x,0,0),
             [(-.446,.085,.078),(-.419,.096,.087),(-.253,.127,.121),(-.242,.125,.117),
              (-.245,.112,.104),(-.405,.081,.072),(-.423,.072,.065)],
             "woven-rush",12)
        spin(a,f"Basket rim binding {side}",(x,0,0),
             [(-.264,.126,.119),(-.260,.134,.127),(-.244,.135,.126),(-.238,.128,.120),
              (-.242,.122,.114),(-.258,.120,.114)],"road-bamboo",12,closed=True)
        spin(a,f"Wrapped hanger {side}",(0,.021,0),
             [(x-.023,.019,.023),(x-.019,.026,.028),(x+.017,.026,.028),(x+.023,.019,.023)],
             "road-rope",10,"X")
        for i,t in enumerate((.45,2.02,3.59,5.16)):
            cord(a,f"Suspension cord {side} {i}",(x+.009*math.cos(t),.012,.009*math.sin(t)),
                 (x+.116*math.cos(t),-.251,.110*math.sin(t)),.007,.007,"road-rope")
    return a


def pack():
    a=Asset("road-pack",(.363,.392,.196))
    spin(a,"Folded cloth body",(0,0,0),
         [(-.165,.104,.047),(-.148,.135,.067),(-.080,.143,.076),(.054,.147,.073),
          (.096,.118,.062)],"road-pack",8,offset=math.pi/8)
    spin(a,"Rolled bedding",(0,.119,.008),
         [(-.177,.058,.056),(-.161,.072,.066),(-.103,.068,.069),
          (.099,.071,.072),(.162,.071,.064),(.177,.06,.055)],"road-bedding",10,"X")
    for side in (-1,1):
        x=side*.177
        spin(a,f"Rolled folded edge {side}",(x,.119,.008),
             [(-.004,.043,.041),(0,.050,.046),(.004,.044,.04)],"road-bedding-edge",10,"X")
        x=side*.086
        spin(a,f"Bedding tie {side}",(x,.119,.008),
             [(-.008,.073,.074),(-.006,.077,.078),(.006,.077,.078),(.008,.073,.074)],
             "road-rope",10,"X")
        route=[(x,.150,.069),(x,.099,.086),(x,-.084,.082),(x,-.147,.069),(x,-.158,.019),
               (x,-.152,-.046),(x,-.112,-.082),(x,.087,-.078),(x,.148,-.057)]
        for i,(start,end) in enumerate(zip(route,route[1:])):
            cord(a,f"Travel pack seam {side} {i}",start,end,.006,.006,"road-rope")
    return a


def sack():
    a=Asset("road-grain-sack",(.296,.353,.256))
    spin(a,"Filled linen sack",(0,0,0),
         [(0,.115,.074),(.017,.139,.093),(.075,.143,.127),(.171,.130,.112),
          (.248,.107,.096),(.284,.053,.053),(.308,.049,.046),(.334,.062,.054),
          (.342,.058,.048),(.327,.042,.043)],"road-linen",12,offset=.14)
    spin(a,"Tied neck",(0,0,0),[(.289,.052,.050),(.292,.059,.058),(.305,.059,.055),
                                 (.309,.049,.049)],"road-binding",10)
    cord(a,"Hanging seam tie",(.048,.297,.024),(.085,.225,.056),.008,.006,"road-rope")
    cord(a,"Loose seam tie",(.044,.294,.029),(.069,.199,.058),.008,.006,"road-rope")
    return a


def staff():
    a=Asset("road-practice-pole",(.047,1.36,.047))
    spin(a,"Blunt wooden practice pole",(0,0,0),
         [(-.320,.012,.013),(-.310,.018,.018),(-.14,.017,.017),(.02,.02,.019),
          (.68,.016,.017),(.980,.014,.014),(1.0,.009,.009)],"road-bamboo",8)
    spin(a,"Handling wrap",(0,0,0),[(-.085,.020,.020),(-.08,.023,.023),(.067,.023,.023),
                                   (.072,.019,.019)],"road-binding",8)
    return a


def bow():
    a=Asset("road-practice-bow",(.074,.66,.18))
    ends=[(0,-.30,.104),(0,-.253,.048),(0,-.167,.012),(0,-.080,-.01),(0,0,-.014),
          (0,.080,-.01),(0,.167,.012),(0,.253,.048),(0,.30,.104)]
    rings=[]
    for i,(x,y,z) in enumerate(ends):
        r=(.007,.010,.014,.016,.017,.016,.014,.010,.007)[i]
        rings.append([(x+r*math.cos(t),y,z+r*.88*math.sin(t)) for t in (j*math.tau/8 for j in range(8))])
    join_rings(a,"Curved stave",rings,"road-bamboo")
    cord(a,"Practice string",ends[0],ends[-1],.0028,.0028,"road-rope",6)
    spin(a,"Hand wrap",(0,0,-.013),[(-.065,.017,.016),(-.062,.020,.018),(.062,.020,.018),
                                   (.066,.016,.015)],"road-binding",8)
    return a


def shield():
    a=Asset("road-practice-shield",(.345,.345,.124))
    spin(a,"Woven round shield",(0,0,.054),
         [(-.019,.148,.153),(-.016,.164,.164),(-.006,.172,.171),(.007,.173,.171),
          (.019,.161,.160),(.034,.108,.108),(.046,.055,.055),(.052,.024,.025)],
         "woven-rush",16,"Z")
    spin(a,"Raised wrapped rim",(0,0,.054),
         [(-.012,.163,.164),(-.003,.177,.177),(.012,.174,.174),(.017,.161,.161),
          (.010,.153,.153),(-.008,.156,.156)],"road-bamboo",16,"Z",closed=True)
    for x in (-.044,.044):
        for i,(start,end) in enumerate(zip([(x,-.078,.035),(x,-.047,.011),(x,.048,.011)],
                                           [(x,-.047,.011),(x,.048,.011),(x,.078,.035)])):
            cord(a,f"Stitched rear loop {x} {i}",start,end,.008,.008,"road-binding")
    return a


BUILDERS={
    "road-yoke":yoke,"road-pack":pack,"road-grain-sack":sack,
    "road-practice-pole":staff,"road-practice-bow":bow,"road-practice-shield":shield,
}
KEYS=tuple(BUILDERS)
PATHS={key:f"v3models/road/{key}.glb" for key in KEYS}

def pack_charts(sizes,atlas):
    """Fill gaps beside the long, narrow charts without rotating their UV axes."""
    dims={k:tuple(map(int,value)) for k,value in sizes.items()}
    if sum(w*h for w,h in dims.values())>atlas*atlas:
        return {}
    empty=[(0,0,atlas,atlas)]
    placed={}
    for key in sorted(dims,key=lambda k:(max(dims[k]),math.prod(dims[k])),reverse=True):
        w,h=dims[key]
        fit=[(min(r-x-w,b-y-h),max(r-x-w,b-y-h),y,x)
             for x,y,r,b in empty if r-x>=w and b-y>=h]
        if not fit:
            return {}
        _,_,y,x=min(fit)
        a,c=x+w,y+h
        placed[key]=(x,y,w,h)
        remaining=[]
        for l,t,r,b in empty:
            if a<=l or r<=x or c<=t or b<=y:
                remaining.append((l,t,r,b))
                continue
            if l<x: remaining.append((l,t,x,b))
            if a<r: remaining.append((a,t,r,b))
            if t<y: remaining.append((l,t,r,y))
            if c<b: remaining.append((l,c,r,b))
        candidates=sorted(set(remaining),key=lambda q:(q[2]-q[0])*(q[3]-q[1]),reverse=True)
        empty=[]
        for l,t,r,b in candidates:
            if not any(x0<=l and y0<=t and r<=x1 and b<=y1 for x0,y0,x1,y1 in empty):
                empty.append((l,t,r,b))
    return placed


def prepare(work):
    (work.parent/"white-assets/v3models/road").mkdir(parents=True,exist_ok=True)
    for key,builder in BUILDERS.items():
        item=builder()
        folder=work/key
        folder.mkdir(parents=True,exist_ok=True)
        write_bbmodel(item,folder/"white.bbmodel")
        data={"id":key,"size":item.size,"parts":item.parts,
              "bakeProfile":(.0015,.00068,.018,.004,.009)}
        (folder/"white-mesh.json").write_text(json.dumps(data),encoding="utf-8")


def export(work):
    finish(work,KEYS,PATHS)
    for key in KEYS:
        folder=work/key
        mesh=surface.attributes(surface.prop_faces(json.loads((folder/"mesh.json").read_text(encoding="utf-8"))))
        color=np.asarray(Image.open(folder/"basecolor.png").convert("RGB"))
        surface.export(work.parent/"candidate-assets"/PATHS[key],[(mesh,(color,*material_maps(folder,256)))])


if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("stage",choices=("white","maps","finish"))
    parser.add_argument("--work",type=Path,required=True)
    options=parser.parse_args()
    if options.stage=="white":
        prepare(options.work)
    elif options.stage=="maps":
        densities=(760,680,600,520,460,420,380,340,300,270,240,210,185,165,145,125,105,85)
        maps(options.work,KEYS,PATHS,{k:(512,densities) for k in KEYS},lambda data,base:None,pack_charts)
    else:
        export(options.work)
