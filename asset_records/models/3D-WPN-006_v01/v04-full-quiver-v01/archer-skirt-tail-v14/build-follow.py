"""Write BBMODEL corrections and the equivalent local fixture, retaining existing motion."""
from copy import deepcopy
import hashlib
import json
import math
from pathlib import Path
import runpy
import sys
from uuid import UUID, uuid5

import numpy as np

repo,old_source,old_glb,profiles,new_source,new_glb,summary=map(Path,sys.argv[1:])
source=json.loads(old_source.read_bytes())
fit=json.loads(profiles.read_bytes())["local_peak_rx_deg_y_bb_z_bb"]
base_path=repo/"asset_records/models/3D-VMD-008_v01/runtime-attachment-v01"
pack=runpy.run_path(str(base_path/"equipment-follow/build-equipment-follow.py"))["fixture"]
data,buf=pack.read_glb(old_glb)
labels={
    "front skirt panel L":"front skirt follow L","front skirt panel R":"front skirt follow R",
    "back skirt panel R":"back skirt follow R","short sash tab":"short sash follow",
    "tall sash tab":"tall sash follow",
}
closures={x["name"]:x for x in source["elements"] if x["name"] in labels}
ids={n["name"]:i for i,n in enumerate(data["nodes"])}
parent={j:i for i,node in enumerate(data["nodes"]) for j in node.get("children",[])}
wraps={}
wrap_id={}
def insert(seq,old,new):
    for i,item in enumerate(seq):
        if item==old:
            seq[i]={"uuid":new,"isOpen":False,"children":[old]}
            return True
        if isinstance(item,dict) and insert(item["children"],old,new):
            return True
    return False

for label,element in closures.items():
    i=ids[label]
    n=data["nodes"][i]
    group=labels[label]
    uid=str(uuid5(UUID(element["uuid"]),"v14 cloth adjustment group"))
    source["groups"].append({"name":group,"uuid":uid,"origin":element["origin"],"rotation":[0,0,0],
        "export":True,"isOpen":False,"visibility":True,"children":[]})
    assert insert(source["outliner"],element["uuid"],uid),label
    wrapper=len(data["nodes"])
    j=parent[i]
    data["nodes"][j]["children"]=[wrapper if k==i else k for k in data["nodes"][j]["children"]]
    data["nodes"].append({"name":group,"translation":n.pop("translation"),"children":[i]})
    wraps[label]=wrapper
    wrap_id[label]=uid

def weight(t,name):
    if name=="bend":
        return 1-abs(2*t-1)
    cosine=math.cos(2*math.pi*t)
    return (1+(cosine if name=="front_register" else -cosine))/2

def keyframe(group,channel,t,xyz):
    return {"channel":channel,"time":float(t),"interpolation":"linear",
       "uuid":str(uuid5(UUID(group),f"v14 {channel} {t:.8f}")),
       "data_points":[{name:format(value,".12g") for name,value in zip("xyz",xyz)}]}

def add(animation,nd,path,times,values,type_):
    kind="SCALAR"
    input_=pack.append_accessor(data,buf,[[t] for t in times],"f",kind,5126,with_bounds=True)
    output=pack.append_accessor(data,buf,values,"f",type_,5126)
    k=len(animation["samplers"])
    animation["samplers"].append({"input":input_,"output":output,"interpolation":"LINEAR"})
    animation["channels"].append({"sampler":k,"target":{"node":nd,"path":path}})

added=[]
for a,b in zip(source["animations"],data["animations"],strict=True):
    assert a["name"]==b["name"]
    name=a["name"]
    if name not in fit:
        continue
    for label,settings in fit[name].items():
        if not any(abs(v)>1e-8 for v in settings["peak"]):
            continue
        kind=settings["weight"]
        stage=np.linspace(0,1,25) if kind!="bend" or "pivot" in settings else (0,.5,1)
        poses=[np.asarray(settings["peak"])*weight(t,kind) for t in stage]
        pivot=np.asarray(settings.get("pivot",(0,0,0)),dtype=float)
        # Move the rotational center up to the hem while leaving the baseline joint frame intact.
        side_rotation=math.radians(closures[label].get("rotation",[0,0,0])[2])
        pivot=np.array([pivot[0]*math.cos(side_rotation)-pivot[1]*math.sin(side_rotation),
             pivot[0]*math.sin(side_rotation)+pivot[1]*math.cos(side_rotation),pivot[2]])
        angles=[[float(a),0,0] for a,_,_ in poses]
        position=[]
        for angle,y,z in poses:
            r=math.radians(angle)
            turned=np.array([pivot[0],pivot[1]*math.cos(r)-pivot[2]*math.sin(r),
                             pivot[1]*math.sin(r)+pivot[2]*math.cos(r)])
            position.append((np.asarray((0,y,z))+pivot-turned).tolist())
        uid=wrap_id[label]
        a["animators"][uid]={"name":labels[label],"type":"bone",
             "keyframes":[keyframe(uid,"rotation",t,r) for t,r in zip(stage,angles)]+
                         [keyframe(uid,"position",t,p) for t,p in zip(stage,position)]}
        quat=[[math.sin(math.radians(x[0])/2),0,0,math.cos(math.radians(x[0])/2)] for x in angles]
        add(b,wraps[label],"rotation",stage,quat,"VEC4")
        node_translation=np.asarray(data["nodes"][wraps[label]]["translation"])
        add(b,wraps[label],"translation",stage,[(node_translation+np.asarray(p)/16).tolist() for p in position],"VEC3")
        added.append({"clip":name,"node":labels[label],"keyframe_count_per_channel":len(stage)})

data["asset"]["generator"]="Blockbench v10 native mesh lineage; local v14 cloth animation fixture"
new_source.write_text(json.dumps(source,ensure_ascii=False,separators=(",",":"))+"\n",encoding="utf-8")
pack.write_glb(data,buf,new_glb)
def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()
summary.write_text(json.dumps({"source_sha256":sha(new_source),"runtime_sha256":sha(new_glb),
   "v12_source_sha256":sha(old_source),"v12_glb_sha256":sha(old_glb),"added_render_groups":labels,
   "added_tracks":added,"route":"v12 Dora GLB fixture with auxiliary cloth channels; original settled rig and GLB streams retained"},
   indent=2)+"\n",encoding="utf-8")
print(added,flush=True)

