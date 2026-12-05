"""Separate assembly errors in the native armature file from Dora-only rendering differences."""
from pathlib import Path
import json,runpy,sys
import numpy as np

P=Path("asset_records/models/3D-WPN-006_v01/v04-full-quiver-v01")

def main(repo,fixture,root):
    tests=runpy.run_path(str(repo/P/"check-full-quiver.py"))
    trial=tests["Trial"](repo,fixture)
    def model(f):
        m=object.__new__(trial.fit["Model"])
        m.doc,m.data=trial.rig["fixture"].read_glb(root/f)
        m.nodes=m.doc["nodes"]
        m.ids={n["name"]:i for i,n in enumerate(m.nodes)}
        m.parents={c:i for i,n in enumerate(m.nodes) for c in n.get("children",[])}
        return m
    parts=model("native-parts.glb")
    arm=model("native-armature.glb")
    assert len(arm.doc["skins"])==1
    counts={}
    def coords(m,clip,t):
        w=m.world(m.curves(clip) if clip else {},t)
        grouped={}
        for i,n in enumerate(m.nodes):
            if "mesh" not in n:
                continue
            for primitive in m.doc["meshes"][n["mesh"]]["primitives"]:
                a=primitive["attributes"]
                xyz=m.acc(a["POSITION"])
                uv=m.acc(a["TEXCOORD_0"])
                if "skin" in n:
                    skin=m.doc["skins"][n["skin"]]
                    j=m.acc(a["JOINTS_0"]).astype(int)
                    wt=m.acc(a["WEIGHTS_0"])
                    inverse=m.acc(skin["inverseBindMatrices"]).reshape(-1,4,4).transpose(0,2,1)
                    matrices=np.stack([w[v] for v in skin["joints"]])@inverse
                    vertices=np.c_[xyz,np.ones(len(xyz))]
                    moved=np.einsum("vsij,vj->vsi",matrices[j],vertices)[:,:,:3]
                    xyz=np.sum(moved*wt[:,:,None],axis=1)
                    counts["not_single_weight_vertices"]=counts.get("not_single_weight_vertices",0)+int(np.sum((wt==1).sum(axis=1)!=1))
                else:
                    xyz=xyz@w[i][:3,:3].T+w[i][:3,3]
                used=np.unique(m.acc(primitive['indices']).astype(int))
                grouped.setdefault(primitive["material"],[]).append(np.c_[xyz,uv][used])
        return {k:np.concatenate(row,axis=0) for k,row in grouped.items()}

    def nearest(before,after):
        max_gap=0
        misses=0
        for chunk in np.array_split(before,max(1,(len(before)+63)//64)):
            delta=np.max(np.abs(chunk[:,None]-after[None,:]),axis=2)
            min_gap=delta.min(axis=1)
            misses+=int(np.sum(min_gap>2e-6))
            max_gap=max(max_gap,float(min_gap.max()))
        return {"not_matched_at_2e-6":misses,"largest_component_error":max_gap}

    poses={}
    for line in (root/"dora.stdout.log").read_text(encoding="utf-8-sig").splitlines():
        if "[NATIVE] POSE " in line:
            key,clip,t,style=line.split("[NATIVE] POSE ",1)[1].split()
            if key in ("FRONT_OLD","WALK_OLD","CROSS_OLD"):
                poses[key]=(clip,float(t))
    assert len(poses)==3
    checks={}
    for shot,(clip,t) in {"bind":(None,0),**poses}.items():
        g=coords(parts,clip,t)
        a=coords(arm,clip,t)
        rows={str(k):{"vertices_rigid":len(v),"vertices_skinned":len(a[k]),
                       "rigid_to_skinned_position_uv":nearest(v,a[k]),"skinned_to_rigid_position_uv":nearest(a[k],v)}
              for k,v in g.items()}
        checks[shot]={"clip":clip,"time":t,"by_material":rows}
    doc={"basis":"GLB files decoded offline by material. Only referenced vertices count. Unordered position-and-UV neighbor matching.",
         "checks":checks,"skin_weight_counts":counts}
    (root/"ARMATURE_BIND_COMPARE.json").write_text(json.dumps(doc,indent=2)+"\n",encoding="UTF-8")
    print(doc)

if __name__=="__main__":
    main(*map(Path,sys.argv[1:]))
