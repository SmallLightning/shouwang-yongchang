"""Replace the two original strips and two rigid shoulder bridges with an editable v05 ribbon."""
from pathlib import Path
import base64
import hashlib
import json
import runpy
import sys
from uuid import NAMESPACE_URL,uuid5

import numpy as np

RIG=Path("asset_records/models/3D-VMD-008_v01/runtime-attachment-v01/equipment-follow/build-equipment-follow.py")
ACC=Path("asset_records/models/3D-ENM-004_v01/appearance-v14-review/fit-coat-motion.py")
SCALE=16
OLD={"front diagonal hemp strap 0-1","back diagonal hemp strap 4-5","hemp shoulder bridge 5-6","hemp shoulder bridge 6-0"}
NEW="v05 continuous crossbody hemp"

def convert(repo,base,export,out):
    project=json.loads(base.read_bytes())
    project["name"]="3D-SOL-001 archer v05 contoured shoulder"
    chest=next(v for v in project["groups"] if v["name"]=="Chest")
    wearer=next(v for v in project["groups"] if v["name"]=="V03 cross-body hemp")
    wearer["name"]="V05 continuous cross-body hemp"
    anchor=np.asarray(chest["origin"])
    tex_index=next(i for i,v in enumerate(project["textures"]) if v["name"]=="woven-hemp.png")
    tex=project["textures"][tex_index]
    pack=runpy.run_path(str(repo/RIG))["fixture"]
    access=runpy.run_path(str(repo/ACC))["accessor"]
    doc,buf=pack.read_glb(export)
    im,=doc["images"]
    view=doc["bufferViews"][im["bufferView"]]
    start=view.get("byteOffset",0)
    assert buf[start:start+view["byteLength"]]==base64.b64decode(tex["source"].split(",")[1])
    p,=doc["meshes"][0]["primitives"]
    attrs=p["attributes"]
    positions=access(doc,buf,attrs["POSITION"])*SCALE-anchor
    uv=access(doc,buf,attrs["TEXCOORD_0"])*np.asarray((tex["width"],tex["height"]))
    indices=access(doc,buf,p["indices"]).astype(int).reshape(-1,6)
    lookup={}
    vertices={}
    faces={}
    def vec(pt):
        return [round(float(w),10) for w in pt]
    for i,row in enumerate(indices):
        a,b,c,repeat,d,e=map(int,row)
        assert a==repeat and c==d
        keys=[]
        texels={}
        for j in (a,b,c,e):
            coord=vec(positions[j])
            key=lookup.setdefault(tuple(round(x,6) for x in coord),"v"+str(len(lookup)))
            vertices[key]=coord
            keys.append(key)
            texels[key]=vec(uv[j])
        faces[f"f{i}"]={"vertices":keys,"uv":texels,"texture":tex_index}
    removed={e["uuid"] for e in project["elements"] if e["name"] in OLD}
    assert len(removed)==4
    project["elements"]=[e for e in project["elements"] if e["uuid"] not in removed]
    item_id=str(uuid5(NAMESPACE_URL,"yongchang:"+NEW))
    project["elements"].append({"type":"mesh","name":NEW,"uuid":item_id,"origin":anchor.tolist(),
        "rotation":[0,0,0],"vertices":vertices,"faces":faces,"visibility":True,"export":True,
        "allow_mirror_modeling":False})

    def replace(children):
        for child in children:
            if isinstance(child,dict):
                if child["uuid"]==wearer["uuid"]:
                    assert set(child["children"])==removed
                    child["children"]=[item_id]
                    return True
                if replace(child["children"]):
                    return True
        return False
    assert replace(project["outliner"])
    doc=out/"3D-SOL-001_v05_SHOULDER_EDITABLE.bbmodel"
    doc.write_text(json.dumps(project,ensure_ascii=False,indent=2)+"\n",encoding="UTF-8")
    print("editable ribbon:",len(vertices),"vertices,",len(faces),"quads",flush=True)

if __name__=="__main__":
    convert(*map(Path,sys.argv[1:]))
