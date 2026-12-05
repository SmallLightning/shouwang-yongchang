"""Verify same-engine render pairs and lay out unscaled copies of the captured pixels."""
import hashlib
import json
import re
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFont

root = Path(sys.argv[1])
poses = ('IDLE', 'WALK')
views = ('HIGH8', 'FAR15', 'REAR15', 'EDGE15', 'MAX45')
modes = ('CONTROL', 'SHOULDER_BLUE', 'SHOULDER_BROWN', 'SHOULDER_BOTH', 'FLAG_BLUE',
         'FLAG_BROWN', 'FLAG_BOTH', 'COMBINED', 'SOLO_BLUE', 'SOLO_BROWN', 'EMPTY', 'AGAIN')
raster = (1080, 720)
threshold = 16

def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()

def mask(left, right, limit=threshold):
    return np.max(np.abs(left - right), axis=2) >= limit

def bounds(changes):
    y, x = np.nonzero(changes)
    return None if not len(x) else [int(x.min()), int(y.min()), int(x.max()) + 1, int(y.max()) + 1]

def describe(changes):
    return {'pixels': int(changes.sum()), 'bounds': bounds(changes)}

log = (root / 'DORA_STDOUT.txt').read_text(encoding='utf-8')
assert '[CAPTAIN] BOOT 1.10.2.17' in log and '[CAPTAIN] DONE 120' in log
matches = re.findall(r'\[CAPTAIN\] FRAME (\S+) (\S+) (\S+) (\d+)x(\d+)', log)
assert len(matches) == len({row[0] for row in matches}) == 120
timing = {tag: (clip, float(when), (int(w), int(h))) for tag, clip, when, w, h in matches}
assert set(timing) == {f'{p}_{v}_{m}' for p in poses for v in views for m in modes}
frames = {}
comparisons = {}
for pose in poses:
    assert len({(clip, when) for tag, (clip, when, _) in timing.items() if tag.startswith(pose + '_')}) == 1
    for view in views:
        key = f'{pose}_{view}'
        pictures = {}
        for mode in modes:
            tag = f'{key}_{mode}'
            filename = root / 'frames' / f'{tag}.png'
            clip, when, size = timing[tag]
            with Image.open(filename) as picture:
                assert picture.size == size == raster
                pictures[mode] = np.array(picture.convert('RGB'), dtype=np.int16)
            frames[tag] = {'clip': clip, 'time': when, 'sha256': sha(filename)}
        baseline = pictures['CONTROL']
        assert np.array_equal(baseline, pictures['AGAIN'])
        scene_bounds = bounds(mask(pictures['COMBINED'], pictures['EMPTY']))
        checks = {'scene_bounds': scene_bounds,
                  'combined_shoulder_delta': describe(mask(pictures['COMBINED'], pictures['FLAG_BOTH'])),
                  'combined_flag_delta': describe(mask(pictures['COMBINED'], pictures['SHOULDER_BOTH'])),
                  'roles': {}}
        expected_shoulder = np.zeros(baseline.shape[:2], dtype=bool)
        for role in ('BLUE', 'BROWN'):
            actor = mask(pictures[f'SOLO_{role}'], pictures['EMPTY'])
            shoulder = mask(pictures[f'SHOULDER_{role}'], baseline)
            flag = mask(pictures[f'FLAG_{role}'], baseline)
            expected_shoulder |= shoulder
            position = bounds(actor)
            assert position is not None
            checks['roles'][role.lower()] = {
                'captain_solo_height': position[3] - position[1],
                'captain_solo_bounds': position,
                'shoulder': describe(shoulder),
                'flag': describe(flag),
                'flag_pixels_inside_captain_silhouette': int((flag & actor).sum()),
            }
        checks['pixels_changed_by_flags_in_shoulder_signal'] = int(
            np.logical_xor(expected_shoulder, mask(pictures['COMBINED'], pictures['FLAG_BOTH'])).sum())
        assert np.array_equal(expected_shoulder, mask(pictures['SHOULDER_BOTH'], baseline))
        comparisons[key] = checks

out = {'rgb_channel_threshold': threshold, 'exact_repeat_frames': 10,
       'dimensions': raster, 'frames': frames, 'comparisons': comparisons}
(root / 'FORMATIONS.json').write_text(json.dumps(out, indent=2) + '\n', encoding='utf-8')

def font(size):
    return ImageFont.truetype('C:/Windows/Fonts/msyh.ttc', size)

def draw_comparison(rows, output):
    columns = [('CONTROL', '无肩条 · 无旗'), ('SHOULDER_BOTH', '仅装肩条'),
               ('FLAG_BOTH', '仅独立队旗'), ('COMBINED', '肩条与独立队旗')]
    crops = []
    for key, _ in rows:
        x1, y1, x2, y2 = comparisons[key]['scene_bounds']
        crops.append((x1 - 11, y1 - 9, x2 + 11, y2 + 9))
    gap = 16
    col = max(216, *(b[2] - b[0] for b in crops))
    width = 32 + 4 * col + 3 * gap
    height = 133 + sum(b[3] - b[1] + 56 for b in crops)
    board = Image.new('RGB', (width, height), '#f2ede4')
    pen = ImageDraw.Draw(board)
    pen.text((16, 15), '小队队长与独立队旗｜Dora 队列实拍', font=font(27), fill='#223831')
    pen.text((16, 56), '从原帧等比例截取，同行四张截图使用相同画幅。两个四人组各有一名试装者，队旗独立放在队侧。', font=font(15), fill='#223831')
    for index, (_, label) in enumerate(columns):
        pen.text((16 + index * (col + gap), 93), label, font=font(18), fill='#223831')
    y = 124
    for (key, label), crop in zip(rows, crops):
        pen.text((16, y), label, font=font(15), fill='#223831')
        for index, (mode, _) in enumerate(columns):
            with Image.open(root / 'frames' / f'{key}_{mode}.png') as picture:
                board.paste(picture.crop(crop).convert('RGB'), (16 + index * (col + gap), y + 27))
        y += crop[3] - crop[1] + 56
    board.save(root / output)

draw_comparison([('IDLE_HIGH8', '高位斜俯 · 待机'),
                 ('IDLE_FAR15', '指挥前斜 · 待机'),
                 ('IDLE_REAR15', '指挥后斜 · 待机')], 'FORMATION_COMPARISON.png')
draw_comparison([('WALK_FAR15', '指挥前斜 · 行走取样'),
                 ('WALK_EDGE15', '接近旗侧缘 · 行走取样'),
                 ('WALK_MAX45', '高空总览 · 行走取样')], 'WALK_DISTANCE.png')

for key, row in comparisons.items():
    print(key, *(f"{role}: shoulder {v['shoulder']['pixels']}, flag {v['flag']['pixels']}, actor {v['captain_solo_height']} px, overlap {v['flag_pixels_inside_captain_silhouette']}" for role, v in row['roles'].items()),
          'both', row['combined_shoulder_delta']['pixels'], row['combined_flag_delta']['pixels'], 'xor', row['pixels_changed_by_flags_in_shoulder_signal'])
