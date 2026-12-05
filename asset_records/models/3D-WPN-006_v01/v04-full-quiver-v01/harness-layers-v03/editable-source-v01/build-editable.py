"""Rebuild the validated v03 archer as an editable R1 Blockbench project."""
from base64 import b64encode
from collections import Counter
from copy import deepcopy
from io import BytesIO
from itertools import product
import json
from pathlib import Path
import runpy
import sys
from uuid import NAMESPACE_URL, uuid5

import numpy as np
from PIL import Image

ASSETS=Path("asset_records/models")
WR=ASSETS/"3D-WPN-006_v01/v04-full-quiver-v01"
BASE=Path("tasks/TEAM-ASSET-001/B/dora-preview-v01/walk-contact-v01/forward-travel-v04/candidates/3D-SOL-001")
SCALE=16.0

def uid(name):
    return str(uuid5(NAMESPACE_URL,"yongchang:sol001:v03:editable:"+name))

def write_json(path,data):
    path.write_text(json.dumps(data,ensure_ascii=False,indent=2)+"\n",encoding="UTF-8")

def angle_zyx(r):
    cos_y=np.hypot(r[0,0],r[1,0])
    y=np.arctan2(-r[2,0],cos_y)
    if cos_y<1e-9:
        x=0
        z=np.arctan2(-r[0,1],r[1,1])
    else:
        x=np.arctan2(r[2,1],r[2,2])
        z=np.arctan2(r[1,0],r[0,0])
    return np.degrees((x,y,z)).tolist()

def round_vec(x):
    return [round(float(v),10) for v in x]

def build(repo,fixture,out):
    inputs=repo/WR/"harness-layers-v03"
    recorded=json.loads((inputs/"INPUTS.json").read_bytes())
    checker=runpy.run_path(str(repo/WR/"check-full-quiver.py"))
    for name,digest in recorded.items():
        assert checker["sha"](fixture/name)==digest,name
    source=json.loads((repo/BASE/"model.bbmodel").read_bytes())
    chosen=json.loads((inputs/"SHOULDER.json").read_bytes())
    collar=json.loads((inputs/"COLLAR.json").read_bytes())
    old_asset=repo/ASSETS/"3D-SOL-001_v01/3D-SOL-001_gray_DRAFT_v01.bbmodel"
    authored={el["name"]:el for el in json.loads(old_asset.read_bytes())["elements"]}
    model=deepcopy(source)
    model["name"]="3D-SOL-001 archer v03 editable"
    trial=checker["Trial"](repo,fixture)
    setup=trial.rig
    api=setup["fixture"]
    access=trial.fit["accessor"]
    doc=lambda name:api.read_glb(fixture/name)
    seen={}
    texture_dir=out/"textures"
    texture_dir.mkdir(parents=True,exist_ok=False)

    def texture(g,buffer,material,label,is_actor=False):
        skin=g["materials"][material]["pbrMetallicRoughness"]
        assert tuple(skin.get("baseColorFactor",(1,1,1,1)))==(1,1,1,1)
        index=skin["baseColorTexture"]["index"]
        image=g["images"][g["textures"][index]["source"]]
        view=g["bufferViews"][image["bufferView"]]
        begin=view.get("byteOffset",0)
        pixels=bytes(buffer[begin:begin+view["byteLength"]])
        if pixels in seen:
            return seen[pixels]
        i=0 if is_actor else len(model["textures"])
        width,height=Image.open(BytesIO(pixels)).size
        path=f"textures/{label}.png"
        (out/path).write_bytes(pixels)
        t=deepcopy(source["textures"][0])
        t.update({"id":str(i),"name":label+".png","path":"","relative_path":path,
                  "source":"data:image/png;base64,"+b64encode(pixels).decode("ascii"),
                  "width":width,"height":height,"uv_width":width,"uv_height":height,
                  "internal":True,"saved":False,"uuid":uid("texture/"+label)})
        if is_actor:
            model["textures"][0]=t
            model["resolution"]={"width":width,"height":height}
        else:
            model["textures"].append(t)
        seen[pixels]=i
        return i

    actor,actor_data=doc("actor-lapel.glb")
    texture(actor,actor_data,0,"archer-v03",True)
    collar_ids={}
    for e in model["elements"]:
        if e["name"] not in ("cross linen collar","short linen collar"):
            continue
        collar_ids[e["name"]]=e["uuid"]
        e["autouv"]=0
        for face in e["faces"].values():
            shift=collar["atlas_original_size"][0]
            u0,v0,u1,v1=face["uv"]
            face["uv"]=[u0+shift,v0,u1+shift,v1]
        if e["name"]=="cross linen collar":
            f=collar["variants"]["lapel"]["trim_lower_collar_fraction"]
            e["from"][1]=round(e["from"][1]+f*(e["to"][1]-e["from"][1]),10)
    assert len(collar_ids)==2
    anchors={item["name"]:item for item in source["groups"]}

    def outline(nodes,u):
        for item in nodes:
            if isinstance(item,dict):
                if item["uuid"]==u:
                    return item
                x=outline(item["children"],u)
                if x:
                    return x
        return None

    def attach(label,parent,elements):
        g=anchors[parent]
        element_ids=[element["uuid"] for element in elements]
        model["groups"].append({"name":label,"uuid":uid(label),"origin":g["origin"],
                                "rotation":[0,0,0],"color":3,"export":True})
        outline(model["outliner"],g["uuid"])["children"].append(
            {"uuid":uid(label),"isOpen":True,"children":element_ids})
        model["elements"].extend(elements)

    art,art_raw=doc("shoulder-fit.glb")
    tex=texture(art,art_raw,0,"woven-hemp")
    a,w=chosen["front"]
    r,b=chosen["rear"]
    crest=chosen["selected_crest"]
    segments=(
        (a,w,(1,0,2),(0,0,-1)),
        (r,b,(1,0,2),(0,0,1)),
        (b,crest,(2,0,1),(0,1,0)),
        (crest,a,(2,0,1),(0,1,0)),
    )
    cubes=[]
    cube_errors={}
    all_fitted=np.empty((0,3))
    for node,(s,e,axes,raw_normal) in zip(art["nodes"],segments,strict=True):
        name=node["name"]
        p=art["meshes"][node["mesh"]]["primitives"][0]
        verts=access(art,art_raw,p["attributes"]["POSITION"])*SCALE
        all_fitted=np.concatenate((all_fitted,verts))
        start,end=np.array(s),np.array(e)
        d=end-start
        d/=np.linalg.norm(d)
        norm=np.asarray(raw_normal)-np.dot(raw_normal,d)*d
        norm/=np.linalg.norm(norm)
        long,wide,thin=axes
        rot=np.empty((3,3))
        rot[:,long]=d
        rot[:,wide]=np.cross(d,norm)
        rot[:,thin]=norm
        if np.linalg.det(rot)<0:
            rot[:,wide]*=-1
        center=(start+end)*SCALE*.5
        local=(verts-center)@rot
        bounds=local.min(axis=0),local.max(axis=0)
        all_corners=np.array(list(product(*zip(*bounds))))@rot.T+center
        gap=np.linalg.norm(all_corners[:,None]-verts[None,:],axis=-1)
        max_error=float(max(gap.min(axis=0).max(),gap.min(axis=1).max()))
        assert max_error<.00002
        cube_errors[name]=max_error
        block=deepcopy(authored[name.rsplit(" ",1)[0]])
        block.update({"name":name,"uuid":uid(name),"autouv":0,"origin":round_vec(center),
                      "from":round_vec(center+bounds[0]),"to":round_vec(center+bounds[1]),
                      "rotation":angle_zyx(rot),"allow_mirror_modeling":False})
        for f in block["faces"].values():
            f["texture"]=tex
        cubes.append(block)
    attach("V03 cross-body hemp","Chest",cubes)

    def cycle(i):
        edges=Counter((int(a),int(b)) for t in i.reshape(2,3) for a,b in zip(t,np.roll(t,-1)))
        open_edges=[(a,b) for a,b in edges if not edges.get((b,a))]
        assert len(open_edges)==4
        successor=dict(open_edges)
        it=next(iter(successor))
        out=[it]
        for _ in range(3):
            it=successor[it]
            out.append(it)
        assert successor[it]==out[0]
        return out

    prop_info={}
    prop_points=[]
    def prop(which,parent,rot,factor,offset):
        g,raw=doc(which+".glb")
        items=[]
        anchor=np.asarray(anchors[parent]["origin"])
        for n in g["nodes"]:
            assert not any(key in n for key in ("matrix","rotation","scale","children"))
            name=n["name"]
            pos={}
            faces={}
            for pi,p in enumerate(g["meshes"][n["mesh"]]["primitives"]):
                assert p.get("mode",4)==4
                m=p["material"]
                t=texture(g,raw,m,which+"-material-"+str(m))
                tex_size=np.array((model["textures"][t]["width"],model["textures"][t]["height"]))
                local=access(g,raw,p["attributes"]["POSITION"])+np.asarray(n.get("translation",[0,0,0]))
                transformed=((local@rot.T)*factor+offset)*SCALE
                prop_points.extend(transformed+anchor)
                uv=access(g,raw,p["attributes"]["TEXCOORD_0"])*tex_size
                ids=access(g,raw,p["indices"]).astype(int)
                assert len(ids)%6==0 and len(local)==(len(ids)//6)*4
                lookup={}
                for j,block in enumerate(ids.reshape(-1,6)):
                    verts=cycle(block)
                    assert set(verts)==set(range(4*j,4*j+4))
                    corner_ids=[]
                    face_uv={}
                    for i in verts:
                        xyz=round_vec(transformed[i])
                        weld=(i//24,*[round(v,6) for v in xyz])
                        key=lookup.setdefault(weld,f"{pi}v{len(lookup):04x}")
                        pos[key]=xyz
                        corner_ids.append(key)
                        face_uv[key]=round_vec(uv[i])
                    faces[f"{pi}f{j:04x}"]={"vertices":corner_ids,"uv":face_uv,"texture":t}
            assert pos and faces
            items.append({"type":"mesh","name":name,"uuid":uid(which+"/"+name),
                          "origin":anchor.tolist(),"rotation":[0,0,0],"vertices":pos,"faces":faces,
                          "visibility":True,"export":True,"allow_mirror_modeling":False})
            prop_info[name]={"parent":parent,"vertices":len(pos),"quads":len(faces)}
        attach("Five-arrow quiver" if which=="quiver" else "C4 bow",parent,items)
    qcfg=trial.info["setup"]
    prop("quiver","Chest",trial.q_rot,qcfg["scale"],np.asarray(chosen["quiver_offset"]))
    bcfg=trial.shaft_key
    prop("bow","HandL",trial.bow_rot,bcfg["scale"],np.asarray(bcfg["offset"]))

    initial=access(actor,actor_data,actor["meshes"][0]["primitives"][0]["attributes"]["POSITION"])*SCALE
    bounds=np.concatenate((initial,all_fitted,np.asarray(prop_points)))
    name="3D-SOL-001_v03_EDITABLE.bbmodel"
    metrics={"archer_units":round_vec(np.ptp(initial,axis=0)),
             "full_neutral_units":round_vec(np.ptp(bounds,axis=0)),
             "scale":SCALE,"range_min":round_vec(bounds.min(axis=0)),"range_max":round_vec(bounds.max(axis=0)),
             "bone_count":len(source["groups"]),"animations":[a["name"] for a in model["animations"]],
             "original_character_cubes":len(source["elements"]),"collar_uuids":collar_ids,
             "harness_cube_corner_errors":cube_errors,"equipment_meshes":prop_info}
    assert source["animations"]==model["animations"]
    write_json(out/name,model)
    write_json(out/"PLAN.json",{"target_size":{"blockbench_units":metrics["full_neutral_units"],
               "fit_policy":"Keep exact v04 source scale and v03 neutral equipment pose; no rescale to Minecraft blocks."},
               "existing_source":str(BASE/"model.bbmodel"),"harness_cubes":cubes,
               "equipment_meshes":prop_info,"blocks_per_source_unit":SCALE})
    write_json(out/"PARITY.json",metrics)
    print(json.dumps(metrics,ensure_ascii=False,indent=2),flush=True)

if __name__=="__main__":
    build(*map(Path,sys.argv[1:]))
