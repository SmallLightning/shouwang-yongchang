
"""Replace the flat rectangular belt with a layered, closed waist-wrap shell."""
import hashlib
import json
from pathlib import Path
import sys

old_neutral, old_peak, neutral, peak, record=map(Path,sys.argv[1:])
name="linen waist wrap"
bounds=[(14.89,.055),(15.35,.055),(15.405,.015),(15.56,.015),(15.595,.047),(15.65,0),(16.03,0)]
edge_names=("west","south","east","north")
texture_copy="guard upper rim L"

def write(src, dest):
    doc=json.loads(src.read_bytes())
    old=next(p for p in doc["elements"] if p["name"]==name)
    brown=next(p for p in doc["elements"] if p["name"]==texture_copy)
    assert old["type"]=="cube" and not old.get("rotation")
    lo,hi=old["from"],old["to"]
    assert lo[1]==bounds[0][0] and hi[1]==bounds[-1][0]
    shell={k:old[k] for k in ("name","uuid","origin","color","export")}
    shell.update(type="mesh",rotation=[0,0,0],visibility=True,allow_mirror_modeling=False)
    vertices={}
    for row,(y,inset) in enumerate(bounds):
        x0,x1=lo[0]+inset,hi[0]-inset
        z0,z1=lo[2]+inset,hi[2]-inset
        for col,(x,z) in enumerate(((x0,z0),(x0,z1),(x1,z1),(x1,z0))):
            vertices[f"w{row}-{col}"]=[round(v-p,9) for v,p in zip((x,y,z),old["origin"],strict=True)]
    faces={}
    def add(tag,points,source):
        l,t,r,b=source["uv"]
        # Existing texture tiles provide both the linen shades and the brown backing.
        faces[tag]={"vertices":points,"uv":dict(zip(points,[[l,b],[r,b],[r,t],[l,t]],strict=True)),
                    "texture":source["texture"]}
    for row in range(len(bounds)-1):
        for col,side in enumerate(edge_names):
            nex=(col+1)%4
            vertices_for_face=[f"w{row}-{col}",f"w{row}-{nex}",f"w{row+1}-{nex}",f"w{row+1}-{col}"]
            if row<=1:
                source=brown["faces"][side]
            elif row<=3:
                source=old["faces"]["south"]
            else:
                source=old["faces"][side]
            add(f"{side}-{row}",vertices_for_face,source)
    add("underside",[f"w0-{i}" for i in (3,2,1,0)],brown["faces"]["down"])
    add("top",[f"w{len(bounds)-1}-{i}" for i in range(4)],old["faces"]["up"])
    shell["vertices"]=vertices
    shell["faces"]=faces
    doc["elements"][doc["elements"].index(old)]=shell
    dest.write_text(json.dumps(doc,ensure_ascii=False,separators=(",",":"))+"\n",encoding="utf-8")
    return shell

a=write(old_neutral,neutral)
b=write(old_peak,peak)
assert a==b
sha=lambda f:hashlib.sha256(f.read_bytes()).hexdigest()
record.write_text(json.dumps({"mesh":name,"uuid":a["uuid"],"profile_y_and_inset_BB":bounds,
    "brown_bottom_BB":round(bounds[2][0]-bounds[0][0],4),
    "material_from":texture_copy,"vertex_count":len(a["vertices"]),"quad_count":len(a["faces"]),
    "neutral_sha256":sha(neutral),"peak_sha256":sha(peak)},indent=2)+"\n",encoding="utf-8")
