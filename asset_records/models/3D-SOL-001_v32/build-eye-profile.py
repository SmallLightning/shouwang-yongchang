
"""Build paired, editable eyes using six closed meshes and the existing atlas."""
import hashlib
import json
from math import cos, radians, sin
from pathlib import Path
import sys

neutral,peak,new_neutral,new_peak,report=map(Path,sys.argv[1:])
suffixes=("L","R")
names={f"{item} {side}" for item in ("eye white","eye iris","brow") for side in suffixes}
eye_points=[
    (.85,29.016),(1.021,29.241),(1.49,29.319),(2.08,29.333),(2.38,29.279),
    (2.45,29.158),(2.34,28.912),(2.135,28.814),(1.19,28.824),(.955,28.900),
]
lid_lifts=(0.,.099,.132,.127,.094,0.,0.,0.,0.,0.)
brow_points=[
    (.765,29.687),(1.25,29.795),(1.72,29.909),(2.225,29.960),(2.46,29.92),
    (2.48,29.79),(2.20,29.698),(1.735,29.665),(1.265,29.535),(.795,29.512),
]

def leave(point,other,scale):
    return tuple(c+(p-c)*scale for p,c in zip(point,other,strict=True))

def mesh_shell(old,front,back,sign,make_front,side_tile):
    shape={k:old[k] for k in ("name","uuid","origin","color","export")}
    shape.update(type="mesh",rotation=[0,0,0],visibility=True,allow_mirror_modeling=False)
    vertices={}
    faces={}
    ids={}
    loc={}
    def vertex(p,z):
        absolute=(sign*p[0],p[1],z)
        q=tuple(round(x-y,9) for x,y in zip(absolute,old["origin"],strict=True))
        if q not in ids:
            name=f"v{len(ids)}"
            ids[q]=name
            vertices[name]=list(q)
            loc[name]=q
        return ids[q]

    zz,outer=front
    back_z=back
    def tri(a,b,c,tile):
        assert len({a,b,c})==3,(old["name"],a,b,c)
        l,t,r,d=tile["uv"]
        u=(l+r)/2
        v=(t+d)/2
        faces[f"f{len(faces)}"]={"vertices":[a,b,c],
           "uv":{a:[u-.2,v-.2],b:[u+.2,v-.2],c:[u,v+.2]},"texture":tile["texture"]}

    def flat(poly,z,tile,front_facing=True):
        # Clip ears of the planar cap so a concave brow cannot fold a fan triangle.
        pending=list(dict.fromkeys(vertex(p,z) for p in poly))
        if len(pending)<3:
            return
        area=sum(loc[a][0]*loc[b][1]-loc[b][0]*loc[a][1]
                 for a,b in zip(pending,pending[1:]+pending[:1],strict=True))
        if abs(area)<1e-9:
            return
        sign_of_area=1 if area>0 else -1

        def orientation(a,b,c):
            a,b,c=(loc[i] for i in (a,b,c))
            return sign_of_area*((b[0]-a[0])*(c[1]-a[1])-(b[1]-a[1])*(c[0]-a[0]))

        def write(a,b,c):
            if (sign_of_area<0)!=front_facing:
                a,c=c,a
            tri(a,b,c,tile)

        while len(pending)>3:
            for i,b in enumerate(pending):
                a,c=pending[i-1],pending[(i+1)%len(pending)]
                if orientation(a,b,c)<=1e-9:
                    continue
                if any(min(orientation(a,b,q),orientation(b,c,q),orientation(c,a,q))>=-1e-9
                       for q in pending if q not in {a,b,c}):
                    continue
                write(a,b,c)
                del pending[i]
                break
            else:
                raise ValueError(("Cannot triangulate cap",old["name"],poly))
        write(*pending)

    xyarea=sum(sign*(a[0]*b[1]-b[0]*a[1]) for a,b in zip(outer,outer[1:]+outer[:1],strict=True))
    make_front(flat,zz)
    flat(outer,back_z,side_tile,False)
    for i,a in enumerate(outer):
        j=(i+1)%len(outer)
        b=outer[j]
        points=[vertex(a,zz),vertex(a,back_z),vertex(b,back_z),vertex(b,zz)]
        if xyarea>0:
            points.reverse()
        u,v,w,s=points
        tri(u,v,w,side_tile)
        tri(u,w,s,side_tile)
    shape.update(vertices=vertices,faces=faces)
    return shape

def paint_white(original,side,white,shadow):
    outline=[(x,y+raise_by) for (x,y),raise_by in zip(eye_points,lid_lifts,strict=True)]
    def cap(flat,z):
        flat(eye_points,z,white)
        for i in range(len(outline)):
            j=(i+1)%len(outline)
            flat([eye_points[i],eye_points[j],outline[j],outline[i]],z,shadow)
    return mesh_shell(original,(-3.25,outline),-3.079,side,cap,white)

def ellipse(center,rx,ry,count=12):
    return [(center[0]+rx*cos(radians(15+360*k/count)),center[1]-ry*sin(radians(15+360*k/count)))
            for k in range(count)]

def paint_iris(original,side,pupil,brown,amber,shine):
    center=(1.55,29.061)
    iris=[(x,min(y,29.305)) for x,y in ellipse(center,.381,.252)]
    skin=[leave(p,center,.925) for p in iris]
    inner=ellipse((center[0]-.018,center[1]+.020),.160,.179)
    sparkle_center=(inner[0][0]-.160*cos(radians(15))+.078*side,center[1]+.115)
    sparkle=ellipse(sparkle_center,.040,.040)
    def cap(flat,z):
        for i in range(len(iris)):
            j=(i+1)%len(iris)
            flat([iris[i],iris[j],skin[j],skin[i]],z,pupil)
            tone=amber if (skin[i][1]+skin[j][1])/2<center[1]-.02 else brown
            flat([skin[i],skin[j],inner[j],inner[i]],z,tone)
            flat([inner[i],inner[j],sparkle[j],sparkle[i]],z,pupil)
        flat(sparkle,z,shine)
    return mesh_shell(original,(-3.365,iris),-3.231,side,cap,pupil)

def paint_brow(original,side,pigment):
    return mesh_shell(original,(-3.32,brow_points),-3.085,side,lambda flat,z:flat(brow_points,z,pigment),pigment)

def build(src,out):
    data=json.loads(src.read_bytes())
    parts={e["name"]:e for e in data["elements"]}
    white=parts["eye white L"]["faces"]["north"]
    black=parts["eye iris L"]["faces"]["north"]
    brown=parts["guard upper rim L"]["faces"]["north"]
    amber=parts["mouth"]["faces"]["north"]
    assert all(p["texture"]==0 for p in (white,black,brown,amber))
    made={}
    for side in suffixes:
        sign=-1 if side=="L" else 1
        p=f"eye white {side}"
        made[p]=paint_white(parts[p],sign,white,black)
        p=f"eye iris {side}"
        made[p]=paint_iris(parts[p],sign,black,brown,amber,white)
        p=f"brow {side}"
        made[p]=paint_brow(parts[p],sign,black)
    assert made.keys()==names
    data["elements"]=[made.get(e["name"],e) for e in data["elements"]]
    out.write_text(json.dumps(data,ensure_ascii=False,separators=(",",":"))+"\n",encoding="utf-8")
    return made

stats=build(neutral,new_neutral)
assert stats==build(peak,new_peak)
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
report.write_text(json.dumps({"eye_white_outline_BB":eye_points,"upper_lid_lifts_BB":lid_lifts,
    "brow_outline_BB":brow_points,"color_uv_sources":{"white_and_glint":"eye white L","pupil_and_lid":"eye iris L",
        "upper_iris":"guard upper rim L","lower_iris":"mouth"},
    "mesh_stats":{n:{"vertices":len(v["vertices"]),"faces":len(v["faces"])} for n,v in stats.items()},
    "neutral_source_sha256":sha(new_neutral),"peak_source_sha256":sha(new_peak)},indent=2)+"\n",encoding="utf-8")
