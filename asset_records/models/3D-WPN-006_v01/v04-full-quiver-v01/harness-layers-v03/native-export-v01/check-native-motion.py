"""Check the actual native rigid hierarchy instead of inheriting the v03 collision result."""
from collections import Counter
import json
from pathlib import Path
import runpy
import sys
import numpy as np

P=Path("asset_records/models/3D-WPN-006_v01/v04-full-quiver-v01")

def scan(repo,fixture,file,out):
    helper=runpy.run_path(str(repo/P/"check-full-quiver.py"))
    h=helper["Trial"](repo,fixture)
    actor=h.fit["Model"](fixture/"actor-lapel.glb")
    native=object.__new__(h.fit["Model"])
    native.doc,native.data=h.rig["fixture"].read_glb(file)
    assert not native.doc.get("skins")
    native.nodes=native.doc["nodes"]
    native.ids={n["name"]:i for i,n in enumerate(native.nodes)}
    native.parents={j:i for i,n in enumerate(native.nodes) for j in n.get("children",[])}
    assert all(n in native.ids for n in ("Chest","HandL","C4 bow","V03 cross-body hemp","Five-arrow quiver"))
    def branch(name):
        base=native.ids[name]
        def walk(i):
            return {i}.union(*(walk(c) for c in native.nodes[i].get("children",[])))
        return walk(base)

    kinds={kind:branch(name) for kind,name in (("strap","V03 cross-body hemp"),
                  ("quiver","Five-arrow quiver"),("bow","C4 bow"))}
    raw={k:[] for k in ("body",*kinds)}
    labels={k:[] for k in raw}
    for i,n in enumerate(native.nodes):
        if "mesh" not in n:
            continue
        role=next((key for key,ids in kinds.items() if i in ids),"body")
        leaf=i
        if role=="body":
            while native.nodes[leaf]["name"] not in actor.ids:
                leaf=native.parents[leaf]
        name=native.nodes[leaf]["name"]
        for p in native.doc["meshes"][n["mesh"]]["primitives"]:
            v=native.acc(p["attributes"]["POSITION"])
            tri=v[native.acc(p["indices"]).astype(int).reshape(-1,3)]
            raw[role].append((i,tri))
            labels[role].extend([name]*len(tri))
    assert len(raw["body"])==107 and len(raw["strap"])==4 and len(raw["quiver"])==7 and len(raw["bow"])==3
    clips={n["name"]:native.curves(n["name"]) for n in native.doc["animations"]}
    equiv={n:actor.curves(n) for n in clips}
    names=("Chest","HandL","Head","Hips","ForearmR")
    def row(t,a,carry):
        w=native.world(clips[a],t)
        u=actor.world(equiv[a],t)
        err={n:float(np.max(np.abs(w[native.ids[n]]-u[actor.ids[n]]))) for n in names}
        geom={k:np.concatenate([v@w[i][:3,:3].T+w[i][:3,3] for i,v in vlist])
              for k,vlist in raw.items() if k!="bow" or carry}
        keys=[("strap","body"),("strap","quiver"),("quiver","body")]
        if carry:
            keys += [("bow","body"),("bow","strap"),("bow","quiver")]
        issues=Counter()
        held=False
        for a,b in keys:
            for i,j in h.cross(geom[a],geom[b]):
                p,q=labels[a][i],labels[b][j]
                if (a,b,p,q)==("bow","body","bow_grip","HandL"):
                    held=True
                else:
                    issues[f"{a}/{p}/{b}/{q}"]+=1
        if carry and not held:
            issues["lost_c4_handgrip"]+=1
        return issues,err

    findings={}
    for a in clips:
        levels=481
        count=Counter()
        phases=[]
        peaks={n:0 for n in names}
        tops={}
        for t in np.arange(levels)/levels:
            problems,errors=row(float(t),a,a in ("Idle","Walk"))
            for n,v in errors.items():
                peaks[n]=max(peaks[n],v)
            if problems:
                phases.append(round(float(t),9))
            count.update(problems.keys())
            for tag,v in problems.items():
                if v>tops.get(tag,{}).get("triangle_pairs",0):
                    tops[tag]={"phase":float(t),"triangle_pairs":v}
        findings[a]={"samples":levels,"affected_points":len(phases),"phases":phases,
                     "by_pair":count,"peak_triangle_pairs":tops,"max_matrix_component_vs_v03":peaks}
        print(a,len(phases),count,"matrix peak",max(peaks.values()),flush=True)
    (out/"DIRECT_MOTION.json").write_text(json.dumps({"exact_native_glb":helper["sha"](file),
        "triangles_per_role":{k:len(v) for k,v in labels.items()},"motions":findings},indent=2)+"\n",encoding="UTF-8")

if __name__=="__main__":
    scan(*map(Path,sys.argv[1:]))
