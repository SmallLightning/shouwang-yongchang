
import itertools
import json
from pathlib import Path
import sys

import numpy as np

def rotation(angles):
    x,y,z=np.deg2rad(angles)
    cx,cy,cz=np.cos([x,y,z])
    sx,sy,sz=np.sin([x,y,z])
    rx=np.array([[1,0,0],[0,cx,-sx],[0,sx,cx]])
    ry=np.array([[cy,0,sy],[0,1,0],[-sy,0,cy]])
    rz=np.array([[cz,-sz,0],[sz,cz,0],[0,0,1]])
    return rz@ry@rx

def scan(path):
    model=json.loads(path.read_bytes())
    assert not any(any(g.get("rotation",())) for g in model["groups"]),"rest group rotations require matrix composition"
    faces=[]
    for cube_id,cube in enumerate(model["elements"]):
        matrix=rotation(cube.get("rotation",[0,0,0]))
        lo,hi,pivot=(np.array(cube[k],float) for k in ("from","to","origin"))
        half=(hi-lo)/2+cube.get("inflate",0)
        center=pivot+matrix@((lo+hi)/2-pivot)
        for i in range(3):
            others=[(i+1)%3,(i+2)%3]
            for sign in (-1,1):
                normal=matrix[:,i]*sign
                faces.append((cube_id,normal,center+normal*half[i],matrix[:,others],half[others]))
    pairs=set()
    for (a,n,c,u,h),(b,v,d,w,k) in itertools.combinations(faces,2):
        if a==b or np.dot(n,v)<1-1e-9 or abs(n@(c-d))>=1e-5:
            continue
        axis=np.concatenate((u.T,w.T))
        offset=abs(axis@(d-c))
        radii=abs(axis@u)@h+abs(axis@w)@k
        if np.all(offset+1e-5<radii):
            pairs.add((a,b))
    return [[model["elements"][i]["name"] for i in pair] for pair in sorted(pairs)]

base,candidate,output=map(Path,sys.argv[1:])
record={"method":"rest pose cube faces with the same outward normal, same plane and positive-area overlap",
        "base":scan(base),"candidate":scan(candidate)}
output.write_text(json.dumps(record,ensure_ascii=False,indent=2)+"\n",encoding="utf8",newline="\n")
print(json.dumps(record,ensure_ascii=False))
