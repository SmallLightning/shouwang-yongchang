"""Prepare identical low-step capture geometry and matched native animation times."""
from hashlib import sha256
import json
from pathlib import Path
import runpy
from shutil import copyfile
import sys

import numpy as np

asset, output, scene=map(Path,sys.argv[1:])
scene.mkdir(exist_ok=True)
(scene/"frames").mkdir(exist_ok=True)
fit=runpy.run_path(str(asset/"appearance-v14-review/fit-coat-motion.py"))
pack=runpy.run_path(str(asset/"stance-transition-v38-review/author-stance.py"))
spec=json.loads((output/"SUPPORT_PROFILE.json").read_bytes())["cases"]["LOW_STEP"]
v44=asset/"step-jump-support-v44-review"
review=runpy.run_path(str(asset/"physics-v35-review/review-physics.py"))
samples={int(r[1]):r for r in review["SAMPLE"].findall((v44/"DORA_LIVE_SUPPORT.txt").read_text(encoding="utf-8"))
         if r[0]=="LOW_STEP"}
original=json.loads((v44/"NATIVE_LIVE_FOOT_METRICS.json").read_bytes())
lifts={r["frame"]:r["lift"] for r in original["LOW_STEP"]["visible_rows"]}
copyfile(output/"character.glb",scene/"character.glb")
copyfile(asset/"previews/ground.glb",scene/"floor.glb")
doc, payload=fit["glb"](asset/"previews/ground.glb")
points=fit["accessor"](doc,payload,0).copy()
points[:,0]*=.6
points[:,1]=(points[:,1]+.05)*2.4
points[:,2]=.75+(points[:,2]+5)*(2.3/11)
data=bytearray(payload)
data[:points.nbytes]=points.astype("<f4").tobytes()
doc["accessors"][0].update(min=points.min(axis=0).tolist(),max=points.max(axis=0).tolist())
doc["materials"][0]["pbrMetallicRoughness"]["baseColorFactor"]=[.37,.35,.30,1.]
(scene/"step.glb").write_bytes(pack["glb_bytes"](doc,data))
jobs=[]
for frame, label, focus in ((68,"LOWER_contact","feet"),(73,"HANDOFF","feet"),(75,"UPPER_full","full")):
    r=samples[frame]
    x,y,z=map(float,r[7:10])
    older=float(r[6])%1
    newer=float(r[2])-float(samples[spec["first_frame"]][2])
    center=.17 if focus=="feet" else .53
    delta=(1.15,.31,-.10) if focus=="feet" else (1.75,1.10,.58)
    fov=31 if focus=="feet" else 34
    jobs.append(f'{{id="{label}",frame={frame},oldTime={older:.9f},newTime={newer:.9f},'
                f'root=V({x},{y},{z}),oldRoot=V({x},{y+lifts[frame]},{z}),'
                f'eye=V({x+delta[0]},{y+delta[1]},{z+delta[2]}),'
                f'target=V({x},{y+center},{z}),fov={fov},clips={{"Walk","{spec["clip"]}"}}}}')
(scene/"render-jobs.lua").write_text("local V=require('Dora').Vec3\nreturn {\n"+",\n".join(jobs)+"\n}\n",encoding="utf-8")
names=("character.glb","floor.glb","step.glb","render-jobs.lua")
sums={f:sha256((scene/f).read_bytes()).hexdigest() for f in names}
sums["capture-support.lua"]=sha256((output/"capture-support.lua").read_bytes()).hexdigest()
(output/"DORA_RENDER_INPUT_SHA256.json").write_text(json.dumps(sums,indent=2)+"\n",encoding="utf-8")

