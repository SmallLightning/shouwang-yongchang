"""Taper the native elbow and carve the moving forearm's clearance into the cloth turn."""
from copy import deepcopy
import json
from pathlib import Path
import numpy as np

def normalized(point,origin,sign):
    return [sign*(point[0]+origin[0]),point[1]+origin[1],point[2]+origin[2]]

def inverse(coords,origin,sign):
    return [round(sign*coords[0]-origin[0],6),round(coords[1]-origin[1],6),round(coords[2]-origin[2],6)]

def change_forearm(arm):
    origin=arm["origin"]
    sign=-1 if arm["name"][-1]=="L" else 1
    base=[(19.29,4.43,5.16,-.57,.17), (19.04,4.21,5.39,-.86,.47),
          (18.66,4.05,5.64,-1.04,.72),(18.22,4.00,5.73,-1.17,.85)]
    shape=[(19.15,4.39,5.12,-.63,.24),(18.94,4.18,5.37,-.89,.46),
           (18.61,4.04,5.63,-1.07,.73),(18.22,4.00,5.73,-1.17,.85)]
    for name,p in arm["vertices"].items():
        x,y,z=normalized(p,origin,sign)
        if y<=18.30:
            continue
        idx=min(range(4),key=lambda i:abs(y-base[i][0]))
        _,a,b,c,d=base[idx]
        h,aa,bb,cc,dd=shape[idx]
        arm["vertices"][name]=inverse([aa+(x-a)/(b-a)*(bb-aa),h,cc+(z-c)/(d-c)*(dd-cc)],origin,sign)

def change_cuff(cuff,option):
    origin=cuff["origin"]
    sign=-1 if cuff["name"][-1]=="L" else 1
    dy,dx,rear,front,thickness=option
    for key,p in cuff["vertices"].items():
        row=int(key[1:3])
        x,y,z=normalized(p,origin,sign)
        medial=max(0,min(1,(4.72-x)/1.25))
        anterior=max(0,min(1,-z/1.68))
        outer_rear=max(0,min(1,z/1.68))
        lift=dy*(medial*.91+anterior*.43*(.6+.4*medial))
        if 1<=row<=8:
            lift_part=(.22,.36,.44,.54,.63,.88,1,1)[row-1]
            relief_part=(0,0,.02,.10,.35,.70,1,1)[row-1]
            y+=lift*lift_part
            # Soften the cloth return, preserve the sides holding the visible hem.
            x-=dx*medial*relief_part
            z+=rear*outer_rear*relief_part-front*anterior*relief_part
        if row>=8:
            x-=thickness*medial
            z+=thickness*(outer_rear-anterior)*.6
        cuff["vertices"][key]=inverse([x,y,z],origin,sign)
    points=cuff["vertices"]
    for col in range(8):
        ys=[points[f"r{row:02}v{col}"][1] for row in range(8)]
        if not all(first>second+.006 for first,second in zip(ys,ys[1:])):
            raise ValueError(f"Reversed outer wall {cuff['name']} column {col}: {ys}")
    # Split each authored quad explicitly, so nonplanar seam and lower turn triangulate identically
    # in the clearance fixture and in the Blockbench export.
    faces={}
    for label,face in cuff["faces"].items():
        seq=face["vertices"]
        assert len(seq)==4
        for i,keys in enumerate((seq[:3],[seq[0],seq[2],seq[3]])):
            faces[label+str(i)]={"vertices":keys,"uv":{k:face["uv"][k] for k in keys},
                               "texture":face["texture"]}
    cuff["faces"]=faces

def candidate(doc,option):
    result=deepcopy(doc)
    for n in result["elements"]:
        if n["name"].startswith("bare forearm "):
            change_forearm(n)
        elif n["name"].startswith("folded linen hem "):
            change_cuff(n,option)
    return result

if __name__=="__main__":
    import sys
    source,target,params=map(Path,sys.argv[1:])
    original=json.loads(source.read_bytes())
    option=json.loads(params.read_bytes())["selected"]["opt"]
    result=candidate(original,option)
    target.write_text(json.dumps(result,ensure_ascii=False,separators=(",",":"))+"\n",encoding="utf-8")
