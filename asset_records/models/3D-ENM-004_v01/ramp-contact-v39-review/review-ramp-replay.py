"""Audit identical recorded frames using old and candidate native shoe-ray logs."""
from hashlib import sha256
import json
from pathlib import Path
import runpy
import sys
import re

asset, stage = map(Path, sys.argv[1:])
base = asset / "foot-surface-v37-review"
source = runpy.run_path(str(base / "review-foot-replay.py"))
log_old = (base / "DORA_SHOE_R2.txt").read_text(encoding="utf-8")
log_new = (stage / "DORA_RAMP_CONTACT.txt").read_text(encoding="utf-8")
assert "[error]" not in log_new and "[SHOE] DONE rays=119232 pairs=648" in log_new
frames = json.loads((stage / "CONTACT_GEOMETRY.json").read_bytes())["cases"]
export = json.loads((stage / "EXPORTED_TRACES.json").read_bytes())
file_hash = sha256((stage / "character.glb").read_bytes()).hexdigest()
assert file_hash == export["candidate_sha256"]
result = {}
for case, rows in frames.items():
    expected_frames = {r["frame"] for r in rows}
    def assemble(log):
        samples = {}
        for c, frame, foot, n, low, high, surface, i, x, y, z, hit in source["SOLE"].findall(log):
            if c != case or int(frame) not in expected_frames:
                continue
            assert n == "184" and abs(float(y)-float(hit)-float(low)) < 2e-9
            assert surface == ("ramp" if case == "RAMP" else "longRamp")
            entry = samples.setdefault(int(frame), {})
            assert foot not in entry
            entry[foot] = float(low)
        assert set(samples) == expected_frames and all(set(v) == {"FootL", "FootR"} for v in samples.values())
        return samples
    old, new = assemble(log_old), assemble(log_new)
    clip = export[case]["clip"]
    end = re.search(r"\[STANCE\] END "+clip+r" samples=(\d+) last=([\d.]+) elapsed=([\d.]+)", log_new)
    assert end and int(end[1]) >= 100 and abs(float(end[3])-export[case]["duration"]) < .017
    table = []
    for row in rows:
        frame = row["frame"]
        a, b = old[frame], new[frame]
        table.append({"frame": frame, "t": row["t"], "clip": row["clip"],
                      "old_gaps_dora": a, "new_gaps_dora": b,
                      "skirt_gap_bb": row["skirt_arms_gaps_bb_new"][0],
                      "arms_gap_bb": row["skirt_arms_gaps_bb_new"][1]})
    def summarize(entries):
        pairs = [{k: list(r[k].values()) for k in ("old_gaps_dora", "new_gaps_dora")} for r in entries]
        return dict(samples=len(entries),
                    penetration_below_minus_0_01_before_after=[sum(min(p[k])<-.01 for p in pairs) for k in pairs[0]],
                    both_feet_above_plus_0_01_before_after=[sum(min(p[k])>.01 for p in pairs) for k in pairs[0]],
                    deepest_signed_gap_before_after=[min(min(p[k]) for p in pairs) for k in pairs[0]])
    by_clip = {clip: summarize([r for r in table if r["clip"] == clip]) for clip in sorted({r["clip"] for r in table})}
    by_clip["ALL"] = summarize(table)
    last = min(table[-1]["new_gaps_dora"].values())
    result[case] = {"summary": by_clip, "last_pose_lowest_dora": last, "sample_rows": table,
                    "sampled_skirt_margin_bb": min(r["skirt_gap_bb"] for r in table),
                    "sampled_arm_margin_bb": min(r["arms_gap_bb"] for r in table)}
    print(case, json.dumps(by_clip), "last", last)
(stage / "NATIVE_CONTACT_COMPARISON.json").write_text(json.dumps(result, indent=2)+"\n", encoding="utf-8")

