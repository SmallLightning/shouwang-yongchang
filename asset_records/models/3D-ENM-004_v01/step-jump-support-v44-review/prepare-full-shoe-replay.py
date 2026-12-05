"""Prepare independent native full-mesh rays from the actual live-playback trace."""
from hashlib import sha256
from itertools import islice
import json
from pathlib import Path
from shutil import copyfile
import sys

asset, output, scene = map(Path, sys.argv[1:])
scene.mkdir(exist_ok=True)
terrain=(asset/"foot-surface-v37-review/terrain-geometry.lua").read_text(encoding="utf-8")
assert terrain.rstrip().endswith("}")
jump=[
    "SLOPE_JUMP={",
    '{name="floor",position={0,-.1,0},half={7,.1,7},angles={0,0,0}},',
    '{name="standingRamp",position={0,0,0},half={4,.1,4},angles={-14,0,0}},',
    "},","}",
]
(scene/"terrain-geometry.lua").write_text(terrain.rstrip()[:-1]+"\n".join(jump)+"\n",encoding="utf-8")
data=json.loads((output/"LIVE_SUPPORT_SAMPLES.json").read_bytes())
total=data["full_mesh_rays"]
files=["terrain-geometry.lua"]
with (output/"LIVE_FOOT_POINTS.csv").open(encoding="ascii") as rows:
    for i,start in enumerate(range(0,total,12000),1):
        region=list(islice(rows,12000))
        assert len(region)==min(total-start,12000)
        name=f"stance-points-{i:03d}.csv"
        (scene/name).write_text("".join(region),encoding="ascii",newline="\r\n")
        files.append(name)
    assert not rows.readline()
manifest={n:sha256((scene/n).read_bytes()).hexdigest() for n in files}
manifest["full-shoe-replay.lua"]=sha256((output/"full-shoe-replay.lua").read_bytes()).hexdigest()
(output/"DORA_FULL_SHOE_INPUTS.json").write_text(json.dumps(manifest,indent=2)+"\n",encoding="utf-8")


