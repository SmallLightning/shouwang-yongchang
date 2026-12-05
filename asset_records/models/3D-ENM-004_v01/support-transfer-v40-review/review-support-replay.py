"""Compare the candidate's native terrain probes with v39 at the same logged timestamps."""
import json
from pathlib import Path
import re
import runpy
import sys

asset, stage = map(Path, sys.argv[1:])
replay = runpy.run_path(str(asset / "foot-surface-v37-review/review-foot-replay.py"))
data = json.loads((stage / "SUPPORT_PROFILE.json").read_bytes())
prior = json.loads((asset / "ramp-contact-v39-review/NATIVE_CONTACT_COMPARISON.json").read_bytes())
log = (stage / "DORA_SUPPORT_REPLAY.txt").read_text(encoding="utf-8")
groups = sum(d["substep_count"]*2 for d in data["cases"].values())
assert "[error]" not in log and f"[SHOE] DONE rays={data['rays']} pairs={groups}" in log
sources = {}
for case, frame, foot, n, low, high, surface, point, x, y, z, hit in replay["SOLE"].findall(log):
    assert int(n) == 184 and abs(float(y)-float(hit)-float(low)) < 2e-9
    assert surface == ("ramp" if case == "RAMP" else "longRamp")
    row = sources.setdefault(case, {}).setdefault(int(frame), {})
    assert foot not in row
    row[foot] = float(low)
result = {}
for case, record in data["cases"].items():
    name, duration = record["clip"], record["duration"]
    play = re.search(r"\[STANCE\] PLAY "+name+r" ([\d.]+)", log)
    end = re.search(r"\[STANCE\] END "+name+r" samples=(\d+) last=([\d.]+) elapsed=([\d.]+)", log)
    elapsed = [float(t) for t in re.findall(r"\[STANCE\] FRAME "+name+r" ([\d.]+)", log)]
    assert play and end and abs(float(play[1])-duration) < 1e-7 and abs(float(end[3])-duration) < .018
    assert len(elapsed) == int(end[1]) and all(a < b for a,b in zip(elapsed, elapsed[1:]))
    samples = sources[case]
    assert sorted(samples) == list(range(1, record["substep_count"]+1))
    assert all(set(pair) == {"FootL", "FootR"} for pair in samples.values())
    sequence = []
    old_samples = prior[case]["sample_rows"]
    assert 1+4*(len(old_samples)-1) == len(samples)
    for i, frame in enumerate(old_samples):
        q = samples[1+i*4]
        old = frame["new_gaps_dora"]
        assert all(abs((q[f]-old[f])-record["curve"][i]) < 2.e-6 for f in q)
        sequence.append({"frame": frame["frame"], "t": frame["t"], "clip": frame["clip"],
                         "v39_gaps": old, "v40_gaps": q, "pelvis_raise": record["curve"][i]})
    lows = [min(v.values()) for v in samples.values()]
    worst = min(sequence,key=lambda r:min(r["v39_gaps"].values()))
    result[case] = {
        "native_play_times": len(elapsed), "substeps": len(lows), "recorded_capsule_frames": len(sequence),
        "v39_frames_below_0_01": sum(min(r["v39_gaps"].values())<-.01 for r in sequence),
        "v40_knots_below_0_01": sum(min(r["v40_gaps"].values())<-.01 for r in sequence),
        "v40_substeps_below_0_01": sum(x<-.01 for x in lows),
        "v40_substeps_both_above_0_01": sum(x>.01 for x in lows),
        "v40_minimum_gap_dora": min(lows), "v40_maximum_lower_sole_gap_dora": max(lows),
        "v39_worst_frame_comparison": worst, "sample_rows": sequence,
    }
    print(case, json.dumps({k:v for k,v in result[case].items() if k!="sample_rows"}))
(stage / "NATIVE_SUPPORT_METRICS.json").write_text(json.dumps(result, indent=2)+"\n", encoding="utf-8")

