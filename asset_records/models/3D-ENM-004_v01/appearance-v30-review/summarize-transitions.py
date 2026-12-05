"""Summarize actual Dora transition probes and arrange original runtime frames."""
import argparse
from hashlib import sha256
import json
from math import dist
from pathlib import Path
import re
import runpy

import numpy as np

from PIL import Image, ImageDraw, ImageFont

SAMPLE = re.compile(r"\[SWITCH\] SAMPLE (\S+) (\S+) ([\d.]+) (.*)")
PROBE = re.compile(r"(\w+):(-?[\d.]+),(-?[\d.]+),(-?[\d.]+)")
HANDOFF = re.compile(r"\[SWITCH\] HANDOFF (\S+) (\S+) (\S+) ([\d.]+) (-?[\d.]+)")
FEET = ("FootL", "FootR")
NAMES = {"Hips", *FEET, "SkirtL", "SkirtR", "HandR"}


def read_log(path, expected):
    text = path.read_text(encoding="utf-8-sig")
    assert f"[SWITCH] DONE jobs={len(expected)}" in text
    samples = {}
    for identifier, stage, time, probes in SAMPLE.findall(text):
        positions = {name: [float(x), float(y), float(z)] for name, x, y, z in PROBE.findall(probes)}
        assert positions.keys() == NAMES
        assert stage not in samples.setdefault(identifier, {})
        samples[identifier][stage] = {"time": float(time), "probes": positions}
    assert samples.keys() == set(expected)
    comparisons = {}
    for identifier, origin, destination, phase, request in HANDOFF.findall(text):
        stages = samples[identifier]
        target = {"PRE", "IMMEDIATE", *(f"AFTER_{i}" for i in range(1, 8))}
        assert stages.keys() == target | ({"MID"} if identifier.startswith("BRIDGE_") else set())
        comparisons[identifier] = {
            "source": origin, "destination": destination,
            "switch_source_seconds": float(phase),
            "requested_source_seconds": float(request) if float(request) >= 0 else None,
            "stages": {key: entry["time"] for key, entry in stages.items()},
        }
    assert comparisons.keys() == set(expected)
    assert all(c == 0.0 for stages in samples.values() for entry in stages.values()
               for vector in entry["probes"].values() for c in vector), "Probe calibration needs review"
    return comparisons


def reconstruct(model, comparisons):
    scale = 16 / 33.585
    for row in comparisons.values():
        prior = model.curves(row["source"])
        after = model.curves(row["destination"])
        before = model.world(prior, row["switch_source_seconds"])
        values = {}
        for stage, t in (("destination_time_zero", 0.0), ("first_simulation_update", row["stages"]["AFTER_1"])):
            world = model.world(after, t)
            values[stage] = {
                name: scale * dist(before[model.ids[name]][:3, 3], world[model.ids[name]][:3, 3])
                for name in sorted(NAMES)
            }
        row["reconstructed_joint_deltas_dora"] = values


def measure_frames(frames, comparisons):
    for identifier, row in comparisons.items():
        masks = []
        for label in ("PRE", "POST"):
            with Image.open(frames / f"{identifier}_{label}.png") as im:
                roi = im.convert("RGB").crop((240, 405, 485, 470))
                masks.append(np.asarray(roi).max(axis=2) < 120)
        union = (masks[0] | masks[1]).sum()
        assert union > 100
        row["dora_lower_leg_render_iou"] = float((masks[0] & masks[1]).sum() / union)



def make_poster(old, new, dest):
    panels = (
        ("v29 直接切换", old, "STOP_A_RAW", ("PRE", "POST"), ("跨步时", "切到待机后首帧")),
        ("v30 收步候选", new, "BRIDGE_A", ("PRE", "POST", "MID"), ("切换前", "切换后首帧", "收步中段")),
        ("v30 收步结束", new, "END_A", ("PRE", "POST"), ("收步结束", "切到待机后首帧")),
    )
    poster = Image.new("RGB", (896, 1198), "#f5f0e6")
    draw = ImageDraw.Draw(poster)
    font = "C:/Windows/Fonts/msyh.ttc"
    heading = ImageFont.truetype(font, 28)
    label = ImageFont.truetype(font, 18)
    draw.text((28, 15), "敌方将领 · Dora 行走收步对照", font=heading, fill="#221b16")
    for i, (title, source, identifier, stages, captions) in enumerate(panels):
        y = 62 + 374 * i
        draw.text((28, y), title, font=label, fill="#2d2521")
        for j, (stage, caption) in enumerate(zip(stages, captions)):
            with Image.open(source / f"{identifier}_{stage}.png") as original:
                assert original.size == (720, 576)
                crop = original.crop((228, 83, 498, 478)).resize((222, 325), Image.Resampling.NEAREST)
            x = 28 + j * 244
            poster.paste(crop, (x, y + 28))
            draw.text((x, y + 352), caption, font=label, fill="#2d2521")
    poster.save(dest, quality=92, subsampling=0)


def main():
    parser = argparse.ArgumentParser()
    for label in ("old_log","new_log","old_frames","new_frames","output","poster","asset","old_glb","new_glb"):
        parser.add_argument(label, type=Path)
    a = parser.parse_args()
    old = read_log(a.old_log, ("START","STOP_A_RAW","STOP_A_GATE","STOP_B_RAW","STOP_B_GATE","CUE_START","CUE_END","BEND_END"))
    new = read_log(a.new_log, ("BRIDGE_A","BRIDGE_B","END_A","END_B"))
    get_model = runpy.run_path(str(a.asset / "appearance-v14-review/fit-coat-motion.py"))["Model"]
    for rows, model, frames in ((old, a.old_glb, a.old_frames), (new, a.new_glb, a.new_frames)):
        reconstruct(get_model(model), rows)
        measure_frames(frames, rows)
    summary = {
        name: {
            "foot_boundary_dora": round(max(entry["reconstructed_joint_deltas_dora"]["destination_time_zero"][n] for n in FEET), 7),
            "foot_first_tick_dora": round(max(entry["reconstructed_joint_deltas_dora"]["first_simulation_update"][n] for n in FEET), 7),
            "render_lower_leg_iou": round(entry["dora_lower_leg_render_iou"], 4),
        }
        for name, entry in {**old, **new}.items()
    }
    payload = {
        "engine_evidence": "Dora playback timings and actual lower-leg render masks. IoU is a cropped two-frame screen-space continuity signal, not a reference match score.",
        "joint_evidence": "Same GLB sampled at engine-reported phases. World-space Node3D attachment probes returned only origin coordinates and were rejected.",
        "sha256": {k: sha256(p.read_bytes()).hexdigest() for k, p in
                   (("baseline_log", a.old_log), ("candidate_log", a.new_log), ("baseline_glb", a.old_glb), ("candidate_glb", a.new_glb))},
        "baseline": old, "candidate": new, "summary": summary,
    }
    a.output.write_text(json.dumps(payload, indent=2)+"\n", encoding="utf-8")
    make_poster(a.old_frames,a.new_frames,a.poster)
    print(json.dumps(summary))


if __name__ == "__main__":
    main()
