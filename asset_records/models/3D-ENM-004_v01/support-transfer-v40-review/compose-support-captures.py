"""Lay out three matched Dora captures and preserve each raw input's hash."""
from hashlib import sha256
import json
from pathlib import Path
import re
import sys

from PIL import Image, ImageDraw, ImageFont

output, source = map(Path, sys.argv[1:])
log = (output / "DORA_SUPPORT_CAPTURE.txt").read_text(encoding="utf-8")
assert "[error]" not in log and "[CAPTURE] DONE pairs=3 Dora=1.10.2.17" in log
verified = {}
for filename, frame, t1, t2 in re.findall(r"\[CAPTURE\] FRAME (\w+.png) (\d+) ([\d.]+) ([\d.]+) 720x540", log):
    file = source / filename
    with Image.open(file) as im:
        assert im.size == (720,540)
    assert t1 == t2
    verified[filename] = {"frame": int(frame), "time": float(t1), "sha256": sha256(file.read_bytes()).hexdigest()}

canvas = Image.new("RGB", (1096,1356), "#f7f4ee")
pen = ImageDraw.Draw(canvas)
face = "C:/Windows/Fonts/msyh.ttc"
heading, label = [ImageFont.truetype(face, size) for size in (27, 19)]
ink = "#28241d"
pen.text((25,14), "敌方将领 · 坡面支撑脚同机位复验", font=heading, fill=ink)
pen.text((25,53), "左列 v39　右列 v40 · 两列使用同一坡面、同一胶囊位置与播放时点", font=label, fill=ink)
rows = [("RAMP_RESTART_feet","长坡再起步 · 第 199 帧 · 鞋底细节"),
        ("RAMP_RESTART_full","长坡再起步 · 第 199 帧 · 全身"),
        ("RAMP_feet","14° 坡面收步 · 第 151 帧 · 鞋底细节")]
for row, (key, name) in enumerate(rows):
    y = 98 + 416*row
    pen.text((25,y), name, font=label, fill=ink)
    pair = [f"{key}_{v}.png" for v in ("V39","V40")]
    assert verified[pair[0]]["time"] == verified[pair[1]]["time"]
    for x, file in zip((25,560), pair):
        with Image.open(source / file) as shot:
            canvas.paste(shot.resize((504,378), Image.Resampling.LANCZOS), (x,y+26))
canvas.save(output / "SUPPORT_CAPTURE_COMPARISON.jpg", quality=92, optimize=True)
(output / "CAPTURE_OUTPUT_SHA256.json").write_text(json.dumps(verified, indent=2)+"\n",encoding="utf-8")


