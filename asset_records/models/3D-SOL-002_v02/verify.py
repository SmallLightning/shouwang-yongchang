"""Verify revisions outside the headwrap stayed stable and render source-aligned boards."""
import hashlib
import json
import math
import re
import runpy
import sys
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont
import numpy as np

repo, work = map(Path, sys.argv[1:])
asset_root = repo / 'asset_records/models'
original = asset_root / '3D-SOL-002_v01'
reference = original / 'REFERENCE_DETAIL_HEAD_HAIR_DRAFT_v01.png'
def sha(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()
def read(p):
    return json.loads(p.read_bytes())
glb_tools = runpy.run_path(str(asset_root / '3D-ENM-004_v01/appearance-v14-review/fit-coat-motion.py'))
glb, acc = glb_tools['glb'], glb_tools['accessor']
def runtime(path):
    doc, buf = glb(path)
    skin = doc['skins'][0]
    joints = [doc['nodes'][i]['name'] for i in skin['joints']]
    transforms = acc(doc, buf, skin['inverseBindMatrices'])
    tracks = {}
    for clip in doc['animations']:
        track = {}
        for channel in clip['channels']:
            target = channel['target']
            sampler = clip['samplers'][channel['sampler']]
            key = doc['nodes'][target['node']]['name'], target['path']
            track[key] = [acc(doc, buf, sampler[name]) for name in ('input', 'output')]
        tracks[clip['name']] = track
    positions = acc(doc, buf, doc['meshes'][0]['primitives'][0]['attributes']['POSITION'])
    return joints, transforms, tracks, positions

old_edit, new_edit = (read(folder / 'assembly/model.bbmodel') for folder in (original, work))
module = read(work / 'modules/sol002_headwrap/2/model.bbmodel')
hair_ids = {part['uuid'] for part in module['elements']}
old_unchanged, new_unchanged = ([e for e in model['elements'] if e['uuid'] not in hair_ids]
                               for model in (old_edit, new_edit))
assert old_unchanged == new_unchanged
assert old_edit['groups'] == new_edit['groups'] and old_edit['animations'] == new_edit['animations']
old_image, new_image = (sha(folder / 'assembly/atlas.png') for folder in (original, work))
assert old_image == new_image
j0, t0, a0, p0 = runtime(original / 'assembly/character.glb')
j1, t1, a1, p1 = runtime(work / 'assembly/character.glb')
assert j0 == j1 and len(j1) == 27 and np.array_equal(t0, t1)
assert set(a0) == set(a1) and len(a1) == 7
for clip, tracks in a0.items():
    assert tracks.keys() == a1[clip].keys()
    for key, (times, samples) in tracks.items():
        new_times, new_samples = a1[clip][key]
        np.testing.assert_allclose(times, new_times, rtol=0, atol=1e-7)
        if key[1] == 'rotation':
            new_samples = new_samples * np.where((samples * new_samples).sum(axis=1, keepdims=True) >= 0, 1, -1)
        np.testing.assert_allclose(samples, new_samples, rtol=0, atol=5e-7)
assert abs(p0[:, 1].max() - p1[:, 1].max()) < .001
native_export = read(work / 'native/EXPORT.json')
assert native_export['version'] == '5.2.2'
assert native_export['source_sha256'] == sha(work / 'assembly/model.bbmodel')
assert native_export['glb_sha256'] == sha(work / 'native/character.glb')
plan = read(work / 'HEADWRAP_PLAN.json')
long_fold = next(part for part in plan['cubes'] if part['name'] == 'long slanted side fold L')
fold_drop = (long_fold['to'][2] - long_fold['from'][2]) * math.sin(math.radians(long_fold['rotation'][0]))
structure = {'joint_count': len(j1), 'clip_counts': {c: len(v) for c, v in a1.items()},
             'unchanged_non_wrap_cubes': len(old_unchanged), 'original_cubes': len(old_edit['elements']),
             'candidate_cubes': len(new_edit['elements']), 'original_vertices': len(p0), 'candidate_vertices': len(p1),
             'height_bb': [float(a[:, 1].max() * 16) for a in (p0, p1)], 'atlas_sha256': new_image,
             'native_version': native_export['version'], 'slanted_strip_angle_deg': long_fold['rotation'][0],
             'strip_centerline_drop_bb': fold_drop}
(work / 'checks/STRUCTURE.json').write_text(json.dumps(structure, indent=2) + '\n', encoding='utf-8')

def capture(folder, count):
    log = (folder / 'DORA_STDOUT.txt').read_text(encoding='utf-8')
    assert f'[ACTION] DONE {count}' in log
    frames = {}
    for tag, clip, time in re.findall(r'\[ACTION\] FRAME (\w+) (\w+) ([\d.]+) 1080x720', log):
        path = folder / 'frames' / (tag + '.png')
        assert Image.open(path).size == (1080, 720)
        frames[tag] = {'clip': clip, 'time': float(time), 'sha256': sha(path)}
    assert len(frames) == count
    for tag, frame in frames.items():
        if tag.endswith('_BASE'):
            assert frame['clip'] == frames[tag[:-4] + 'NEW']['clip'] and frame['time'] == frames[tag[:-4] + 'NEW']['time']
    return frames

near_dir, far_dir = work / 'camera', work / 'distance'
near, far = capture(near_dir, 56), capture(far_dir, 8)
native_base, native_new = (read(work / 'blockbench' / f'{label}_POSED_SHOTS.json') for label in ('BASE', 'NEW'))
assert native_base['version'] == native_new['version'] == '5.2.2'
assert native_base['shots'] == native_new['shots'] and len(native_new['shots']) == 5
assert native_base['t'] == native_new['t'] and native_base['clip'] == native_new['clip'] == 'Idle'
assert native_base['source_sha256'] == sha(original / 'assembly/model.bbmodel')
assert native_new['source_sha256'] == sha(work / 'assembly/model.bbmodel')
def frame(folder, label):
    return Image.open(folder / 'frames' / (label + '.png')).convert('RGB')
def colors(folder, label):
    return np.asarray(frame(folder, label), dtype=np.int16)

# The photographed brow band and the eyes are fixed pre/post regions taken from the same 1080x720 frame.
region = (422, 245, 662, 290)
base, new = (np.asarray(frame(near_dir, 'IDLE_FRONT_' + tag).crop(region), dtype=np.int16)
             for tag in ('BASE', 'NEW'))
skin_pixels = []
for picture in (base, new):
    r, g, b = picture.transpose(2, 0, 1)
    skin_pixels.append(int(((r > 155) & (r - g > 28) & (g - b > 12)).sum()))
eye_regions = [(441, 378, 507, 426), (574, 378, 644, 426)]
eyes_delta = [
    int(np.count_nonzero(np.any(np.asarray(frame(near_dir, 'IDLE_FRONT_BASE').crop(box))
                                != np.asarray(frame(near_dir, 'IDLE_FRONT_NEW').crop(box)), axis=2)))
    for box in eye_regions
]
distance_stats = {}
for shot in ('IDLE_FAR', 'IDLE_REAR', 'WALK_FAR', 'WALK_REAR'):
    a, b = (colors(far_dir, shot + '_' + tag) for tag in ('BASE', 'NEW'))
    delta = np.max(np.abs(a - b), axis=2)
    distance_stats[shot] = {'ge16': int((delta >= 16).sum()), 'changed': int((delta > 0).sum())}
info = {'reference_sha256': sha(reference), 'native_camera_match': True,
        'near': near, 'far': far, 'skin_region': region, 'skin_pixels': skin_pixels,
        'eye_regions': eye_regions, 'eye_changed_pixels': eyes_delta, 'distance': distance_stats}
(near_dir / 'CAMERA.json').write_text(json.dumps(info, indent=2) + '\n', encoding='utf-8')
def font(size):
    return ImageFont.truetype('C:/Windows/Fonts/msyh.ttc', size)
def text(draw, x, y, phrase, size):
    draw.text((x, y), phrase, fill='#263831', font=font(size))
def tile(board, img, crop, location, size):
    img = img.crop(crop).convert('RGB')
    img.thumbnail(size, Image.Resampling.LANCZOS)
    x, y = location
    board.paste(img, (x + (size[0] - img.width) // 2, y + (size[1] - img.height) // 2))
paper = '#f4eee4'
board = Image.new('RGB', (1360, 940), paper)
draw = ImageDraw.Draw(board)
text(draw, 16, 13, '长枪兵 · 灰布头巾斜绕与后结', 30)
text(draw, 16, 57, '第一排为团队候选头脸板，下面两排为同机位、同一待机时点的 Dora 实拍。', 17)
for idx, (view, label, crop) in enumerate((
    ('FRONT', '正面', (104, 28, 414, 375)),
    ('SIDE', '侧面一', (510, 33, 845, 375)),
    ('OTHERSIDE', '侧面二', (897, 31, 1260, 375)),
    ('REAR', '背面', (1370, 31, 1680, 375)))):
    x = 80 + idx * 315
    text(draw, x + 12, 102, label, 18)
    tile(board, Image.open(reference), crop, (x, 133), (283, 228))
    for row, variant in enumerate(('BASE', 'NEW')):
        tile(board, frame(near_dir, 'IDLE_' + view + '_' + variant), (350, 156, 735, 625),
             (x, 392 + row * 247), (283, 225))
for y, label in ((221, '设计'), (468, 'v01'), (713, 'v02')):
    text(draw, 16, y, label, 20)
text(draw, 16, 895, '斜布从前额绕到后结。两条巾尾离开后脑轮廓，侧面能看到布的下垂。', 17)
board.save(work / 'HEADWRAP_COMPARISON.png')
board = Image.new('RGB', (1180, 578), paper)
draw = ImageDraw.Draw(board)
text(draw, 16, 15, '长枪兵头巾 · 动作实拍', 28)
text(draw, 16, 55, '上排 v01，下排 v02。每列前后两版锁定同一动作时点。', 17)
for i, (shot, label) in enumerate((('TURN_THREEQ','转头'), ('WALK_REAR','行走'), ('RAISE_SIDE','抬臂'), ('IDLE_HIGH','高位待机'))):
    x = 15 + i * 290
    text(draw, x, 89, f'{label}  {near[shot + "_BASE"]["time"]:.3f} s', 18)
    for row, tag in enumerate(('BASE', 'NEW')):
        tile(board, frame(near_dir, shot + '_' + tag), (331, 127, 749, 644),
             (x, 123 + row * 216), (280, 201))
board.save(work / 'MOTION_COMPARISON.png')
print(structure)
print('front skin', skin_pixels, 'eye difference', eyes_delta, 'far difference', distance_stats)
