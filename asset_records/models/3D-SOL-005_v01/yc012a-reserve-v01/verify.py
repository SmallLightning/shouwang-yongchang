"""Check the reserve slot against recorded game state and draw the actual image pairs."""
import hashlib
import json
import math
import re
import subprocess
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFont

root, repo = map(Path, sys.argv[1:])
shots = ('A_DEPLOY', 'B_ORDER', 'C_MOVE', 'D_ARRIVE')
variants = ('BASE', 'REUSE', 'EMPTY', 'AGAIN')

def sha(data):
    return hashlib.sha256(data).hexdigest()

def read_file(name):
    return (root / 'frames' / name).read_bytes()

log = (root / 'DORA_STDOUT.txt').read_text(encoding='utf-8')
assert '[RESERVE] BOOT 1.10.2.17 ZOOM 55' in log and '[RESERVE] DONE 16' in log
assert '[RESERVE] PANEL A_DEPLOY 弓队4 · 6人 预备 ◀' in log
assert '[RESERVE] PANEL B_ORDER 弓队4 · 6人 行军 26.4s ◀' in log
games = re.findall(r'\[RESERVE\] PRIOR (\d+) (\S+) (\S+) (\d+)', log)
assert tuple(row[0] for row in games) == ('6', '12')
assert int(games[0][3]) == 4 and float(games[0][2]) > 0
paused = re.findall(r'\[RESERVE\] PAUSED (\d+) (\S+)', log)
assert len(paused) == 1 and paused[0][0] == '2' and 0 < float(paused[0][1]) < 9
inputs = json.loads((root / 'INPUTS.json').read_text(encoding='utf-8'))
assert len(inputs['game_files']) == 262 and len(inputs['candidate_files']) == 9
original = subprocess.check_output(['git', '-C', str(repo), 'cat-file', 'blob',
                                    inputs['game_commit'] + ':tasks/YC-012A/march.lua'])
assert sha(original) == inputs['game_files']['march.lua']
routes = re.findall(r'\["points"\]=\{(.*?)\},\["length"\]=([0-9.]+)', original.decode())
assert len(routes) == 16
def route(index):
    points, length = routes[index]
    return [(float(x), float(y)) for x, y in re.findall(r'\{([0-9.]+),([0-9.]+)\}', points)], float(length)

path, length = route(12)
actual_path_length = sum(math.dist(a, b) for a, b in zip(path, path[1:]))
assert abs(length - actual_path_length) < 1e-7
travel_time = length / 2.45
assert abs(float(games[0][1]) + float(games[0][2]) - travel_time) < 1e-7

capture_states = {}
for row in re.findall(r'\[RESERVE\] STATE ([^\r\n]+)', log):
    tag, phase, wave, selected, orders, zone, count, clock, eta, x, y, z, clip, sample = row.split()
    capture_states[tag] = dict(phase=phase, wave=int(wave), selected=int(selected), orders=int(orders),
                               zone=int(zone), count=int(count), clock=float(clock), eta=float(eta),
                               point=[float(x), float(y), float(z)], clip=clip, sample=float(sample))
assert len(capture_states) == 16
for shot in shots:
    assert all(capture_states[shot + '_' + mode] == capture_states[shot + '_REUSE'] for mode in variants)
    assert capture_states[shot + '_REUSE']['selected'] == 4
    assert capture_states[shot + '_REUSE']['count'] == 6
deploy, order, move, arrive = (capture_states[tag + '_REUSE'] for tag in shots)
assert (deploy['phase'], deploy['orders'], deploy['eta']) == ('部署', 2, 0)
assert order['orders'] == 1 and abs(order['eta'] - travel_time) < 1e-7
assert move['clip'] == 'Walk' and move['zone'] == 4 and abs(move['clock'] + move['eta'] - travel_time) < 1e-7
assert arrive['zone'] == 1 and arrive['eta'] == 0 and arrive['wave'] == 2
def on_route(distance):
    for a, b in zip(path, path[1:]):
        step = math.dist(a, b)
        if distance <= step:
            t = distance / step
            return a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t
        distance -= step
    return path[-1]
for state, expected in zip((deploy, order, move, arrive), (path[0], path[0], on_route(2.45 * move['clock']), path[-1])):
    assert math.dist(state['point'][::2], expected) < .0001

def mask(a, b, threshold=1):
    return np.max(np.abs(a - b), axis=2) >= threshold
def bounds(changes):
    y, x = np.nonzero(changes)
    return [int(x.min()), int(y.min()), int(x.max()) + 1, int(y.max()) + 1]

hashes, metrics, board_crops = {}, {}, {}
for shot in shots:
    frames = {}
    for mode in variants:
        filename = shot + '_' + mode + '.png'
        with Image.open(root / 'frames' / filename) as img:
            assert img.size == (1280, 720)
            frames[mode] = np.array(img.convert('RGB'), dtype=np.int16)
        hashes[filename] = sha(read_file(filename))
    base, reuse, empty, again = (frames[key] for key in variants)
    assert np.array_equal(base, again)
    changed = mask(base, reuse)
    b = bounds(changed)
    assert 540 < b[0] < b[2] < 740 and 240 < b[1] < b[3] < 480
    metrics[shot] = {
        'base_vs_reuse_pixels': int(changed.sum()),
        'base_vs_reuse_ge16': int(mask(base, reuse, 16).sum()),
        'reused_pixels_ge16_vs_empty': int(mask(reuse, empty, 16).sum()),
        'bounds': b,
    }
    cx, cy = (b[0] + b[2]) // 2, (b[1] + b[3]) // 2
    board_crops[shot] = (cx - 43, cy - 35, cx + 43, cy + 35)

for shot in shots[:2]:
    filename = shot + '_FULL.tga'
    with Image.open(root / 'frames' / filename) as img:
        assert img.size == (1920, 1080)
    hashes[filename] = sha(read_file(filename))

result = {'runtime': '1.10.2.17', 'zoom': 55, 'route': path,
          'route_length': length, 'travel_time': travel_time, 'first_drill': games[0],
          'paused': paused[0], 'states': capture_states, 'metrics': metrics, 'hashes': hashes,
          'identical_repeat_groups': 4}
(root / 'RESULTS.json').write_text(json.dumps(result, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')

def font(size):
    return ImageFont.truetype('C:/Windows/Fonts/msyh.ttc', size)

board = Image.new('RGB', (1112, 515), '#f1ebe0')
draw = ImageDraw.Draw(board)
draw.text((20, 15), '3D-SOL-005 预备队｜原地图同机位实拍', font=font(27), fill='#23362b')
draw.text((20, 58), '每列是同一队伍状态，均为游戏实际指挥 55 档。画面裁切后用最近邻放大 3 倍。', font=font(16), fill='#23362b')
labels = ('校场待命', '调动已登记', '路线中 · 2.4 秒', '第二波抵达')
for col, (shot, label) in enumerate(zip(shots, labels)):
    x = 20 + col * 274
    draw.text((x, 94), label, font=font(21), fill='#23362b')
    for index, mode in enumerate(('BASE', 'REUSE')):
        top = 130 + index * 183
        draw.text((x, top), '原占位' if index == 0 else '同源弓手试装', font=font(16), fill='#23362b')
        with Image.open(root / 'frames' / f'{shot}_{mode}.png') as img:
            cropped = img.crop(board_crops[shot])
            cropped = cropped.resize((258, 210), Image.Resampling.NEAREST)
            board.paste(cropped.crop((0, 35, 258, 185)), (x, top + 28))
board.save(root / 'RESERVE_GAME_COMPARISON.png')
print(json.dumps(metrics, ensure_ascii=False))
