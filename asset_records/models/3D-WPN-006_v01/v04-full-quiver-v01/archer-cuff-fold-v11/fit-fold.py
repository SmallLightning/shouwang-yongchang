"""Select an exterior fold that is thicker at the front and clear of the moving skin."""
from pathlib import Path
import json
import runpy
import sys
import numpy as np

repo, origin, visual, native, scene_path, output=map(Path,sys.argv[1:])
base=runpy.run_path(str(scene_path))
shape=runpy.run_path(str(Path(__file__).with_name("build-fold.py")))
self_check=runpy.run_path(str(origin.parent.parent/"quiver-profile-v06/check-ribbon-seams.py"))["self_check"]
scene=base["Scene"](repo,native)
m=scene.model
v10=json.loads(origin.read_bytes())
v09=json.loads(visual.read_bytes())
base_cuffs={e["name"]:e for e in v10["elements"] if e["name"].startswith("folded linen hem ")}
art_cuffs={e["name"]:e for e in v09["elements"] if e["name"].startswith("folded linen hem ")}
clips=[x["name"] for x in m.doc["animations"]]

def tri(element):
    return np.array([[element["vertices"][k] for k in f["vertices"]]
        for f in element["faces"].values()])/16

def native_tri(i):
    item=m.nodes[i]
    parts=[]
    for p in m.doc["meshes"][item["mesh"]]["primitives"]:
        v=m.acc(p["attributes"]["POSITION"])
        f=m.acc(p["indices"]).astype(int).reshape(-1,3)
        parts.append(v[f])
    return np.concatenate(parts)

# Compare only representative repeated poses while choosing candidates; exact exported samples follow.
samples=121
structures={}
for k in base_cuffs:
    side=k[-1]
    arm,cuff=(m.ids[n] for n in (f"bare forearm {side}",k))
    skin=native_tri(arm)
    arrays={}
    for clip in clips:
        curve=m.curves(clip)
        quats=[]
        offsets=[]
        for t in np.linspace(0,1,samples):
            w=m.world(curve,float(t))
            f,c=w[arm],w[cuff]
            quats.append(f[:3,:3].T@c[:3,:3])
            offsets.append((f[:3,3]-c[:3,3])@c[:3,:3])
        local=np.einsum("nvc,pcd->pnvd",skin,np.asarray(quats))+np.asarray(offsets)[:,None,None,:]
        arrays[clip]=local
    structures[k]=arrays

def thickness(elem):
    sign=-1 if elem["name"].endswith("L") else 1
    outer=[]
    for col in range(8):
        start=shape["normalized"](elem["vertices"][f"r03v{col}"],elem["origin"],sign)
        end=shape["normalized"](elem["vertices"][f"r07v{col}"],elem["origin"],sign)
        if -start[2]>.85 and start[0]>3.6:
            outer.append(float(start[1]-end[1]))
    return min(outer),float(np.mean(outer))

def pos_volume(geo):
    return float(np.einsum("ij,ij->i",geo[:,0],np.cross(geo[:,1],geo[:,2])).sum()/6)

old_stats={}
for k,c in base_cuffs.items():
    old_stats[k]={"visual_y_span_v09":thickness(art_cuffs[k]),
                  "visual_y_span_v10":thickness(c),
                  "v10_material_volume":pos_volume(tri(c))}

options=[
    (.18,.22,.10,.10,.02),(.27,.29,.13,.14,.05),(.36,.37,.14,.16,.08),
    (.45,.43,.21,.17,.11),(.52,.47,.19,.18,.12),(.38,.30,.18,.20,.04),
    (.35,.32,.30,.24,.04),(.44,.36,.17,.14,.04),
    (.51,.44,.22,.19,.055),(.62,.51,.26,.25,.06),
    (.52,.57,.28,.25,.06),(.43,.40,.18,.17,.03),(.35,.61,.15,.20,.055),
    (.40,.52,.17,.12,.04),(.42,.29,.15,.13,.025),(.47,.33,.16,.17,.04),
]
stats=[]
for option in options:
    rows={}
    cost=0
    eligible=True
    for k,base in base_cuffs.items():
        c=shape["reshape"](base,option)
        for col in range(8):
            y=[c["vertices"][f"r{i:02}v{col}"][1] for i in range(8)]
            if not all(a>b+.004 for a,b in zip(y,y[1:])):
                eligible=False
        triangles=tri(c)
        if self_check(triangles,scene.hit)["unintended_transverse_pairs"]:
            eligible=False
        if not eligible:
            break
        hit_count={}
        for clip,poses in structures[k].items():
            distinct={}
            for frame in poses:
                key=np.round(frame,9).tobytes()
                if key not in distinct:
                    strict,touch=scene.hit(frame,triangles)
                    distinct[key]=len(strict)+len(touch)
            hit_count[clip]=sum(bool(v) for v in distinct.values())
        result_thick=thickness(c)
        volume=pos_volume(triangles)
        # Put the front fold back near the v09 width and add a moderate outward edge.
        target_v=old_stats[k]["v10_material_volume"]*1.30
        cost+=sum(hit_count.values())*25+abs(volume-target_v)*300
        cost+=sum(abs(l-r) for l,r in zip(result_thick,old_stats[k]["visual_y_span_v09"]))
        cost+=max(0,option[1]-.42)*2
        rows[k]={"contact_pose_count":hit_count,"front_thickness_BB":result_thick,"signed_volume":volume}
    if eligible:
        stats.append({"shape":option,"score":float(cost),"details":rows})
        print(option,round(cost,3),[(k,round(v["signed_volume"],7),sum(v["contact_pose_count"].values()))
                                     for k,v in rows.items()],flush=True)
    else:
        print(option,"folded or crossed wall",flush=True)
stats.sort(key=lambda run:run["score"])
assert stats and all(not n for cuff in stats[0]["details"].values() for n in cuff["contact_pose_count"].values())
output.write_text(json.dumps({"samples_per_clip":samples,"baseline":old_stats,"selected":stats[0],
                "candidates":stats},indent=2)+"\n",encoding="utf-8")
print("selected:",stats[0]["shape"],flush=True)
