"""Measure whether sampled lining and harness points are exposed inside the loaded cavity."""
import json
from pathlib import Path
import runpy
import sys

import numpy as np

def verify(repo,first,final,out):
    rig=runpy.run_path(str(repo/"asset_records/models/3D-VMD-008_v01/runtime-attachment-v01/equipment-follow/build-equipment-follow.py"))
    pack=rig["fixture"]
    model=runpy.run_path(str(repo/"asset_records/models/3D-ENM-004_v01/appearance-v14-review/fit-coat-motion.py"))["Model"]
    def read(source):
        obj=object.__new__(model)
        obj.doc,obj.data=pack.read_glb(source)
        obj.nodes=obj.doc["nodes"]
        obj.ids={n["name"]:i for i,n in enumerate(obj.nodes)}
        obj.parents={c:i for i,n in enumerate(obj.nodes) for c in n.get("children",[])}
        w=obj.world({},0)
        def collect(key):
            k=obj.ids[key]
            rows=[]
            for p in obj.doc["meshes"][obj.nodes[k]["mesh"]]["primitives"]:
                v=obj.acc(p["attributes"]["POSITION"])
                f=obj.acc(p["indices"]).astype(int).reshape(-1,3)
                world=v@w[k][:3,:3].T+w[k][:3,3]
                rows.extend(world[f])
            return np.array(rows)
        return collect("quiver_body"),collect("linen_harness")
    def sample(shell,linen):
        v0,v1,v2=np.moveaxis(shell,-2,0)
        u=v1-v0
        v=v2-v0
        dd=u[:,1]*v[:,2]-u[:,2]*v[:,1]
        valid=np.abs(dd)>1e-11
        a=np.where(valid,dd,1)
        retained=[]
        accepted=0
        for pos in linen:
            y,z=pos[1:]
            qy=y-v0[:,1];qz=z-v0[:,2]
            s=(qy*v[:,2]-qz*v[:,1])/a; t=(u[:,1]*qz-u[:,2]*qy)/a
            ok=valid&(s>=-1e-9)&(t>=-1e-9)&(s+t<=1+1e-9)
            x=v0[:,0]+s*u[:,0]+t*v[:,0]
            values=np.unique(np.round(x[ok],7))
            if len(values)==4:
                accepted+=1
                if values[1]+1e-7<pos[0]<values[2]-1e-7:
                    retained.append(pos)
        return accepted,np.asarray(retained)
    s0,l0=read(first)
    s1,l1=read(final)
    assert np.array_equal(l0,l1)
    selected=l0[l0[:,:,1].max(axis=1)>.43]
    n=12
    w=np.array([(i/n,j/n,(n-i-j)/n) for i in range(n+1) for j in range(n+1-i)])
    points=np.unique(np.round(np.einsum("wa,tai->twi",w,selected).reshape(-1,3),9),axis=0)
    accepted,old=sample(s0,points)
    final_accepted,new=sample(s1,points)
    assert len(old)>0 and not len(new),(len(old),len(new))
    result={"linen_geometry_unchanged":True,"upper_linen_triangles":len(selected),
            "sampled_points":len(points),"rays_crossing_both_cavity_walls":{"first":accepted,"final":final_accepted},
            "inside_before":len(old),"inside_final":len(new),"sampling":"Every upper linen triangle at 1/12 barycentric spacing; horizontal X rays across cavity walls."}
    (out/"LINER_PROBE.json").write_text(json.dumps(result,indent=2)+"\n",encoding="UTF-8")
    print(result)
if __name__=="__main__":
    verify(*map(Path,sys.argv[1:]))
