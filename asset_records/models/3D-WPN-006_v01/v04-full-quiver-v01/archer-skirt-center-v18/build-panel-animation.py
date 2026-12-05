"""Export a Dora panel morph from two directly editable Blockbench shapes."""
import hashlib
import json
from pathlib import Path
import runpy
import sys

import numpy as np

repo,baseline,neutral,target,output,record=map(Path,sys.argv[1:])
base=repo/"asset_records/models/3D-VMD-008_v01/runtime-attachment-v01"
parts=runpy.run_path(str(base/"equipment-follow/build-equipment-follow.py"))
pack=parts["fixture"]
m=runpy.run_path(str(repo/"asset_records/models/3D-ENM-004_v01/appearance-v14-review/fit-coat-motion.py"))
access=m["accessor"]
src,goal=(json.loads(p.read_bytes()) for p in (neutral,target))
assert {k:v for k,v in src.items() if k!="elements"}=={k:v for k,v in goal.items() if k!="elements"}
assert len(src["elements"])==len(goal["elements"])
source={e["name"]:e for e in src["elements"]}
end={e["name"]:e for e in goal["elements"]}
assert source.keys()==end.keys()
panels={k for k in source if source[k]!=end[k]}
assert panels and panels<={"front skirt panel L","front skirt panel R"}
gltf,binary=pack.read_glb(baseline)
owners={node["name"]:i for i,node in enumerate(gltf["nodes"])}
clip=next(x for x in gltf["animations"] if x["name"]=="DeepBend")
assert not any(c["target"]["path"]=="weights" for c in clip["channels"])
times=pack.append_accessor(gltf,binary,[[0],[.5],[1]],"f","SCALAR",5126,with_bounds=True)
weights=pack.append_accessor(gltf,binary,[[0],[1],[0]],"f","SCALAR",5126)
details={}
for panel in sorted(panels):
    e,z=source[panel],end[panel]
    assert {k:v for k,v in e.items() if k!="vertices"}=={k:v for k,v in z.items() if k!="vertices"}
    assert e["vertices"].keys()==z["vertices"].keys()
    vertices=list(e["vertices"])
    root_indices=np.array([vertex.split("-")[1]=="0" for vertex in vertices])
    original=np.array([e["vertices"][k] for k in vertices])/16
    desired=np.array([z["vertices"][k] for k in vertices])/16
    assert np.array_equal(original[root_indices],desired[root_indices])
    node=owners[panel]
    mesh=gltf["meshes"][gltf["nodes"][node]["mesh"]]
    prim,=mesh["primitives"]
    attr=prim["attributes"]
    points=access(gltf,binary,attr["POSITION"])
    normals=access(gltf,binary,attr["NORMAL"])
    faces=access(gltf,binary,prim["indices"]).astype(int).reshape(-1,3)
    correspondence=np.argmin(np.linalg.norm(points[:,None]-original,axis=2),axis=1)
    assert np.allclose(points,original[correspondence],atol=1e-7)
    d=desired[correspondence]-original[correspondence]
    new=(points+d)[faces]
    normal=np.cross(new[:,1]-new[:,0],new[:,2]-new[:,0])
    norm=np.linalg.norm(normal,axis=1)
    assert np.all(norm>1e-10)
    output_normals=np.empty_like(points)
    output_normals[faces.ravel()]=np.repeat(normal/norm[:,None],3,axis=0)
    mesh["weights"]=[0]
    prim["targets"]=[{
       "POSITION":pack.append_accessor(gltf,binary,d.tolist(),"f","VEC3",5126,34962,True),
       "NORMAL":pack.append_accessor(gltf,binary,(output_normals-normals).tolist(),"f","VEC3",5126,34962),
    }]
    clip["channels"].append({"sampler":len(clip["samplers"]), "target":{"node":node,"path":"weights"}})
    clip["samplers"].append({"input":times,"output":weights,"interpolation":"LINEAR"})
    details[panel]={"locked_render_vertices":int(np.count_nonzero(root_indices[correspondence])),"triangles":len(faces)}

gltf["asset"]["generator"]="Blockbench neutral and target surfaces; local v17 Dora profile"
pack.write_glb(gltf,binary,output)
def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()
details={"runtime_sha256":sha(output),"existing_rig_glb_sha256":sha(baseline),"neutral_BBMODEL_sha256":sha(neutral),
          "target_BBMODEL_sha256":sha(target),"clip":"DeepBend","weight_keys":[[0,0],[.5,1],[1,0]],"panels":details}
record.write_text(json.dumps(details,indent=2)+"\n",encoding="utf-8")

