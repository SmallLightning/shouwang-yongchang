"""Check native playback and a shoe-ray group at every exported sample."""
from hashlib import sha256
import json
from pathlib import Path
import re
import sys

folder = Path(sys.argv[1])
log = (folder / "DORA_STANCE_TRANSITION_R2.txt").read_text(encoding="utf-8")
geometry = json.loads((folder / "TRANSITION_GEOMETRY.json").read_bytes())
assert not re.search(r"\[error\]|traceback", log)
probes, groups = map(int, re.search(r"\[SHOE\] DONE rays=(\d+) pairs=(\d+)", log).groups())
assert (probes, groups) == (geometry["rays"], 244)
receiver = {}
for case, frame, foot, n, low, high, surface in re.findall(
        r"\[SHOE\] SOLE (\w+) (\d+) (\w+) (\d+) (-?[\d.]+) (-?[\d.]+) (\w+)", log):
    assert int(n) == 184
    by_foot = receiver.setdefault(case, {}).setdefault(int(frame), {})
    assert foot not in by_foot
    by_foot[foot] = (float(low), float(high), surface)
out = {"rays": probes, "groups": groups, "cases": {}}
for case, samples in receiver.items():
    settings = geometry[case]
    clip = settings["clip"]
    matches = [float(t) for t in re.findall(r"\[STANCE\] FRAME "+clip+r" ([\d.]+)", log)]
    end_n, final_time = re.search(r"\[STANCE\] END "+clip+r" samples=(\d+) last=[\d.]+ elapsed=([\d.]+)", log).groups()
    assert int(end_n) == len(matches) >= 5 and abs(float(final_time) - .25) < 1e-5
    assert all(a < b for a, b in zip(matches, matches[1:]))
    assert sorted(samples) == list(range(1, 62))
    surface = {"RAMP": "ramp", "SIDE_IDLE": "standingRamp"}[case]
    low = []
    for frame in range(1, 62):
        current = samples[frame]
        assert set(current) == {"FootL", "FootR"}
        assert all(s == surface and bottom <= top for bottom, top, s in current.values())
        low.append([current["FootL"][0], current["FootR"][0]])
    first_touch_band = next((i for i, pair in enumerate(low) if min(pair) >= -.01
                             and all(min(p) >= -.01 for p in low[i:])), None)
    out["cases"][case] = {
        "native_elapsed_samples": matches,
        "native_finished_seconds": float(final_time),
        "shoe_gap_dora_at_start_left_right": low[0],
        "shoe_gap_dora_at_end_left_right": low[-1],
        "lowest_gap_dora": min(map(min, low)),
        "shoe_lowest_gap_dora_by_sample": low,
        "samples_at_least_one_shoe_below_minus_0_01_dora": sum(min(p)<-.01 for p in low),
        "samples_both_shoes_above_plus_0_01_dora": sum(min(p)>.01 for p in low),
        "max_regression_from_start_dora": min(min(p[j]-low[0][j] for j in (0, 1)) for p in low),
        "first_stays_within_contact_band_seconds": first_touch_band / 240 if first_touch_band is not None else None,
        "min_sampled_clearance_bb": settings["min_gap_bb"],
    }
(f := folder / "NATIVE_TRANSITION_METRICS.json").write_text(json.dumps(out, indent=2)+"\n", encoding="utf-8")
for case, record in out["cases"].items():
    print(case, json.dumps({k:v for k,v in record.items() if k not in {"shoe_lowest_gap_dora_by_sample", "native_elapsed_samples"}}))

