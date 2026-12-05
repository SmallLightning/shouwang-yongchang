"""Check actual Dora captures at matching playback times and native resolution."""
from hashlib import sha256
import json
from pathlib import Path
import re
import sys

import numpy as np
from PIL import Image

def main(folder):
    log = (folder/"DORA_ROUNDTRIP.txt").read_text(encoding="utf-8")
    assert "[error]" not in log and "[NATIVE] DONE pairs=5 Dora=1.10.2.17" in log
    jobs = re.findall(r"\[NATIVE\] PHASE (\w+) (\w+) ([-.\d]+) ([-.\d]+)", log)
    assert len(jobs) == 5 and len({job for job, *_ in jobs}) == 5
    result = {}
    for job, clip, old_phase, new_phase in jobs:
        assert old_phase == new_phase
        names = [f"{job}_{version}.png" for version in ("V45", "R1")]
        paths = [folder/"dora-frames"/name for name in names]
        a, b = [np.asarray(Image.open(path).convert("RGB"), dtype=np.int16) for path in paths]
        assert a.shape == b.shape == (720,1080,3)
        assert len(np.unique(a[250:520,400:640].reshape(-1,3),axis=0)) > 25
        diff = np.max(abs(a-b),axis=2)
        result[job] = {"clip": clip, "phase_seconds": float(old_phase),
                       "paths": names, "sha256": [sha256(path.read_bytes()).hexdigest() for path in paths],
                       "size": [1080,720], "maximum_channel_delta": int(diff.max()),
                       "pixel_count_different": int((diff>0).sum()), "pixel_count_delta_at_least_8": int((diff>=8).sum())}
        print(job, result[job]["maximum_channel_delta"], result[job]["pixel_count_different"],
              result[job]["pixel_count_delta_at_least_8"])
    (folder/"DORA_IMAGE_DIFFERENCES.json").write_text(json.dumps(result, indent=2)+"\n", encoding="utf-8")


if __name__ == "__main__":
    main(Path(sys.argv[1]))
