"""Check the native shoe replay against the exact actor state recorded by the live fixture."""
import json
from pathlib import Path
import re
import sys

SOLE = re.compile(r"\[SHOE\] SOLE (\w+) (\d+) (\w+) (\d+) ([-.\d]+) ([-.\d]+) (\w+) ")
EVENT = re.compile(r"\[TRANSFER\] (\w+) (\d+) (\w+) ")
PHYS = re.compile(r"\[PHYS\] PASS (\w+) (\d+) (\d+) (\d+) ")
BAND = .01


def gaps(records, case, frame, prefix):
    return [records[case, frame, prefix + foot] for foot in ("FootL", "FootR")]


def count_gaps(records, case, frames, prefix):
    lower = {frame: min(gaps(records, case, frame, prefix)) for frame in frames}
    return {
        "frames": len(frames),
        "penetrating": [frame for frame, gap in lower.items() if gap < -BAND],
        "both_floating": [frame for frame, gap in lower.items() if gap > BAND],
        "minimum_lower_gap_dora": min(lower.values(), default=None),
        "maximum_lower_gap_dora": max(lower.values(), default=None),
    }


def main(output):
    measurement = json.loads((output / "LIVE_STEP_MEASUREMENTS.json").read_bytes())
    native = (output / "DORA_LIVE_FULL_SHOES.txt").read_text(encoding="utf-8")
    live = (output / "DORA_LIVE_SUPPORT.txt").read_text(encoding="utf-8")
    assert "[error]" not in native and "[error]" not in live
    rays, groups = map(int, re.search(r"\[SHOE\] DONE rays=(\d+) pairs=(\d+)", native).groups())
    assert rays == measurement["rays"] and groups == measurement["sample_count"] * 4
    records = {}
    for case, frame, foot, points, gap, maximum, body in SOLE.findall(native):
        key = (case, int(frame), foot)
        assert int(points) == 184 and key not in records and float(maximum) >= float(gap)
        assert body in {"floor", "step"}
        records[key] = float(gap)
    assert len(records) == groups and groups * 184 == rays
    physics = {
        case: {"frames": int(total), "capsule_grounded_frames": int(ground), "wall_contacts": int(hits)}
        for case, total, ground, hits in PHYS.findall(live)
    }
    assert len(physics) == 14 and "[PHYS] DONE 14" in live
    observed = {}
    for case, frame, event in EVENT.findall(live):
        observed.setdefault(case, []).append((int(frame), event))
    assert observed == {
        "LOW_STEP": [(59, "ARM"), (60, "BEGIN"), (90, "COMPLETE")],
        "STEP_SHIFTED": [(59, "ARM"), (60, "BEGIN"), (90, "COMPLETE")],
        "STEP_INTERRUPT": [(59, "ARM"), (60, "BEGIN"), (65, "INTERRUPT")],
    }
    result = {"native_rays": rays, "shoe_groups": groups, "band_dora": BAND,
              "candidate_sha256": measurement["candidate_sha256"], "physics": physics, "stair_cases": {}}
    for case, entry in measurement["cases"].items():
        frames = {int(frame): row for frame, row in entry["rows"].items()}
        active = [f for f, row in frames.items() if row["step_visible"]]
        grounded = [f for f, row in frames.items() if row["ground"]]
        inactive = set(frames) - set(active)
        inactive_difference = max(abs(a-b) for f in inactive
                                  for a, b in zip(gaps(records, case, f, ""), gaps(records, case, f, "Old")))
        assert inactive_difference < .000001
        result["stair_cases"][case] = {"active_frames": active, "events": entry["events"],
                                       "inactive_maximum_gap_change_dora": inactive_difference}
        for scope, selection in [("capsule_grounded", grounded), ("visible_transfer", active)]:
            before = count_gaps(records, case, selection, "Old")
            after = count_gaps(records, case, selection, "")
            result["stair_cases"][case][scope] = {"baseline": before, "live": after}
            print(case, scope, len(selection),
                  f'penetration {len(before["penetrating"])} -> {len(after["penetrating"])}',
                  f'both floating {len(before["both_floating"])} -> {len(after["both_floating"])}',
                  after["minimum_lower_gap_dora"], after["maximum_lower_gap_dora"])
        if case in {"LOW_STEP", "STEP_SHIFTED"}:
            assert active == list(range(60, 90))
            active_gaps = result["stair_cases"][case]["visible_transfer"]["live"]
            assert not active_gaps["penetrating"] and not active_gaps["both_floating"]
        elif case == "STEP_INTERRUPT":
            assert active == list(range(60, 65)) and frames[max(frames)]["ground"]
        else:
            assert not active
    (output / "NATIVE_LIVE_RESULT.json").write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main(Path(sys.argv[1]))
