"""Verify the actual native v04 export and rendered parity of its separate pockets."""
from pathlib import Path
import hashlib
import json
import runpy
import sys
import numpy as np
from PIL import Image

def main(repo,fit,frames,log,out):
    rig=runpy.run_path(str(repo/"asset_records/models/3D-VMD-008_v01/runtime-attachment-v01/equipment-follow/build-equipment-follow.py"))
    data=rig["fixture"]
    model=runpy.run_path(str(repo/"asset_records/models/3D-ENM-004_v01/appearance-v14-review/fit-coat-motion.py"))
    actual=object.__new__(model["Model"])
    integrated=fit/"3D-SOL-001_v04_WAIST_NATIVE.glb"
    actual.doc,actual.data=data.read_glb(integrated)
    actual.nodes=actual.doc["nodes"]
    actual.ids={n["name"]:i for i,n in enumerate(actual.nodes)}
    actual.parents={c:i for i,n in enumerate(actual.nodes) for c in n.get("children",[])}
    rest=actual.world({},0)
    standalone,raw=data.read_glb(fit/"fixtures/waist-pockets.glb")
    parts={}
    for n in standalone["nodes"]:
        key=n["name"]
        i=actual.ids[key]
        assert actual.nodes[actual.parents[actual.parents[i]]]["name"]=="Hips"
        mat=rest[i]
        current,=actual.doc["meshes"][actual.nodes[i]["mesh"]]["primitives"]
        base,=standalone["meshes"][n["mesh"]]["primitives"]
        b,t=(model["accessor"](standalone,raw,base["attributes"][k]) for k in ("POSITION","TEXCOORD_0"))
        v,uv=(actual.acc(current["attributes"][k]) for k in ("POSITION","TEXCOORD_0"))
        p=v@mat[:3,:3].T+mat[:3,3]
        delta=np.linalg.norm(p[:,None]-b[None,:],axis=2)
        uv_error=np.max(np.abs(uv[:,None]-t[None,:]),axis=2)
        gap=float(max(delta.min(axis=1).max(),delta.min(axis=0).max()))
        diff=float(np.max(np.min(np.where(delta<2e-6,uv_error,100),axis=1)))
        assert gap<2e-6 and diff<1e-6
        parts[key]={"vertices":len(p),"max_position_error":gap,"max_uv_error":diff}
    poses={}
    for l in log.read_text(encoding="utf-8-sig").splitlines():
        if "[WAIST] POSE " in l:
            label,clip,t,shown=l.split("[WAIST] POSE ",1)[1].split()
            poses[label]={"clip":clip,"phase":float(t)}
    assert len(poses)==6
    diffs={}
    for key in ("FRONT","REAR","WALK"):
        a,b=key+"_PARTS",key+"_NATIVE"
        assert poses[a]==poses[b]
        im,j=(np.asarray(Image.open(frames/(n+".png")).convert("RGB"),dtype=np.int16) for n in (a,b))
        rgb=np.abs(im-j)
        y,x=np.where(np.max(rgb,axis=2)>0)
        diffs[key]={"changed_pixels":len(x),"max_rgb":int(rgb.max()),
                    "bounds":list(map(int,(x.min(),y.min(),x.max(),y.max()))) if len(x) else []}
    clips=[x["name"] for x in actual.doc["animations"]]
    assert len(clips)==7 and len(actual.doc["meshes"])==125 and not actual.doc.get("skins")
    r={"sha256":hashlib.sha256(integrated.read_bytes()).hexdigest(),"parts":parts,
       "clips":clips,"poses":poses,"pixel_differences":diffs}
    (out/"BUNDLED_NATIVE_RESULTS.json").write_text(json.dumps(r,indent=2)+"\n",encoding="UTF-8")
    print(r["pixel_differences"],flush=True)
if __name__=="__main__":
    main(*map(Path,sys.argv[1:]))
