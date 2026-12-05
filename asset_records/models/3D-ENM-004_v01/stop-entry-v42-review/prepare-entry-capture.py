"""Prepare visible replay surfaces and matched capture camera jobs."""
from hashlib import sha256
import json
from math import cos, pi, sin, tan
from pathlib import Path
import runpy
from shutil import copyfile
import sys

import numpy as np

asset, output, scene = map(Path, sys.argv[1:])
scene.mkdir(exist_ok=True)
(scene / "frames").mkdir(exist_ok=True)
v39 = asset / "ramp-contact-v39-review"
fit = runpy.run_path(str(asset / "appearance-v14-review/fit-coat-motion.py"))
packing = runpy.run_path(str(asset / "stance-transition-v38-review/author-stance.py"))
read = runpy.run_path(str(asset / "foot-surface-v37-review/review-foot-replay.py"))
view = json.loads((output / "SUPPORT_PROFILE.json").read_bytes())["cases"]
coords = json.loads((v39 / "CONTACT_GEOMETRY.json").read_bytes())["cases"]
old_log = (v39 / "DORA_RAMP_CONTACT.txt").read_text(encoding="utf-8")
copyfile(output / "character.glb", scene / "character.glb")
jobs = []
slope = tan(14*pi/180)
for case, filename in (("RAMP","ramp.glb"),("RAMP_RESTART","longRamp.glb")):
    floor_heights = [float(r[11])-slope*float(r[10]) for r in read["SOLE"].findall(old_log) if r[0]==case]
    intercept = float(np.median(floor_heights))
    assert max(abs(y-intercept) for y in floor_heights)<2.e-6
    doc, binary = fit["glb"](asset / "previews/ground.glb")
    positions = fit["accessor"](doc, binary, 0).copy()
    positions[:, 0] *= .3
    positions[:, 2] = positions[:, 2]*.4 + 1.65
    positions[:, 1] += intercept + slope * positions[:, 2]
    normal = fit["accessor"](doc, binary, 1).copy()
    normal[normal[:, 1] > .5] = [0, cos(14*pi/180), -sin(14*pi/180)]
    normal[normal[:, 1] < -.5] = [0, -cos(14*pi/180), sin(14*pi/180)]
    buf = bytearray(binary)
    for accessor, values in ((0, positions), (1, normal)):
        v = doc["bufferViews"][doc["accessors"][accessor]["bufferView"]]
        start = v["byteOffset"]
        buf[start:start+v["byteLength"]] = values.astype("<f4").tobytes()
    doc["accessors"][0].update(min=positions.min(axis=0).tolist(), max=positions.max(axis=0).tolist())
    (scene / filename).write_bytes(packing["glb_bytes"](doc, buf))
    frame = 132 if case=="RAMP" else 104
    row, = [r for r in coords[case] if r["frame"]==frame]
    x,y,z = row["carrier"]
    t = row["t"]-coords[case][0]["t"]
    for shots in (("feet",) if case=="RAMP" else ("feet","full",)):
        offset = (1.0, .24, .03) if shots=="feet" else (1.8, 1.12, .70)
        center = .11 if shots=="feet" else .52
        diameter = 31 if shots=="feet" else 33
        jobs.append(f'{{id="{case}_{shots}",frame={frame},time={t:.9f},delay={view[case]["pre_roll_seconds"]:.9f},floor="{filename}",'
                    f'root=V({x},{y},{z}),eye=V({x+offset[0]},{y+offset[1]},{z+offset[2]}),'
                    f'target=V({x},{y+center},{z}),fov={diameter},'
                    f'clips={{"{view[case]["original_clip"]}","{view[case]["clip"]}"}}}}')
raw = "local V=require('Dora').Vec3\nreturn {\n"+",\n".join(jobs)+"\n}\n"
(scene / "render-jobs.lua").write_text(raw, encoding="utf-8")
hashes = {name:sha256((scene / name).read_bytes()).hexdigest()
          for name in ("character.glb","ramp.glb","longRamp.glb","render-jobs.lua")}
hashes["capture-support.lua"] = sha256((output/"capture-support.lua").read_bytes()).hexdigest()
(output/"DORA_RENDER_INPUT_SHA256.json").write_text(json.dumps(hashes, indent=2)+"\n",encoding="utf-8")



