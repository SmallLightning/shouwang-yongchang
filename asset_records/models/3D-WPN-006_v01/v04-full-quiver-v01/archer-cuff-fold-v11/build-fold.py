"""Restore a thick exterior linen fold around the measured v10 cuff opening."""
from copy import deepcopy
import json
from pathlib import Path
import numpy as np

def normalized(point,origin,sign):
    return np.array([sign*(point[0]+origin[0]),point[1]+origin[1],point[2]+origin[2]])

def inverse(coords,origin,sign):
    return np.round([sign*coords[0]-origin[0],coords[1]-origin[1],coords[2]-origin[2]],6).tolist()

def reshape(cuff,design):
    drop,flare_front,flare_rear,flare_side,top_flare=design
    result=deepcopy(cuff)
    origin=cuff["origin"]
    sign=-1 if cuff["name"].endswith("L") else 1
    xshift=(0,0,0,.13,.35,.78,.85,.42)
    yshift=(0,0,0,0,.12,.47,.78,1)
    for label,vec in cuff["vertices"].items():
        row=int(label[1:3])
        if row>=8 or row==0:
            continue
        x,y,z=normalized(vec,origin,sign)
        an=min(1,max(0,-z/1.62))
        back=min(1,max(0,z/1.62))
        outside=min(1,max(0,(x-4.48)/1.30))
        # Maintain the inner clearance. Extend the appearance away from the forearm,
        # concentrating volume across the front and the outer face.
        allowance=(.23 + .77*max(an,outside))*(.4+.6*min(1,max(0,(x-3.10)/1.10)))
        lower=drop*yshift[row]*allowance
        swell=xshift[row]
        x+=flare_side*outside*swell
        z+=(-flare_front*an+flare_rear*back)*swell
        if row==3:
            z+=(back-an)*top_flare
            x+=outside*top_flare*.6
        result["vertices"][label]=inverse([x,y-lower,z],origin,sign)
    # Preserve the original UV rectangle per section and the measured v10 cavity vertices.
    # Bright linen at the upper fold covers the narrow first linen facet.
    for name,item in result["faces"].items():
        if not name.startswith("f03"):
            continue
        replacement=cuff["faces"][name.replace("f03","f04",1)]
        source_keys=replacement["vertices"]
        item["uv"]={k:replacement["uv"][source_keys[j]] for j,k in enumerate(item["vertices"])}
    return result

def build(doc,design):
    new=deepcopy(doc)
    for i,element in enumerate(doc["elements"]):
        if element["name"].startswith("folded linen hem "):
            new["elements"][i]=reshape(element,design)
    return new

if __name__=="__main__":
    import sys
    src,dst,result=map(Path,sys.argv[1:])
    design=json.loads(result.read_bytes())["selected"]["shape"]
    doc=build(json.loads(src.read_bytes()),design)
    dst.write_text(json.dumps(doc,ensure_ascii=False,separators=(",",":"))+"\n",encoding="utf-8")
