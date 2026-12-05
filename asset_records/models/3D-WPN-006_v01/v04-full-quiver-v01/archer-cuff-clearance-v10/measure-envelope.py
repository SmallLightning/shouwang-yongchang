"""Project native forearm vertices into each cuff's coordinates across actual clips."""
from pathlib import Path
import json
import runpy
import sys
import numpy as np

repo,file,scene_helper,out=map(Path,sys.argv[1:])
Scene=runpy.run_path(str(scene_helper))["Scene"]
scene=Scene(repo,file)
m=scene.model
directions=np.array([[1,0],[0,1],[-1,0],[0,-1],[1,1],[-1,1],[-1,-1],[1,-1]])
def read(i):
    node=m.nodes[i]
    vertices=[]
    indices=[]
    count=0
    for p in m.doc["meshes"][node["mesh"]]["primitives"]:
        v=m.acc(p["attributes"]["POSITION"])
        triangles=m.acc(p["indices"]).astype(int).reshape(-1,3)
        vertices.append(v)
        indices.append(triangles+count)
        count+=len(v)
    v=np.concatenate(vertices)
    f=np.concatenate(indices)
    edges=np.unique(np.sort(np.concatenate((f[:,[0,1]],f[:,[1,2]],f[:,[0,2]])),axis=1),axis=0)
    return v,edges
clips=[x["name"] for x in m.doc["animations"]]
y_levels=np.array([18.33,18.54,18.74,18.92,19.07,19.24,19.36,19.57,19.75,19.95])
report={}
candidate={}
for label in "LR":
    ids=[m.ids[f"{x} {label}"] for x in ("bare forearm","folded linen hem")]
    vertices,edges=read(ids[0])
    physical_origin=np.array([4.43,22.4,0])
    sign=-1 if label=="L" else 1
    by_clip={}
    for name in clips:
        curves=m.curves(name)
        bounds=np.full((len(y_levels),len(directions)),-100.0)
        for t in np.linspace(0,1,121):
            w=m.world(curves,t)
            f,c=(w[i] for i in ids)
            f_local=vertices@f[:3,:3].T+f[:3,3]
            c_local=(f_local-c[:3,3])@c[:3,:3]*16
            c_local[:,0]*=sign
            c_local+=physical_origin
            a,b=c_local[edges[:,0]],c_local[edges[:,1]]
            for i,y in enumerate(y_levels):
                k=(((a[:,1]>y)&(b[:,1]<y))|((a[:,1]<y)&(b[:,1]>y)))
                if not k.any():
                    continue
                pa,pb=a[k],b[k]
                pp=pa+(pb-pa)*((y-pa[:,1])/(pb[:,1]-pa[:,1]))[:,None]
                bounds[i]=np.maximum(bounds[i],(pp[:,[0,2]]@directions.T).max(axis=0))
        by_clip[name]=bounds
    shell=np.max(np.stack(list(by_clip.values())),axis=0)
    candidate[label]=shell.tolist()
    rows={name:bounds.round(4).tolist() for name,bounds in by_clip.items()}
    report[label]=rows
    print(label,np.c_[y_levels,shell[:,:4]].round(3),flush=True)
out.write_text(json.dumps({"plane_y_bb":y_levels.tolist(),"xz_support_directions":directions.tolist(),
 "max_support":candidate,"by_clip":report},indent=2)+"\n",encoding="utf-8")
