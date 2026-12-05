"""Separate outside faces, rolled edge, and lining in actual cuff/forearm contacts."""
from collections import Counter
import json
from pathlib import Path
import runpy
import sys
import numpy as np

repo, old_file, new_file, v07_profile, out_file=map(Path,sys.argv[1:])
support=runpy.run_path(str(old_file.parent/"pose-clearance.py"))
Scene=support["Scene"]
profile=json.loads(v07_profile.read_bytes())["profile_bb"]
side_pair=("L","R")
results={}
for version,path in (("v08",old_file),("v09",new_file)):
    setup=Scene(repo,path)
    m=setup.model
    shape={}
    def triangles(index):
        node=m.nodes[index]
        tri=[]
        for p in m.doc["meshes"][node["mesh"]]["primitives"]:
            v=m.acc(p["attributes"]["POSITION"])
            f=m.acc(p["indices"]).astype(int).reshape(-1,3)
            tri.append(v[f])
        return np.concatenate(tri)
    for side in side_pair:
        skin=m.ids[f"bare forearm {side}"]
        cuff=m.ids[f"folded linen hem {side}"]
        orig=np.array([-4.43 if side=="L" else 4.43,22.4,0])
        local=triangles(cuff)
        bb=local*16+orig
        # Native triangles retain the precise corners of the v07 ten-ring cuff.
        # Match vertices to row coordinates, including coplanar inner/outer rim rows.
        rings=[]
        for y,a,b,c,d,e in profile:
            coords=[(a+e,c),(b-e,c),(b,c+e),(b,d-e),(b-e,d),(a+e,d),(a,d-e),(a,c+e)]
            sign=-1 if side=="L" else 1
            rings.extend(([sign*x,y,z],i) for i,(x,z) in zip([len(rings)//8]*8,coords))
        points=np.array([pair[0] for pair in rings])
        diffs=np.linalg.norm(bb[:,:,None]-points[None,None,:,:],axis=-1)
        assert diffs.min(axis=2).max()<2e-5,(side,diffs.min(axis=2).max())
        row=(diffs.argmin(axis=2)//8)
        ids=np.sort(row,axis=1)
        outer=(ids.min(axis=1)<7)&(ids.max(axis=1)<=7)
        lip=(ids.min(axis=1)==7)&(ids.max(axis=1)==8)
        inner=~(outer|lip)
        assert [int(m.sum()) for m in (outer,lip,inner)]==[112,16,32]
        shape[side]=(skin,triangles(skin),cuff,local,{"visible_outer_wall":outer,"lower_turned_lip":lip,"lining_and_inner_upper_return":inner})
    state={}
    for clip in (x["name"] for x in m.doc["animations"]):
        v=m.curves(clip)
        phases=Counter()
        triangles_crossing=Counter()
        indices={}
        for i,t in enumerate(np.linspace(0,1,481)):
            w=m.world(v,float(t))
            for side,(f,fore,c,wrap,constraints) in shape.items():
                a=support["transform"](fore,w[f])
                b=support["transform"](wrap,w[c])
                crossing,_=setup.hit(a,b)
                if not len(crossing):
                    continue
                for k,mask in constraints.items():
                    count=int(mask[crossing[:,1]].sum())
                    if count:
                        key=f"{side}|{k}"
                        phases[key]+=1
                        triangles_crossing[key]+=count
                        indices.setdefault(key,[]).append(i)
        state[clip]={"samples":481,"count_by_surface":dict(phases),
                     "triangle_pairs_by_surface":dict(triangles_crossing),"sample_indices":indices}
    results[version]=state
out_file.write_text(json.dumps(results,indent=2)+"\n",encoding="utf-8")
for clip in results["v09"]:
    before,after=(results[s][clip]["count_by_surface"] for s in ("v08","v09"))
    print(clip, before, after,flush=True)
