"""Reshape the outer edges of the short coat while retaining the design's paired side openings."""
import hashlib
import json
from pathlib import Path
import runpy
import sys

import numpy as np

repo,basis,source,after,before_peak,after_peak,result,report=map(Path,sys.argv[1:9])
amount=float(sys.argv[9])
profiles=json.loads(Path(sys.argv[10]).read_bytes())
p=repo/"asset_records/models/3D-VMD-008_v01/runtime-attachment-v01"
pack=runpy.run_path(str(p/"equipment-follow/build-equipment-follow.py"))["fixture"]
h=runpy.run_path(str(repo/"asset_records/models/3D-ENM-004_v01/appearance-v14-review/fit-coat-motion.py"))
m=object.__new__(h["Model"])
m.doc,m.data=pack.read_glb(basis)
m.nodes=m.doc["nodes"]
m.ids={n["name"]:i for i,n in enumerate(m.nodes)}
m.parents={j:i for i,n in enumerate(m.nodes) for j in n.get("children",[])}
rest=m.world({},0)
actor=rest[m.ids["Hips"]]
start=json.loads(source.read_bytes())
end=json.loads(before_peak.read_bytes())
old={e["name"]:e for e in start["elements"]}
peak={e["name"]:e for e in end["elements"]}
targets=("front skirt panel","back skirt panel","outer skirt turn")
measure={}
for side in "LR":
    for part in targets:
        name=f"{part} {side}"
        shape=old[name]
        aim=peak[name]
        idx=m.ids[name]
        relative=np.linalg.solve(actor,rest[idx])
        transform=relative[:3,:3]
        keys=list(shape["vertices"])
        layers,rows,cols=np.array([[int(k) for k in key[1:].split("-")] for key in keys]).T
        earliest=np.array(list(shape["vertices"].values()))
        peak_verts=np.array([aim["vertices"][k] for k in keys])
        sign=-1 if side=="L" else 1
        if part=="outer skirt turn":
            heights=(earliest@transform.T+relative[:3,3]*16)[:,1]
            apex=0.31*np.array([.39,1.,.39])
            t=np.zeros(len(keys))
            for l in (0,1):
                for col in (0,1,2):
                    strip=np.flatnonzero((layers==l)&(cols==col))
                    strip=strip[np.argsort(rows[strip])]
                    y=heights[strip]
                    assert y[0]>y[-1] and amount*apex[col]<.9*(y[0]-y[-1])
                    t[strip]=apex[col]*(y[0]-y)/(y[0]-y[-1])
            shift=np.column_stack((np.zeros(len(keys)),t,np.zeros(len(keys))))
        else:
            width,rise,lateral,taper=profiles[name]["selected_actor_BB_profile"]
            extent=np.array([0.,0.,0.,0.,taper*.2,taper,1.])[cols]
            count=np.array([0,.12,.54,1.])[rows]
            horiz=(1 if part=="back skirt panel" else -1)*extent*count*width/amount
            height=extent*np.array([0.,.12,.85,1.])[rows]*rise/amount
            snug=sign*extent*count*lateral/amount
            shift=np.column_stack((snug,height,horiz))
        delta=shift@transform*amount
        edited=np.round(earliest+delta,8)
        adjusted_peak=np.round(peak_verts+delta,8)
        shape["vertices"]=dict(zip(keys,edited.tolist(),strict=True))
        aim["vertices"]=dict(zip(keys,adjusted_peak.tolist(),strict=True))
        mesh=m.doc["meshes"][m.nodes[idx]["mesh"]]
        primitive,=mesh["primitives"]
        verts=m.acc(primitive["attributes"]["POSITION"])
        faces=m.acc(primitive["indices"]).astype(int).reshape(-1,3)
        correspondence=np.argmin(np.linalg.norm(verts[:,None]-earliest/16,axis=2),axis=1)
        assert np.allclose(earliest[correspondence]/16,verts,atol=1e-7)
        applied=verts+delta[correspondence]/16
        triangles=applied[faces]
        normal=np.cross(triangles[:,1]-triangles[:,0],triangles[:,2]-triangles[:,0])
        sizes=np.linalg.norm(normal,axis=1)
        assert np.all(sizes>1e-9)
        normals=np.empty_like(applied)
        normals[faces.ravel()]=np.repeat(normal/sizes[:,None],3,axis=0)
        primitive["attributes"]["POSITION"]=pack.append_accessor(m.doc,m.data,applied.tolist(),"f","VEC3",5126,34962,True)
        primitive["attributes"]["NORMAL"]=pack.append_accessor(m.doc,m.data,normals.tolist(),"f","VEC3",5126,34962)
        sample="p0-2-1" if part=="outer skirt turn" else "p0-3-6"
        row=keys.index(sample)
        points=[(v[row]@transform.T+relative[:3,3]*16).tolist() for v in (earliest,edited)]
        measure[name]={"source_moved_vertices":int(np.count_nonzero(np.linalg.norm(delta,axis=1))),"control":sample,
                       "hip_BB_before_after":points,"max_vertex_delta_BB":float(np.linalg.norm(delta,axis=1).max())}
m.doc["asset"]["generator"]="v19 Blockbench neutral short-coat mesh surfaces"
pack.write_glb(m.doc,m.data,result)
for dst,value in ((after,start),(after_peak,end)):
    dst.write_text(json.dumps(value,ensure_ascii=False,separators=(",",":"))+"\n",encoding="utf-8")
result_json={"scale":amount,"v18_neutral_model_sha256":hashlib.sha256(source.read_bytes()).hexdigest(),
             "v18_base_glb_sha256":hashlib.sha256(basis.read_bytes()).hexdigest(),"hip_frame_controls":measure}
report.write_text(json.dumps(result_json,indent=2)+"\n",encoding="utf-8")

