"""Stage the four authored or fitted harness pieces against v04 Chest motion."""
import hashlib
import json
from pathlib import Path
import runpy
import shutil
import sys

import numpy as np

ROOT=Path("asset_records/models/3D-VMD-008_v01/runtime-attachment-v01/equipment-follow")


def sha(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()


def stage(repo,initial,work,out):
    out.mkdir(parents=True,exist_ok=False)
    files={}
    for name in ("actor.glb","bow.glb","quiver.glb","ground.glb","exterior-track.lua"):
        shutil.copyfile(initial/name,out/name)
        files[name]=sha(out/name)
    for name in ("raw-harness.glb","refined-harness.glb"):
        shutil.copyfile(work/name,out/name)
        files[name]=sha(out/name)
    meta=json.loads((work/"REFINED_FIT.json").read_bytes())
    controls=[meta["candidate"]["path"][i] for i in (0,1,6)]
    h=runpy.run_path(str(repo/ROOT/"build-equipment-follow.py"))
    actor=out/"actor.glb"
    doc,buf=h["fixture"].read_glb(actor)
    stack=h["chain_for"](doc,"Chest")
    actions={a["name"]:a for a in doc["animations"]}

    def world(t):
        pos=np.array(h["point_world"](t,(0,0,0)))
        q=(0,0,0,1)
        for _,rot in t:
            q=h["product"](rot,q)
        return pos,q

    rest_pos,rest_q=world(h["sample_chain"](doc["nodes"],stack,{},0))
    undo=(-rest_q[0],-rest_q[1],-rest_q[2],rest_q[3])

    def emit(values):
        return "{"+",".join(f"{j:.9f}" for j in values)+"}"

    lines=["return {rate=240,","angle={0,0,0},scale=1,",
           "points={"+",".join(emit(p) for p in controls)+"},","tracks={"]
    for act in ("Idle","Walk","RaiseHand","CrossArms","TurnHead"):
        context=h["channels"](doc,buf,actions[act],stack)
        rows=[]
        prev=None
        for i in range(241):
            pos,q=world(h["sample_chain"](doc["nodes"],stack,context,i/240))
            rel=h["product"](q,undo)
            if prev and h["fixture"].dot(rel,prev)<0:
                rel=tuple(-n for n in rel)
            prev=rel
            t=pos-h["fixture"].rotate(rel,rest_pos)
            expected=tuple(a for point in controls for a in t+h["fixture"].rotate(rel,point))
            rows.append((*t,*rel,*expected))
        lines += [act+"={",*(emit(r)+"," for r in rows),"},"]
    lines+=["},","}"]
    track=out/"harness-track.lua"
    track.write_text("\n".join(lines)+"\n",encoding="UTF-8")
    info={"retained_inputs":files,"track_sha256":sha(track),"measure_points":controls,
          "route":{"checked":meta["dense_121"],"trial_coordinates":meta["candidate"]["path"]}}
    (out/"INPUTS.json").write_text(json.dumps(info,indent=2)+"\n",encoding="UTF-8")


if __name__=="__main__":
    stage(*map(Path,sys.argv[1:]))
