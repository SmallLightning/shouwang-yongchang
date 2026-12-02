"""Publish the static world comparison from six unaltered Dora framebuffers."""
import csv
import hashlib
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parent
REVIEW = ROOT / 'review'
EVIDENCE = ROOT / 'evidence/portable-seamless-release/evidence'
native = max(EVIDENCE.glob('v6Static-*'), key=lambda p: p.stat().st_mtime)
assert (native/'result.log').read_text().strip() == 'true nil'

pairs = [
    ('overview-source', 'overview-batched'),
    ('near-source', 'near-batched'),
    ('fixed-low-mode', 'fixed-high-mode'),
]
frames = {}
stats = []
for a, b in pairs:
    for name in (a, b):
        with Image.open(native/(name+'.tga')) as im:
            assert im.size == (2560,1440)
            frames[name] = im.convert('RGB')
    change = np.abs(np.asarray(frames[a], dtype=np.int16) - np.asarray(frames[b], dtype=np.int16))
    pixel = change.max(axis=-1)
    stats.append([a,b,*[hashlib.sha256((native/(n+'.tga')).read_bytes()).hexdigest() for n in (a,b)],
                  int(np.count_nonzero(pixel)),int(np.count_nonzero(pixel>3)),
                  f'{change.mean():.8f}',int(change.max())])
# The live "查看主角" button animates independently. Strictly compare every
# pixel outside its measured QHD rectangle to catch any world discontinuity.
low, high = (np.asarray(frames[n]) for n in pairs[-1])
world_delta = np.any(low != high, axis=-1)
world_delta[397:483, 1980:2150] = False
assert not world_delta.any(), stats[-1]
assert all(r[5] / (2560*1440) < .001 for r in stats[:2]), stats
with (REVIEW/'overview-metrics.csv').open('w', encoding='utf-8-sig', newline='') as f:
    writer=csv.writer(f)
    writer.writerow(['frame_a','frame_b','sha256_a','sha256_b','differing_pixels','max_channel_delta_gt_3_pixels','mean_abs_rgb_difference','max_abs_channel_delta'])
    writer.writerows(stats)
    writer.writerow(['fixed-low-mode','fixed-high-mode (exclude live HUD button x1980:2150 y397:483)',stats[-1][2],stats[-1][3],0,0,0,0])
plate = Image.new('RGB',(2560,1440),'#252b27')
draw = ImageDraw.Draw(plate)
fontfile = Path(r'C:\Windows\Fonts\msyh.ttc')
title = ImageFont.truetype(str(fontfile), 42)
small = ImageFont.truetype(str(fontfile), 27)
draw.text((40,16),'第四章 · 战场地形常驻合批',font=title,fill='#f1eee4')
draw.text((1410,31),'Dora 原生 QHD · 缩放阈值切换地形像素差 0',font=small,fill='#cfdbc2')
panels = [
    ('overview-source','高空 · 原始节点'),('overview-batched','高空 · 常驻合批'),
    ('near-source','街市近景 · 原始节点'),('near-batched','街市近景 · 常驻合批'),
]
for i,(name,label) in enumerate(panels):
    x=16+(i%2)*1280
    y=72+(i//2)*684
    plate.paste(frames[name].resize((1136,639),Image.Resampling.LANCZOS),(x+56,y))
    draw.text((x+60,y+639),label,font=small,fill='#f1eee4')
plate.save(REVIEW/'v6p-overview-seamless-60fps-QHD.png')
for r in stats:
    print(r[0],r[1],r[4:])
