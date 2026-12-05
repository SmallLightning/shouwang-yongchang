"""Build independently swinging, closed faceted panels with a two-sided slit."""
from copy import deepcopy
import json
from pathlib import Path
import sys
import numpy as np

LABELS=("front skirt panel","back skirt panel","outer skirt turn")

# Each cross section walks from the centerline around the hip to the split.
# The last Y on each row rises into the side opening.
FRONT=(
 ((.17,15.22,-2.07),(.91,15.22,-2.19),(1.85,15.22,-2.19),(2.62,15.22,-2.11),(3.10,15.22,-1.66),(3.29,15.22,-.99),(3.30,15.22,-.12)),
 ((.16,14.50,-2.18),(.88,14.48,-2.33),(1.86,14.48,-2.38),(2.69,14.50,-2.31),(3.23,14.53,-1.84),(3.42,14.56,-1.20),(3.44,14.57,-.22)),
 ((.16,13.71,-2.35),(.87,13.67,-2.49),(1.87,13.65,-2.54),(2.76,13.70,-2.51),(3.39,13.76,-2.04),(3.63,13.79,-1.49),(3.65,13.90,-.79)),
 ((.16,12.72,-2.50),(.82,12.62,-2.63),(1.76,12.61,-2.72),(2.71,12.67,-2.68),(3.44,12.79,-2.29),(3.75,12.96,-1.80),(3.79,13.34,-1.28)),
)
BACK=(
 ((.13,15.19,2.07),(.91,15.19,2.17),(1.85,15.19,2.18),(2.65,15.19,2.08),(3.12,15.19,1.62),(3.28,15.19,.96),(3.29,15.19,.14)),
 ((.13,14.54,2.22),(.90,14.51,2.38),(1.86,14.50,2.40),(2.70,14.54,2.29),(3.25,14.55,1.87),(3.43,14.56,1.21),(3.45,14.60,.24)),
 ((.14,13.69,2.36),(.89,13.65,2.51),(1.92,13.64,2.56),(2.77,13.66,2.50),(3.40,13.73,2.07),(3.62,13.76,1.60),(3.66,13.86,.80)),
 ((.15,12.76,2.49),(.86,12.64,2.63),(1.89,12.60,2.69),(2.78,12.67,2.64),(3.43,12.77,2.25),(3.76,12.97,1.82),(3.78,13.30,1.30)),
)
BRIDGE=(
 ((3.304,15.18,-.27),(3.36,15.18,0),(3.30,15.18,.31)),
 ((3.40,14.72,-.23),(3.425,14.74,0),(3.40,14.73,.26)),
 ((3.448,14.49,-.27),(3.45,14.62,0),(3.443,14.50,.29)),
)

def sheet(element,grid,thickness,front,side):
    root=np.array(element["origin"])
    coords=np.array(grid,dtype=float)
    mag=np.hypot(coords[:,:,0],coords[:,:,2])
    inner=coords.copy()
    inner[:,:,0]-=thickness*np.maximum(0,coords[:,:,0]-.21)/mag
    inner[:,:,2]-=thickness*coords[:,:,2]/mag
    mesh={k:deepcopy(element[k]) for k in ("name","origin","uuid")}
    mesh["rotation"]=element.get("rotation",[0,0,0])
    mesh.update({"type":"mesh","color":0,"export":True,"visibility":True,
                 "render_order":"default","vertices":{},"faces":{}})
    rows,cols=coords.shape[:2]
    sign=-1 if side=="L" else 1
    for s,points in enumerate((coords,inner)):
        for i in range(rows):
            for j in range(cols):
                p=points[i,j]*np.array((sign,1,1))-root
                mesh["vertices"][f"p{s}-{i}-{j}"]=np.round(p,6).tolist()
    def make(keys,face,u,v):
        tex=element["faces"][face]
        x,y,xx,yy=tex["uv"]
        points=[[x+(xx-x)*u0,y+(yy-y)*v0] for u0,v0 in zip(u,v)]
        if front==(side=="L"):
            keys=keys[::-1]
            points=points[::-1]
        for ix in ((0,1,2),(0,2,3)):
            names=[keys[i] for i in ix]
            local={keys[i]:points[i] for i in ix}
            mesh["faces"][f"f{len(mesh['faces']):03}"]={"vertices":names,"uv":local,"texture":tex["texture"]}
    surface="north" if front else "south"
    underside="south" if front else "north"
    for i in range(rows-1):
        for j in range(cols-1):
            u=[j/(cols-1),(j+1)/(cols-1),(j+1)/(cols-1),j/(cols-1)]
            v=[i/(rows-1),i/(rows-1),(i+1)/(rows-1),(i+1)/(rows-1)]
            for s,face in ((0,surface),(1,underside)):
                m=[f"p{s}-{r}-{c}" for r,c in ((i,j),(i,j+1),(i+1,j+1),(i+1,j))]
                make(m if s==0 else m[::-1],face,u if s==0 else u[::-1],v if s==0 else v[::-1])
    perimeter=[(0,j) for j in range(cols)]+[(i,cols-1) for i in range(1,rows)]
    perimeter.extend((rows-1,j) for j in range(cols-2,-1,-1))
    perimeter.extend((i,0) for i in range(rows-2,0,-1))
    for (i,j),(ii,jj) in zip(perimeter,perimeter[1:]+perimeter[:1]):
        key=[f"p{s}-{r}-{c}" for s,r,c in ((0,ii,jj),(0,i,j),(1,i,j),(1,ii,jj))]
        label="down" if i or ii else "up"
        make(key,label,[0,1,1,0],[0,0,.5,.5])
    return mesh

tails={
    "tall sash tab":((15.42,.83,1.49,-2.49),(14.99,.84,1.47,-2.72),
         (14.36,.83,1.45,-2.96),(13.60,.82,1.43,-3.11),(12.10,.81,1.43,-3.19)),
    "short sash tab":((15.28,1.60,2.09,-2.45),(14.88,1.60,2.09,-2.73),
         (14.28,1.62,2.09,-2.98),(13.55,1.63,2.09,-3.14),(13.05,1.66,2.08,-3.18)),
}

def build(doc, option):
    front_flare,back_flare,side_extra,trim,thickness,waist=option
    result=deepcopy(doc)
    for i,e in enumerate(doc["elements"]):
        base,_,s=e["name"].rpartition(" ")
        if e["name"] in ("tall sash tab","short sash tab"):
            rows=tails[e["name"]]
            coords=[[(left,y,z),(right,y,z-.015)] for y,left,right,z in rows]
            result["elements"][i]=sheet(e,coords,.24,True,"R")
            continue
        if base not in LABELS:
            continue
        panel=base!="outer skirt turn"
        front=base!="back skirt panel"
        grid=np.array((FRONT if front else BACK) if panel else BRIDGE)
        if panel:
            for row in range(4):
                f=row/3
                grid[row,:,1]+=trim*f
                grid[row,:,0]+=side_extra*f*np.linspace(0,1,len(grid[row]))
                z=grid[row,:,2]
                push=np.minimum(1,abs(z)/2.2)
                grid[row,:,2]+=(-front_flare if front else back_flare)*(waist+f*(1-waist))*push
        else:
            grid[:,:,0]+=.2*side_extra
        result["elements"][i]=sheet(e,grid,thickness,front,s)
    return result

if __name__=="__main__":
    old,new,opt=map(Path,sys.argv[1:])
    params=json.loads(opt.read_bytes())["selected"]["parameter"]
    new.write_text(json.dumps(build(json.loads(old.read_bytes()),params),ensure_ascii=False,separators=(",",":"))+"\n",encoding="utf-8")
