"""Refine the visible shoulder transition and retain skin coverage behind each cuff."""
from copy import deepcopy
import json
from pathlib import Path
import sys

source,target,profile=map(Path,sys.argv[1:])
doc=json.loads(source.read_bytes())
specs={}

def loft(element,sections,axis):
    root=element["origin"]
    obj={key:deepcopy(element[key]) for key in ("name","origin","uuid")}
    obj["rotation"]=element.get("rotation",[0,0,0])
    obj.update({"type":"mesh","color":0,"export":True,"visibility":True,
                "render_order":"default","vertices":{},"faces":{}})
    labels={"y":("north","east","east","south","south","west","west","north"),
            "x":("north","north","down","south","south","south","up","north")}[axis]
    # Faces follow the original cube's UV regions. The corner facets share the adjacent cloth/skin region.
    def source_uv(label):
        face=element["faces"][label]
        return face["texture"],face["uv"]
    def point(t,u,v):
        p=(u,t,v) if axis=="y" else (t,-u,v)
        return [round(a-b,6) for a,b in zip(p,root)]
    for i,(t,a,b,c,d,bevel) in enumerate(sections):
        ring=((a+bevel,c),(b-bevel,c),(b,c+bevel),(b,d-bevel),
              (b-bevel,d),(a+bevel,d),(a,d-bevel),(a,c+bevel))
        for j,(u,v) in enumerate(ring):
            obj["vertices"][f"r{i}v{j}"]=point(t,u,v)
    for i in range(len(sections)-1):
        for j,label in enumerate(labels):
            k=(j+1)%8
            seq=[f"r{i}v{j}",f"r{i}v{k}",f"r{i+1}v{k}",f"r{i+1}v{j}"]
            tex,(a,b,c,d)=source_uv(label)
            count=len(sections)-1
            y=b+(d-b)*i/count
            yy=b+(d-b)*(i+1)/count
            uv=[[a,y],[c,y],[c,yy],[a,yy]]
            obj["faces"][f"f{i}_{j}"]={"vertices":seq,"texture":tex,"uv":dict(zip(seq,uv))}
    for ridge,direction in ((0,1),(len(sections)-1,-1)):
        t,a,b,c,d,_=sections[ridge]
        center=f"cap{ridge}"
        obj["vertices"][center]=point(t,(a+b)/2,(c+d)/2)
        label=("up" if direction==1 else "down") if axis=="y" else ("east" if direction==1 else "west")
        tex,(u,v,uu,vv)=source_uv(label)
        ruv=[[u+(uu-u)*x,v+(vv-v)*y] for x,y in
             ((.22,0),(.78,0),(1,.22),(1,.78),(.78,1),(.22,1),(0,.78),(0,.22))]
        for j in range(8):
            k=(j+direction)%8
            f=[f"r{ridge}v{j}",center,f"r{ridge}v{k}"]
            uv=[ruv[j],[(u+uu)/2,(v+vv)/2],ruv[k]]
            obj["faces"][f"cap{ridge}_{j}"]={"vertices":f,"texture":tex,"uv":dict(zip(f,uv))}
    specs[element["name"]]={"axis":axis,"sections":sections}
    return obj

def mirror_arm(profile,side):
    return profile if side=="R" else [(t,-b,-a,c,d,e) for t,a,b,c,d,e in profile]

def mirror_shoulder(profile,side):
    return profile if side=="R" else [(-t,a,b,c,d,e) for t,a,b,c,d,e in profile[::-1]]

drape=[
    (3.22,-23.15,-22.76,-1.53,1.50,.08),
    (2.83,-23.42,-22.61,-1.71,1.66,.09),
    (2.55,-23.47,-22.55,-1.74,1.67,.08),
    (-2.55,-23.47,-22.55,-1.74,1.67,.08),
    (-2.83,-23.42,-22.61,-1.71,1.66,.09),
    (-3.22,-23.15,-22.76,-1.53,1.50,.08),
]
# The rounded elbow extends behind the turned cuff. The original palm and wrist pieces keep their envelope.
forearm=[
    (19.29,4.43,5.16,-.57,.17,.14),
    (19.04,4.21,5.39,-.86,.47,.19),
    (18.66,4.05,5.64,-1.04,.72,.20),
    (18.22,4.00,5.73,-1.17,.85,.15),
    (17.35,4.00,5.73,-1.17,.85,.10),
    (16.40,4.00,5.73,-1.17,.85,.07),
    (14.03,4.00,5.73,-1.17,.85,.04),
]
shoulder=[
    (3.51,-22.92,-22.28,-1.43,1.48,.09),
    (3.23,-23.10,-22.08,-1.58,1.61,.12),
    (2.84,-23.08,-22.05,-1.62,1.76,.12),
    (2.36,-22.98,-22.12,-1.54,1.73,.09),
]
facet=[
    (22.75,3.64,5.53,-1.55,1.56,.10),
    (22.53,3.60,5.60,-1.66,1.63,.16),
    (21.95,3.61,5.61,-1.65,1.62,.16),
    (21.73,3.65,5.57,-1.54,1.52,.10),
]
for index,element in enumerate(doc["elements"]):
    name=element["name"]
    if name=="upper shoulder drape":
        doc["elements"][index]=loft(element,drape,"x")
    elif name.startswith("shoulder roll "):
        doc["elements"][index]=loft(element,mirror_shoulder(shoulder,name[-1]),"x")
    elif name.startswith("shoulder sleeve facet "):
        doc["elements"][index]=loft(element,mirror_arm(facet,name[-1]),"y")
    elif name.startswith("bare forearm "):
        doc["elements"][index]=loft(element,mirror_arm(forearm,name[-1]),"y")
assert len(specs)==7
target.write_text(json.dumps(doc,ensure_ascii=False,separators=(",",":"))+"\n",encoding="utf-8")
profile.write_text(json.dumps(specs,indent=2)+"\n",encoding="utf-8")
