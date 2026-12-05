"""Prepare the four ray chunks and two assets read by the Dora fixture."""
from hashlib import sha256
from itertools import islice
import json
from pathlib import Path
from shutil import copyfile
import sys

asset, review, inputs, scene = map(Path, sys.argv[1:])
scene.mkdir(exist_ok=True)
copyfile(review / "character.glb", scene / "character.glb")
copyfile(asset / "foot-surface-v37-review/terrain-geometry.lua", scene / "terrain-geometry.lua")
with (inputs / "stance-points-001.csv").open(encoding="ascii") as stream:
    for index in range(1, 5):
        points = list(islice(stream, 12000))
        assert len(points) == (12000 if index < 4 else 8896)
        (scene / f"stance-points-{index:03d}.csv").write_text("".join(points), encoding="ascii", newline="\r\n")
    assert not stream.readline()
files = ["character.glb", "terrain-geometry.lua"]
files += [f"stance-points-{index:03d}.csv" for index in range(1, 5)]
manifest = {name: sha256((scene / name).read_bytes()).hexdigest() for name in files}
manifest["entry_sha256"] = sha256((review / "stance-transition-replay.lua").read_bytes()).hexdigest()
(inputs / "DORA_INPUT_SHA256.json").write_text(json.dumps(manifest, indent=2) + "\n", encoding="utf-8")


