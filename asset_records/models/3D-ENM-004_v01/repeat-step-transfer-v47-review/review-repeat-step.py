"""Verify repeatable scene transitions and paired native shoe results."""
import json
from pathlib import Path
import re
import sys

SOLE = re.compile(r"\[SHOE\] SOLE (\w+) (\d+) (\w+) (\d+) ([-.\d]+) ([-.\d]+) (\w+) ")
EVENT = re.compile(r"\[TRANSFER\] (\w+) (\d+) (\w+) ([-.\d]+) ([-.\d]+) ([-.\d]+) ([-.\d]+)")
PHYS = re.compile(r"\[PHYS\] PASS (\w+) (\d+) (\d+) (\d+) ([-.\d]+) ([-.\d]+) ([-.\d]+)")
BAND = .01
FIRST = [(59, "ARM"), (60, "BEGIN"), (90, "COMPLETE")]
SECOND = [(119, "ARM"), (120, "BEGIN"), (150, "COMPLETE")]


def event_order(log, only):
    return [(int(frame), event) for case, frame, event, *_ in EVENT.findall(log) if case == only]


def gap_set(records, case, selection, prefix):
    mins = {f: min(records[case, f, prefix + foot] for foot in ("FootL", "FootR")) for f in selection}
    return {"frame_count": len(mins),
            "penetrating": [f for f, gap in mins.items() if gap < -BAND],
            "both_floating": [f for f, gap in mins.items() if gap > BAND],
            "minimum_lower_gap_dora": min(mins.values(), default=None),
            "maximum_lower_gap_dora": max(mins.values(), default=None)}


def main(output):
    data = json.loads((output / "LIVE_STEP_MEASUREMENTS.json").read_bytes())
    raw = (output / "DORA_LIVE_SUPPORT.txt").read_text(encoding="utf-8")
    control = (output / "DORA_V46_CONTROL.txt").read_text(encoding="utf-8")
    shoe = (output / "DORA_LIVE_FULL_SHOES.txt").read_text(encoding="utf-8")
    assert all("[error]" not in log for log in (raw, control, shoe))
    assert "[PHYS] DONE 17" in raw and "[PHYS] DONE 1" in control
    rays, groups = map(int, re.search(r"\[SHOE\] DONE rays=(\d+) pairs=(\d+)", shoe).groups())
    assert rays == data["rays"] == 184 * groups and groups == 4 * data["sample_count"]
    records = {}
    for case, frame, foot, points, gap, maximum, body in SOLE.findall(shoe):
        key = (case, int(frame), foot)
        assert int(points) == 184 and key not in records and float(maximum) >= float(gap)
        assert body in {"floor", "step", "step2"}
        records[key] = float(gap)
    assert len(records) == groups
    control_order = event_order(control, "TWO_STEPS")
    reference_frames = [frame for frame, _ in control_order]
    assert [event for _, event in control_order] == ["ARM", "BEGIN", "COMPLETE"]
    offset = 60 - reference_frames[1]
    assert [frame + offset for frame in reference_frames] == [59, 60, 90]
    trace = re.compile(r"\[PHYS\] SAMPLE TWO_STEPS (\d+) [-.\d]+ [-.\d]+ Walk Walk ([-.\d]+) ([-.\d]+) ([-.\d]+) ([-.\d]+)")
    control_samples = {int(f) + offset: tuple(map(float, values)) for f, *values in trace.findall(control)}
    v47_samples = {int(f): tuple(map(float, values)) for f, *values in trace.findall(raw)}
    aligned_errors = [tuple(abs(a - b) for a, b in zip(control_samples[f], v47_samples[f]))
                      for f in range(60, 151)]
    peak_phase_delta = max(phase for phase, *_ in aligned_errors)
    peak_position_delta = max((x*x + y*y + z*z)**.5 for _, x, y, z in aligned_errors)
    assert peak_phase_delta < .00001 and peak_position_delta < .00001
    physics = {case: {"frames": int(total), "grounded": int(ground), "blocks": int(hits),
                      "end_dora": [float(x), float(y), float(z)]}
               for case, total, ground, hits, x, y, z in PHYS.findall(raw)}
    assert len(physics) == 17
    expectations = {"TWO_STEPS": FIRST + SECOND,
                    "TWO_STEPS_PHASE_MISS": FIRST,
                    "REARM_AFTER_CANCEL": [(59, "ARM"), (60, "MISSED_SYNC")] + SECOND}
    all_event_cases = {r[0] for r in EVENT.findall(raw)}
    assert all_event_cases == {*expectations, "LOW_STEP", "STEP_SHIFTED", "STEP_INTERRUPT"}
    assert event_order(raw, "LOW_STEP") == event_order(raw, "STEP_SHIFTED") == FIRST
    assert event_order(raw, "STEP_INTERRUPT") == [(59, "ARM"), (60, "BEGIN"), (65, "INTERRUPT")]
    metrics = {"candidate_sha256": data["candidate_sha256"], "native_rays": rays, "native_groups": groups,
               "physics": physics, "v46_control": control_order, "control_frame_offset": offset,
               "control_max_walk_phase_delta": peak_phase_delta,
               "control_max_capsule_position_delta": peak_position_delta, "cases": {}}
    for case, expected in expectations.items():
        assert event_order(raw, case) == expected, (case, event_order(raw, case))
        assert abs(physics[case]["end_dora"][1] - .24) < .001
        entry = data["cases"][case]
        rows = {int(f): r for f, r in entry["rows"].items()}
        visible = [f for f, row in rows.items() if row["step_visible"]]
        expected_visible = []
        first, second = list(range(60, 90)), list(range(120, 150))
        if (60, "BEGIN") in expected:
            expected_visible += first
        if (120, "BEGIN") in expected:
            expected_visible += second
        assert visible == expected_visible
        for span in (first, second):
            times = [rows[f]["phase"] for f in span if rows[f]["step_visible"]]
            assert all(a < b for a, b in zip(times, times[1:]))
        assert max(abs(records[case, f, foot] - records[case, f, "Old" + foot])
                   for f in set(rows)-set(visible) for foot in ("FootL", "FootR")) < .000001
        metrics["cases"][case] = {"events": entry["events"], "visible_frames": visible, "scopes": {}}
        for label, span in (("lower_window", first), ("upper_window", second),
                            ("capsule_grounded", [f for f, row in rows.items() if row["ground"]])):
            before = gap_set(records, case, span, "Old")
            after = gap_set(records, case, span, "")
            print(case, label, f'float {len(before["both_floating"])} to {len(after["both_floating"])}',
                  f'penetration {len(before["penetrating"])} to {len(after["penetrating"])}',
                  after["minimum_lower_gap_dora"], after["maximum_lower_gap_dora"])
            metrics["cases"][case]["scopes"][label] = {"fallback": before, "visible": after}
            if span and set(span).issubset(visible):
                assert not after["both_floating"] and not after["penetrating"], (case, label, after)
    (output / "NATIVE_REPEAT_RESULT.json").write_text(json.dumps(metrics, indent=2) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main(Path(sys.argv[1]))
