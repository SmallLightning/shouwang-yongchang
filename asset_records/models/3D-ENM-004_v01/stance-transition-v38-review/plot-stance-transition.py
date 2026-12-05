"""Plot the native terrain-probe result on a common physical scale."""
import json
from pathlib import Path
import sys
from PIL import Image, ImageDraw, ImageFont

root = Path(sys.argv[1])
data = json.loads((root / "NATIVE_TRANSITION_METRICS.json").read_bytes())
canvas = Image.new("RGB", (1080, 522), "#f7f4ee")
pen = ImageDraw.Draw(canvas)
face = "C:/Windows/Fonts/msyh.ttc"
title, label, small = [ImageFont.truetype(face, size) for size in (27, 18, 15)]
pen.text((33, 17), "敌方将领 · 坡面站姿过渡", font=title, fill="#28241d")
pen.text((33, 55), "鞋底最低点距地面（Dora 单位） · 负值表示顶点低于地面", font=label, fill="#434039")
colors = ("#0f6068", "#a14023")
for index, (case, heading) in enumerate((("RAMP", "14° 坡面"), ("SIDE_IDLE", "双向倾斜坡面"))):
    left, top, width, height = 81 + 520 * index, 151, 413, 264
    pen.text((left, top - 39), heading, font=label, fill="#28241d")
    def point(t, y):
        return left + width * t / .25, top + height * (.01 - y) / .058
    gap = data["cases"][case]["shoe_lowest_gap_dora_by_sample"]
    for y in (.01, 0, -.01, -.02, -.03, -.04):
        _, row = point(0, y)
        color = "#b86a50" if y == -.01 else "#bfb9ad" if y == 0 else "#e0dad0"
        pen.line((left, row, left + width, row), fill=color)
        pen.text((left - 52, row - 11), f"{y:.2f}", font=small, fill="#434039")
    for t in (0, .05, .10, .15, .20, .25):
        col, _ = point(t, 0)
        pen.text((col, top + height + 8), f"{t:g}", font=small, fill="#434039", anchor="mt")
    for side, color in enumerate(colors):
        points = [point(i / 240, values[side]) for i, values in enumerate(gap)]
        if index == 0 and side == 1:
            for j in range(0, len(points) - 2, 4):
                pen.line(points[j:j+3], fill=color, width=2)
        else:
            pen.line(points, fill=color, width=3)
    pen.text((left + width, top + height + 34), "时间（秒）", font=small, fill="#434039", anchor="ra")
for x, color, label_text in zip((36,161), colors, ("左鞋", "右鞋")):
    pen.line((x, 485, x+26, 485), fill=color, width=3)
    pen.text((x+35, 475), label_text, font=small, fill="#28241d")
pen.text((292, 475), "细红线：此前使用的 −0.01 分析线。左图两鞋曲线重合。", font=small, fill="#434039")
canvas.save(root / "STANCE_TRANSITION.png", optimize=True)

