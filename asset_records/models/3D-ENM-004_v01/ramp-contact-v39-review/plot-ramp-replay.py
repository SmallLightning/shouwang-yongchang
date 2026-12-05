"""Plot matched sampled shoe depths relative to native Jolt terrain."""
import json
from pathlib import Path
import sys
from PIL import Image, ImageDraw, ImageFont

folder = Path(sys.argv[1])
data = json.loads((folder / "NATIVE_CONTACT_COMPARISON.json").read_bytes())
canvas = Image.new("RGB", (1160, 530), "#f7f4ee")
pen = ImageDraw.Draw(canvas)
face = "C:/Windows/Fonts/msyh.ttc"
title, label, tick = [ImageFont.truetype(face, size) for size in (27, 18, 15)]
ink, old, new = "#28241d", "#a14023", "#0f6068"
pen.text((32, 16), "敌方将领 · 收步与再起步的鞋底间距", font=title, fill=ink)
pen.text((32, 55), "同一胶囊轨迹，两鞋最低点距地面（Dora 单位） · 负值表示低于地面", font=label, fill=ink)
for index, (case, heading) in enumerate((("RAMP", "14° 坡面收步"), ("RAMP_RESTART", "长坡收步与再起步"))):
    origin, top, width, height = 81 + 565*index, 147, 465, 258
    rows = data[case]["sample_rows"]
    start, end = rows[0]["t"], rows[-1]["t"]
    y_bottom, y_top = -.057, .018
    def point(t, y):
        return origin + width*(t-start)/(end-start), top + height*(y_top-y)/(y_top-y_bottom)
    pen.text((origin, top-39), heading, font=label, fill=ink)
    for gap in (-.05, -.04, -.03, -.02, -.01, 0, .01):
        _, y = point(start, gap)
        pen.line((origin, y, origin+width, y), fill="#bd8878" if gap==-.01 else "#ddd7cd")
        pen.text((origin-48, y-10), f"{gap:.2f}", font=tick, fill=ink)
    for i in range(6):
        time = start + (end-start)*i/5
        x, _ = point(time, 0)
        pen.text((x, top+height+10), f"{time-start:.1f}", anchor="mt", font=tick, fill=ink)
    for key, color in (("old_gaps_dora", old), ("new_gaps_dora", new)):
        line = [point(row["t"], min(row[key].values())) for row in rows]
        pen.line(line, fill=color, width=3)
    pen.text((origin+width, top+height+38), "距试段开始（秒）", anchor="ra", font=tick, fill=ink)
for x, color, text in ((34, old, "原动作"), (162, new, "本轮候选")):
    pen.line((x, 491, x+29, 491), fill=color, width=4)
    pen.text((x+39, 481), text, font=tick, fill=ink)
pen.text((323, 481), "细红线为 −0.01 分析线。鞋底间距来自导出网格与本机原生地面射线。", font=tick, fill=ink)
canvas.save(folder / "RAMP_CONTACT_COMPARISON.png", optimize=True)

