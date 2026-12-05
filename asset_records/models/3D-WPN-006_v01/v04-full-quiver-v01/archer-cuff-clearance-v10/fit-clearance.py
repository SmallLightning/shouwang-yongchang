"""Fit a modest asymmetric sleeve opening against the seven existing animation clips."""
from collections import Counter
from pathlib import Path
import json
import runpy
import sys
import numpy as np

repo, source, native, fixture, result = map(Path,sys.argv[1:])
base=runpy.run_path(str(fixture))
adjust=runpy.run_path(str(Path(__file__).with_name("build-clearance.py")))
scene=base["Scene"](repo,native)
self_check=runpy.run_path(str(source.parent.parent/"quiver-profile-v06/check-ribbon-seams.py"))["self_check"]
m=scene.model
doc=json.loads(source.read_bytes())
old_elements={n["name"]:n for n in doc["elements"]}
spec={}
clips=[a["name"] for a in m.doc["animations"]]
for side in "LR":
    x=m.ids["bare forearm "+side]
    y=m.ids["folded linen hem "+side]
    data={}
    for clip in clips:
        curve=m.curves(clip)
        points=[]
        for t in np.linspace(0,1,61):
            mat=m.world(curve,float(t))
            f,c=mat[x],mat[y]
            points.append((f[:3,:3].T@c[:3,:3],(f[:3,3]-c[:3,3])@c[:3,:3]))
        data[clip]=points
    spec[side]=(x,y,data)

def faces(model,i):
    node=model.nodes[i]
    parts=[]
    for p in model.doc["meshes"][node["mesh"]]["primitives"]:
        v=model.acc(p["attributes"]["POSITION"])
        fs=model.acc(p["indices"]).astype(int).reshape(-1,3)
        parts.append(v[fs])
    return np.concatenate(parts)
def replace_native(i,old_doc,new_doc):
    old_pos=np.array(list(old_doc["vertices"].values()))/16
    keys=list(old_doc["vertices"])
    new_pos=np.array([new_doc["vertices"][k] for k in keys])/16
    old_tri=faces(m,i)
    index=np.argmin(np.max(np.abs(old_tri[:,:,None]-old_pos[None,None,:,:]),axis=-1),axis=-1)
    assert np.max(abs(old_tri-old_pos[index]))<1e-6
    return new_pos[index]
def cuff_candidate_mesh(cuff):
    arrays=[]
    row_group=[]
    for name,face in cuff["faces"].items():
        keys=face["vertices"]
        arrays.append([cuff["vertices"][key] for key in keys])
        rows=tuple(sorted(set(int(k[1:3]) for k in keys)))
        row_group.append(0 if rows[-1]<=7 else 1 if rows==(7,8) else 2)
    return np.array(arrays)/16,np.array(row_group)
def classify_original(i,element):
    tris=faces(m,i)
    points=np.array(list(element["vertices"].values()))/16
    names=list(element["vertices"])
    ip=np.argmin(np.max(np.abs(tris[:,:,None]-points[None,None,:,:]),axis=-1),axis=-1)
    assert np.max(abs(tris-points[ip]))<1e-6
    rows=np.array([int(name[1:3]) for name in names])[ip]
    region=np.where(rows.max(axis=1)<=7,0,np.where((rows.min(axis=1)==7)&(rows.max(axis=1)==8),1,2))
    return tris,region

def score(option):
    candidate=doc if option is None else adjust["candidate"](doc,option)
    selected={n["name"]:n for n in candidate["elements"]}
    totals={}
    for side,(fid,cid,curves) in spec.items():
        mark="folded linen hem "+side
        body="bare forearm "+side
        if option is None:
            cuff,regions=classify_original(cid,old_elements[mark])
            skin=faces(m,fid)
        else:
            cuff,regions=cuff_candidate_mesh(selected[mark])
            self_result=self_check(cuff,scene.hit)
            if self_result["unintended_transverse_pairs"]:
                raise ValueError(f"Intersecting sleeve faces: {len(self_result['unintended_transverse_pairs'])}")
            skin=replace_native(fid,old_elements[body],selected[body])
        for clip,poses in curves.items():
            counts=np.zeros(3,dtype=int)
            triangles=np.zeros(3,dtype=int)
            for rot,trans in poses:
                hits,_=scene.hit(skin@rot+trans,cuff)
                if len(hits):
                    n=np.bincount(regions[hits[:,1]],minlength=3)
                    counts+=n>0
                    triangles+=n
            totals[clip+"."+side]={"phases":counts.tolist(),"tris":triangles.tolist()}
    return totals

opts=[
    (.54,.30,.10,.04,.13),(.73,.32,.16,.12,.19),(.86,.30,.13,.10,.22),
    (.98,.23,.23,.14,.18),(1.04,.33,.22,.13,.21),(.90,.37,.29,.18,.18),
    (.92,.39,.26,.23,.24),(1.10,.34,.28,.23,.25),(.78,.29,.33,.20,.22),
    (1.03,.47,.20,.19,.24),(.83,.49,.20,.16,.24),(1.03,.50,.30,.26,.23),
    (.88,.53,.31,.21,.26),(1.06,.55,.33,.23,.22),(1.12,.62,.34,.26,.25)
]
stats0=score(None)
stats=[]
# Prioritize outside clearance and preserve a recognizable linen return.
for option in opts:
    try:
        entries=score(option)
    except ValueError as e:
        print(option, str(e), flush=True)
        continue
    s=sum(9*v["phases"][0]+3*v["phases"][1]+.06*v["tris"][0]+.03*v["tris"][1]
          for v in entries.values())
    s+=95*max(0,option[0]-.94)**2+200*max(0,option[1]-.40)**2
    stats.append({"opt":option,"score":round(float(s),3),"result":entries})
    print(option, round(s,1), [sum(x["phases"][i] for x in entries.values()) for i in range(3)],flush=True)
selected=min(stats,key=lambda x:x["score"])
result.write_text(json.dumps({"sample_count":61,"regions":["outer wall","lower turn","inner lining"],
  "baseline":stats0,"selected":selected,"candidates":stats},indent=2)+"\n",encoding="utf-8")
print("selected",selected["opt"],selected["score"],flush=True)
