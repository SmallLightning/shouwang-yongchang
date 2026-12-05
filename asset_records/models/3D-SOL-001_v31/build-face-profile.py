
"""Replace the stacked lower face with a single faceted jaw and bevel the nose."""
import hashlib
import json
from pathlib import Path
import sys

src0,src1,out0,out1,details=map(Path,sys.argv[1:])
removed={"cheek falloff","chin"}
profiles={
    "face block":[
        (25.10,1.58,-2.43,1.79,.37,.34),
        (25.46,2.08,-2.68,2.12,.49,.43),
        (26.08,2.66,-2.93,2.37,.53,.47),
        (26.68,3.09,-3.12,2.54,.49,.49),
        (27.46,3.39,-3.12,2.62,.41,.45),
        (29.77,3.41,-3.12,2.62,.35,.37),
        (32.53,3.41,-3.12,2.62,.35,.37),
    ],
    "nose":[
        (27.52,.19,-3.25,-3.04,.048,.04),
        (27.69,.27,-3.365,-3.04,.062,.045),
        (27.95,.235,-3.34,-3.04,.056,.045),
        (28.27,.185,-3.255,-3.04,.048,.035),
        (28.57,.155,-3.157,-3.04,.040,.028),
    ],
}
directions=("north","west","south","south","south","east","north","north")

def shell(old, rings):
    item={key:old[key] for key in ("name","uuid","origin","color","export")}
    item.update(type="mesh",rotation=[0,0,0],visibility=True,allow_mirror_modeling=False)
    vertices={}
    faces={}
    for row,(y,x,front,back,f,b) in enumerate(rings):
        corners=[(-x+f,front),(-x,front+f),(-x,back-b),(-x+b,back),
                 (x-b,back),(x,back-b),(x,front+f),(x-f,front)]
        for i,(a,z) in enumerate(corners):
            vertices[f"r{row}-{i}"]=[round(v-u,9) for v,u in zip((a,y,z),old["origin"],strict=True)]
    def face(label,order,uv,texture):
        faces[label]={"vertices":order,"uv":dict(zip(order,uv,strict=True)),"texture":texture}
    for row in range(len(rings)-1):
        for i,d in enumerate(directions):
            j=(i+1)%8
            p,q,r,s=(f"r{row}-{i}",f"r{row}-{j}",f"r{row+1}-{j}",f"r{row+1}-{i}")
            tile=old["faces"][d]
            a,b,c,e=tile["uv"]
            face(f"{row}-{i}a",[p,q,r],[(a,e),(c,e),(c,b)],tile["texture"])
            face(f"{row}-{i}b",[p,r,s],[(a,e),(c,b),(a,b)],tile["texture"])
    for row,d,reverse in ((0,"down",True),(len(rings)-1,"up",False)):
        tile=old["faces"][d]
        a,b,c,e=tile["uv"]
        ring=[f"r{row}-{i}" for i in range(8)]
        for i in range(1,7):
            order=[ring[0],ring[i],ring[i+1]]
            if reverse:order.reverse()
            face(f"{d}-{i}",order,[(a,b),(c,b),(a,e)],tile["texture"])
    item.update(vertices=vertices,faces=faces)
    return item

def build(src,dest):
    doc=json.loads(src.read_bytes())
    old={p["name"]:p for p in doc["elements"] if p["name"] in removed|profiles.keys()}
    assert set(old)==removed|profiles.keys()
    ids={old[name]["uuid"] for name in removed}
    def drop(rows):
        result=[]
        for row in rows:
            if isinstance(row,str):
                if row not in ids:
                    result.append(row)
            else:
                if "children" in row:
                    row["children"]=drop(row["children"])
                result.append(row)
        return result
    items={name:shell(old[name],rings) for name,rings in profiles.items()}
    doc["elements"]=[items.get(p["name"],p) for p in doc["elements"] if p["name"] not in removed]
    doc["outliner"]=drop(doc["outliner"])
    dest.write_text(json.dumps(doc,ensure_ascii=False,separators=(",",":"))+"\n",encoding="utf-8")
    return items

neutral=build(src0,out0)
assert build(src1,out1)==neutral
sha=lambda f:hashlib.sha256(f.read_bytes()).hexdigest()
details.write_text(json.dumps({"removed_stack_parts":sorted(removed),"replacement_names":list(neutral),
  "profile_BB":profiles,"new_mesh_statistics":{n:{"vertices":len(m["vertices"]),"triangles":len(m["faces"])} for n,m in neutral.items()},
  "neutral_source_sha256":sha(out0),"peak_source_sha256":sha(out1)},indent=2)+"\n",encoding="utf-8")
