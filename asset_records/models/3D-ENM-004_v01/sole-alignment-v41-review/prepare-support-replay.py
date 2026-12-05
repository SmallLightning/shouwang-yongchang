"""Copy and hash the exact native replay inputs from a generated v40 candidate."""
from hashlib import sha256
from itertools import islice
import json
from pathlib import Path
from shutil import copyfile
import sys

asset, output, scene = map(Path, sys.argv[1:])
scene.mkdir(exist_ok=True)
copyfile(output / "character.glb", scene / "character.glb")
copyfile(asset / "foot-surface-v37-review/terrain-geometry.lua", scene / "terrain-geometry.lua")
profile = json.loads((output / "SUPPORT_PROFILE.json").read_bytes())
files = ["character.glb", "terrain-geometry.lua"]
with (output / "SUPPORT_POINTS.csv").open(encoding="ascii") as stream:
    for index, start in enumerate(range(0, profile["rays"], 12000), 1):
        points = list(islice(stream, 12000))
        assert len(points) == min(12000, profile["rays"] - start)
        name = f"stance-points-{index:03d}.csv"
        (scene / name).write_text("".join(points), encoding="ascii", newline="\r\n")
        files.append(name)
    assert not stream.readline()
hashes = {name: sha256((scene / name).read_bytes()).hexdigest() for name in files}
hashes["support-replay.lua"] = sha256((output / "support-replay.lua").read_bytes()).hexdigest()
assert hashes["character.glb"] == profile["asset_sha256"]
(output / "DORA_INPUT_SHA256.json").write_text(json.dumps(hashes, indent=2)+"\n", encoding="utf-8")

