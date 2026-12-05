
import json
from pathlib import Path
import sys
import numpy as np

def matrix(rot):
    x,y,z=np.deg2rad(rot)
    cx,cy,cz=np.cos([x,y,z]);sx,sy,sz=np.sin([x,y,z])
    return (np.array([[cz,-sz,0],[sz,cz,0],[0,0,1]]) @
            np.array([[cy,0,sy],[0,1,0],[-sy,0,cy]]) @
            np.array([[1,0,0],[0,cx,-sx],[0,sx,cx]]))

def box(c):
    matrix_ = matrix(c.get("rotation",[0,0,0]))
    lo,hi,o = (np.array(c[key],float) for key in ("from","to","origin"))
    return (o + matrix_@((lo+hi)/2-o),matrix_,(hi-lo)/2+c.get("inflate",0))

def intersection(a,b):
    p,u,h=box(a)
    q,v,k=box(b)
    candidates=list(u.T)+list(v.T)+[np.cross(x,y) for x in u.T for y in v.T]
    axes=np.array([x/np.linalg.norm(x) for x in candidates if np.linalg.norm(x)>1e-7])
    return float((np.abs(axes@u)@h + np.abs(axes@v)@k - np.abs(axes@(q-p))).min())


from itertools import product

before,after,output=map(Path,sys.argv[1:])
a,b=(json.loads(f.read_bytes()) for f in (before,after))
assert a["groups"]==b["groups"] and a["animations"]==b["animations"]
by={e["name"]:e for e in b["elements"]}
orig={e["name"]:e for e in a["elements"]}
names={g["uuid"]:g["name"] for g in b["groups"]}
owned={}
def collect(items,parent=None):
    for child in items:
        if isinstance(child,str):
            owned[child]=parent
        else:
            collect(child["children"],names[child["uuid"]])
collect(b["outliner"])
delta=[c for name,c in by.items() if orig.get(name)!=c]
assert set(orig)<=set(by)
assert all(owned[c["uuid"]].startswith("enm004_outfit~") for c in delta)
tiles=[tuple(face["uv"]) for c in delta for face in c["faces"].values() if min(face["uv"][1::2])>=992]
assert len(tiles)==84 and len(set(tiles))==84
assert all(0<=x0<x1<256 and 0<=y0<y1<1024 for x0,y0,x1,y1 in tiles)

def hull(points):
    points=sorted(set(map(tuple,points)))
    def cross(a,b,c):
        return (b[0]-a[0])*(c[1]-a[1])-(b[1]-a[1])*(c[0]-a[0])
    def run(rows):
        buf=[]
        for row in rows:
            while len(buf)>1 and cross(buf[-2],buf[-1],row)<=1e-9:
                buf.pop()
            buf.append(row)
        return buf
    return run(points)[:-1]+run(reversed(points))[:-1]

def profile(cube):
    c,axes,half=box(cube)
    p=c+(np.array(list(product((-1,1),repeat=3)))*half)@axes.T
    return hull(p[:,1:])

def section(poly,y):
    zs=[]
    for (a,b),(c,d) in zip(poly,poly[1:]+poly[:1]):
        if min(a,c)<=y<=max(a,c) and abs(c-a)>1e-8:
            zs.append(b+(d-b)*(y-a)/(c-a))
    assert len(zs)>=2,(y,poly)
    return min(zs),max(zs)

data={}
for side in ("L","R"):
    pieces=[by[f"side long cloth {side}"],by[f"front half continuous side flare {side}"]]
    strips=[profile(p) for p in pieces]
    parent=f"enm004_outfit~long_coat~Skirt{side}"
    assert all(owned[p["uuid"]]==parent for p in pieces)
    near=[]
    old_profile=profile(orig[f"side long cloth {side}"])
    for y in np.linspace(5.3,14.1,23):
        x,z=sorted(section(p,y) for p in strips)
        join=x[1]-z[0]
        assert join>.1,(side,y,join)
        old_min,old_max=section(old_profile,y)
        near.append([round(float(y),3),round(x[0],5),round(max(x[1],z[1]),5),round(join,5),
                     round(old_min,5),round(old_max,5)])
    pairs=(("outer cuff cloth return","deep overlapping cuff"),("deep overlapping cuff","brown wrist layer"),
           ("brown wrist layer","layered cool cuff"),("layered cool cuff","deep lower cuff"))
    cuffs=[]
    for left,right in pairs:
        val=intersection(by[f"{left} {side}"],by[f"{right} {side}"])
        assert val>.05,(side,left,right,val)
        cuffs.append([left,right,round(val,5)])
    data[side]={"sections_y_minZ_maxZ_overlap_oldMinZ_oldMaxZ":near,"sleeve_join_depths":cuffs}
record={"units":"Blockbench","method":"orthographic YZ section of oriented side panels and cuff box separating-axis overlaps",
        "changed_outfit_cubes":len(delta),"new_unique_uvs":len(tiles),"sides":data}
output.write_text(json.dumps(record,indent=2)+"\n",encoding="utf8",newline="\n")
for side, report in data.items():
    rows=report["sections_y_minZ_maxZ_overlap_oldMinZ_oldMaxZ"]
    print(side,"width at low hem / near waist",round(rows[0][2]-rows[0][1],4),round(rows[-1][2]-rows[-1][1],4),
          "minimum shared side coverage",min(row[3] for row in rows), "layer joins",report["sleeve_join_depths"])
