"""Review timed Dora handoffs and assemble a same-camera frame comparison."""
import argparse
from hashlib import sha256
import json
from math import dist
from pathlib import Path
import re
import runpy

import numpy as np
from PIL import Image, ImageDraw, ImageFont

HANDOFF = re.compile(r"\[TIMED\] HANDOFF (\S+) (\S+) phase=([\d.]+) wanted=([\d.]+) error=(-?[\d.]+) request=([\d.]+) wait=([\d.]+) wraps=(\d+)")
POST = re.compile(r"\[TIMED\] FRAME (\S+) POST ([\d.]+) 720x576")
NAMES = ("FootL", "FootR", "Hips", "SkirtL", "SkirtR", "HandR")
SCALE = 16 / 33.585


def review_log(path, expected, model):
    log = path.read_text(encoding="utf-8-sig")
    assert f"[TIMED] DONE {len(expected)}" in log and "[error]" not in log
    first_updates = dict(POST.findall(log))
    result = {}
    for label, stop, phase, wanted, err, request, wait, wraps in HANDOFF.findall(log):
        phase, wanted, err, request, wait, wraps = float(phase),float(wanted),float(err),float(request),float(wait),int(wraps)
        assert abs(err - (phase-wanted)) <= 1.1e-8
        assert f"[TIMED] FINISH {label}" in log and f"[TIMED] IDLE {label}" in log
        assert abs(err) <= .0007 and 0 <= wait < .5
        assert wraps == int(label == "WRAP_A")
        start = model.world(model.curves("Walk"), phase)
        dest = model.curves(stop)
        table = {}
        for stage, time in (("boundary", 0.0), ("first_frame", float(first_updates[label]) if label in first_updates else None)):
            if time is None:
                continue
            arrived = model.world(dest, time)
            table[stage] = {k: dist(start[model.ids[k]][:3,3], arrived[model.ids[k]][:3,3])*SCALE for k in NAMES}
        result[label] = {"clip": stop, "phase": phase,"authored_phase": wanted,"error_seconds": err,
                         "actual_request_phase": request,"input_wait_seconds": wait,"loop_boundaries":wraps,
                         "reconstructed_joint_delta_dora":table}
    assert set(result) == set(expected)
    return result


def frame_pair(folder, label):
    images = []
    masks = []
    for stage in ("PRE","POST"):
        with Image.open(folder / f"{label}_{stage}.png") as image:
            assert image.size == (720,576)
            pixels = np.asarray(image.convert("RGB"))
            images.append(pixels)
            masks.append(pixels[405:470,240:485,:].max(axis=2) < 120)
    intersection = int((masks[0] & masks[1]).sum())
    union = int((masks[0] | masks[1]).sum())
    assert union > 100
    return {"leg_mask_intersection":intersection,"leg_mask_union":union,"leg_mask_iou":intersection/union,
            "full_rgb_changed_pixels":int(np.any(images[0] != images[1],axis=2).sum())}


def poster(path, baseline, shots, finish):
    rows = (
        ("v29 · 跨步中直接切待机",baseline,"STOP_A_RAW",("PRE","POST"),("切换前","切换后首帧")),
        ("v30 · 左脚先收",shots,"NORMAL_A",("PRE","POST","MID"),("切换前","切换后首帧","收步中段")),
        ("v30 · 右脚先收",shots,"NORMAL_B",("PRE","POST","MID"),("切换前","切换后首帧","收步中段")),
        ("v30 · 收步结束接待机",finish,"END_A",("PRE","POST"),("收步结束","待机初始姿态")),
    )
    board = Image.new("RGB",(730,1340),"#f5f0e6")
    brush = ImageDraw.Draw(board)
    font = "C:/Windows/Fonts/msyh.ttc"
    title = ImageFont.truetype(font,26)
    small = ImageFont.truetype(font,16)
    brush.text((24,15),"敌方将领 · Dora 收步实拍",font=title,fill="#221b16")
    for i,(heading,folder,identifier,stages,captions) in enumerate(rows):
        y = 62+i*315
        brush.text((24,y),heading,font=small,fill="#221b16")
        for j,(stage,caption) in enumerate(zip(stages,captions)):
            x = 24+203*j
            with Image.open(folder / f"{identifier}_{stage}.png") as im:
                crop = im.crop((228,83,498,478)).resize((175,256),Image.Resampling.NEAREST)
            board.paste(crop,(x,y+24))
            brush.text((x,y+281),caption,font=small,fill="#221b16")
    board.save(path,quality=94,subsampling=0)


def main():
    cli = argparse.ArgumentParser()
    for name in ("asset","glb","trial","baseline_frames","timed_frames","finish_frames"):
        cli.add_argument(name,type=Path)
    a = cli.parse_args()
    model = runpy.run_path(str(a.asset / "appearance-v14-review/fit-coat-motion.py"))["Model"](a.glb)
    timings = a.trial / "DORA_TIMED_V2.txt"
    captures = a.trial / "DORA_TIMED_FRAMES.txt"
    live = review_log(timings,("NORMAL_A","NORMAL_B","FAST_A","SLOW_B","WRAP_A"),model)
    shots = review_log(captures,("NORMAL_A","NORMAL_B"),model)
    for group, ids, files in ((shots,("NORMAL_A","NORMAL_B"),a.timed_frames),):
        for label in ids:
            group[label]["dora_frame_comparison"] = frame_pair(files,label)
    end = {label:frame_pair(a.finish_frames,label) for label in ("END_A","END_B")}
    assert all(not values["full_rgb_changed_pixels"] for values in end.values())
    result = {"sha256":{p.name:sha256(p.read_bytes()).hexdigest() for p in (a.glb,timings,captures)},
              "without_capture_pause":live,"with_capture_pause":shots,"initial_idle_frames":end}
    (a.trial/"TIMED_STOP_METRICS.json").write_text(json.dumps(result,indent=2)+"\n",encoding="utf-8")
    poster(a.trial/"TIMED_STOP_COMPARISON.jpg",a.baseline_frames,a.timed_frames,a.finish_frames)
    for name,row in shots.items():
        print(name,row["dora_frame_comparison"],
              "foot max boundary:",max(row["reconstructed_joint_delta_dora"]["boundary"][n] for n in ("FootL","FootR")),
              "foot max first frame:",max(row["reconstructed_joint_delta_dora"]["first_frame"][n] for n in ("FootL","FootR")))
    print("maximum observed phase error seconds",max(abs(x["error_seconds"]) for x in live.values()))
    print("measured request-to-clip wait seconds range",min(x["input_wait_seconds"] for x in live.values()),max(x["input_wait_seconds"] for x in live.values()))

if __name__ == "__main__":
    main()
