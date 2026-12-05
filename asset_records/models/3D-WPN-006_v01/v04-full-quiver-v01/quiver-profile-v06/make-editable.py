"""Produce both editable forms of the same v06 quiver shell."""
from pathlib import Path
import base64,json
import runpy,sys
from uuid import NAMESPACE_URL,uuid5
import numpy as np

P=Path("asset_records/models/3D-WPN-006_v01")
BB=16

def uid(name):
    return str(uuid5(NAMESPACE_URL,"yongchang:v06:quiver:"+name))

def render(repo,fixture,composed,shell,out):
    helpers=runpy.run_path(str(repo/P/"v04-full-quiver-v01/check-full-quiver.py"))
    trial=helpers["Trial"](repo,fixture)
    pack=trial.rig["fixture"]
    def document(p):
        return pack.read_glb(p)
    def accessor(g,raw,i):
        return trial.fit["accessor"](g,raw,i)
    original,raw=document(repo/P/"quiver-wear-motion-v01/wear-quiver.glb")
    body,new=document(shell)
    main=json.loads(composed.read_bytes())
    m_path=out/"3D-SOL-001_v06_QUIVER_EDITABLE.bbmodel"
    old={m["name"]:m for m in main["elements"]}
    hip=next(g for g in main["groups"] if g["name"]=="Chest")
    anchor=hip["origin"]
    names=["quiver-material-0.png","quiver-material-1.png"]
    tex_id=[next(i for i,p in enumerate(main["textures"]) if p["name"]==n) for n in names]
    textures=[json.loads(json.dumps(main["textures"][i])) for i in tex_id]
    for index,image in enumerate(original["images"]):
        span=original["bufferViews"][image["bufferView"]]
        start=span.get("byteOffset",0)
        assert raw[start:start+span["byteLength"]]==base64.b64decode(textures[index]["source"].split(",")[1])
        textures[index]["id"]=str(index)

    def create(node,g,buf,transform,origin,skin,element_id):
        inside=np.asarray(origin)
        vertices={}
        faces={}
        for i,p in enumerate(g["meshes"][node["mesh"]]["primitives"]):
            rest=accessor(g,buf,p["attributes"]["POSITION"])+np.asarray(node.get("translation",[0,0,0]))
            v=transform(rest)
            norm=accessor(g,buf,p["attributes"]["TEXCOORD_0"])
            index=accessor(g,buf,p["indices"]).astype(int).reshape(-1,3)
            uv=norm*np.asarray((128,128))
            group={}
            for j,face in enumerate(index):
                keys=[]
                face_uv={}
                for k in face:
                    point=tuple(round(float(x),9) for x in v[k])
                    weld=tuple(round(x,6) for x in point)
                    key=group.setdefault(weld,f"p{i}_{len(group)}")
                    vertices[key]=[round(float(a-b),9) for a,b in zip(point,inside)]
                    keys.append(key)
                    face_uv[key]=[round(float(x),9) for x in uv[k]]
                assert len(set(keys))==3
                faces[f"f{i}_{j}"]={"vertices":keys,"uv":face_uv,"texture":skin(p["material"])}
        return {"type":"mesh","name":node["name"],"uuid":element_id,"vertices":vertices,"faces":faces,
                "origin":origin,"rotation":[0,0,0],"visibility":True,"export":True,
                "allow_mirror_modeling":False}

    newnode=body["nodes"][0]
    offset=json.loads((out/"PROFILE.json").read_bytes())["quiver_offset_from_v05"]
    def worn(v):
        return ((v@trial.q_rot.T)*trial.info["setup"]["scale"]+np.asarray(offset))*BB+np.asarray(anchor)
    generated=create(newnode,body,new,worn,anchor,lambda _:tex_id[0],old["quiver_body"]["uuid"])
    main["elements"][main["elements"].index(old["quiver_body"])]=generated
    main["name"]="3D-SOL-001 archer v06 quiver"
    m_path.write_text(json.dumps(main,ensure_ascii=False,indent=2)+"\n",encoding="UTF-8")
    def placed(v):
        return (v+np.array((0,.355,0)))*BB
    loose=[create(newnode,body,new,placed,[0,0,0],lambda _:0,uid("quiver_body"))]
    for node in original["nodes"]:
        if node["name"]=="quiver_body":
            continue
        loose.append(create(node,original,raw,placed,[0,0,0],lambda m:m,uid(node["name"])))
    grouped=uid("WPN-006 v06")
    independent={"meta":{"format_version":"5.0","model_format":"free","box_uv":False},
                 "name":"3D-WPN-006 v06 open bevelled quiver","resolution":{"width":128,"height":128},
                 "elements":loose,"groups":[{"name":"WPN-006 v06","uuid":grouped,"origin":[0,0,0],"rotation":[0,0,0]}],
                 "outliner":[{"uuid":grouped,"isOpen":True,"children":[e["uuid"] for e in loose]}],"textures":textures}
    (out/"3D-WPN-006_v06_EDITABLE.bbmodel").write_text(json.dumps(independent,ensure_ascii=False,indent=2)+"\n",encoding="UTF-8")
    print("body editable vertices",len(generated["vertices"]),"triangles",len(generated["faces"]),"loose elements",len(loose),flush=True)

if __name__=="__main__":
    render(*map(Path,sys.argv[1:]))
