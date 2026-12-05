"""Prepare and hash inputs used by the isolated Dora ramp replay."""
from hashlib import sha256
from itertools import islice
from pathlib import Path
from shutil import copyfile
import json
import sys

asset, trial, host = map(Path, sys.argv[1:])
host.mkdir(exist_ok=True)
copyfile(trial / "character.glb", host / "character.glb")
copyfile(asset / "foot-surface-v37-review/terrain-geometry.lua", host / "terrain-geometry.lua")
summary = json.loads((trial / "EXPORTED_TRACES.json").read_bytes())
with (trial / "RAY_POINTS.csv").open(encoding="ascii") as csv:
    for i in range(10):
        rows = list(islice(csv, 12000))
        assert len(rows) == min(12000, summary["rays"] - 12000*i)
        (host / f"stance-points-{i+1:03d}.csv").write_text("".join(rows), encoding="ascii", newline="\r\n")
    assert not csv.readline()
hashes = {p.name: sha256(p.read_bytes()).hexdigest() for p in sorted(host.iterdir()) if p.is_file()}
hashes["ramp-contact-replay.lua"] = sha256((trial / "ramp-contact-replay.lua").read_bytes()).hexdigest()
assert hashes["character.glb"] == summary["candidate_sha256"]
(trial / "DORA_INPUT_SHA256.json").write_text(json.dumps(hashes, indent=2)+"\n", encoding="utf-8")

