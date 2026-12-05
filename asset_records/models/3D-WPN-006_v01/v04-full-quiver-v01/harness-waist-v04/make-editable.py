"""Add the fitted waist receivers to the editable archer's existing Hips group."""
from copy import deepcopy
from pathlib import Path
import base64
import json
import runpy
import sys
from uuid import NAMESPACE_URL,uuid5

import numpy as np

RIG=Path("asset_records/models/3D-VMD-008_v01/runtime-attachment-v01/equipment-follow/build-equipment-follow.py")
ACC=Path("asset_records/models/3D-ENM-004_v01/appearance-v14-review/fit-coat-motion.py")
SCALE=16

def uid(name):
    return str(uuid5(NAMESPACE_URL,"yongchang:sol001:v04:sash:"+name))

def convert(repo,base,export,out):
    src=json.loads(base.read_bytes())
    project=deepcopy(src)
    project["name"]="3D-SOL-001 archer v04 waist pockets"
    hip=next(v for v in project["groups"] if v["name"]=="Hips")
    anchor=np.asarray(hip["origin"])
    t=next(i for i,p in enumerate(project["textures"]) if p["name"]=="woven-hemp.png")
    tex=project["textures"][t]
    dims=np.asarray((tex["width"],tex["height"]))
    pack=runpy.run_path(str(repo/RIG))["fixture"]
    access=runpy.run_path(str(repo/ACC))["accessor"]
    doc,buf=pack.read_glb(export)
    image,=doc["images"]
    view=doc["bufferViews"][image["bufferView"]]
    start=view.get("byteOffset",0)
    png=buf[start:start+view["byteLength"]]
    assert png==base64.b64decode(tex["source"].split(",")[1])
    additions=[]
    def ring(flat):
        edges={(int(a),int(b)) for tri in flat.reshape(2,3) for a,b in zip(tri,np.roll(tri,-1))}
        path={a:b for a,b in edges if (b,a) not in edges}
        assert len(path)==4
        order=[min(path)]
        for _ in range(3):
            order.append(path[order[-1]])
        assert path[order[-1]]==order[0]
        return order
    def vec(v):
        return [round(float(x),10) for x in v]
    for n in doc["nodes"]:
        name=n["name"]
        prim,=doc["meshes"][n["mesh"]]["primitives"]
        positions=access(doc,buf,prim["attributes"]["POSITION"])*SCALE-anchor
        uv=access(doc,buf,prim["attributes"]["TEXCOORD_0"])*dims
        faces=access(doc,buf,prim["indices"]).astype(int).reshape(-1,6)
        lookup={}
        vertices={}
        flat={}
        for i,face in enumerate(faces):
            order=ring(face)
            names=[]
            current={}
            for j in order:
                point=vec(positions[j])
                key=lookup.setdefault(tuple(round(x,6) for x in point),"p"+str(len(lookup)))
                vertices[key]=point
                current[key]=vec(uv[j])
                names.append(key)
            flat[f"f{i}"]={"vertices":names,"uv":current,"texture":t}
        assert len(vertices)==8 and len(flat)==6
        additions.append({"type":"mesh","name":name,"uuid":uid(name),"origin":anchor.tolist(),
                          "rotation":[0,0,0],"vertices":vertices,"faces":flat,
                          "visibility":True,"export":True,"allow_mirror_modeling":False})
    def group(children):
        for child in children:
            if isinstance(child,dict):
                if child["uuid"]==hip["uuid"]:
                    return child
                found=group(child["children"])
                if found:
                    return found
    content=group(project["outliner"])
    assert content is not None and len(additions)==4
    label="V04 linen sash pockets"
    project["groups"].append({"name":label,"origin":anchor.tolist(),"uuid":uid(label),
                              "rotation":[0,0,0],"color":3,"export":True})
    content["children"].append({"uuid":uid(label),"isOpen":True,"children":[n["uuid"] for n in additions]})
    project["elements"].extend(additions)
    assert project["animations"]==src["animations"] and project["textures"]==src["textures"]
    assert project["elements"][:-4]==src["elements"]
    out.write_text(json.dumps(project,ensure_ascii=False,indent=2)+"\n",encoding="UTF-8")

if __name__=="__main__":
    convert(*map(Path,sys.argv[1:]))
