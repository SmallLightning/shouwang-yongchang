"""Check the packed sleeve asset and render frame-aligned comparisons."""
import hashlib
import json
import re
import runpy
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFont

repo, work = map(Path, sys.argv[1:])
assets = repo / 'asset_records/models'
base = assets / '3D-SOL-002_v02'
ref = assets / '3D-SOL-002_v01/REFERENCE_DETAIL_CLOTH_CAPE_DRAFT_v01.png'
def sha(file):
    return hashlib.sha256(file.read_bytes()).hexdigest()
def read(file):
    return json.loads(file.read_bytes())
start = read(base / 'assembly/model.bbmodel')
end = read(work / 'assembly/model.bbmodel')
plan = read(work / 'SLEEVE_PLAN.json')
sleeve_ids = {part['uuid'] for part in plan['parts']}
same = [[e for e in model['elements'] if e['uuid'] not in sleeve_ids] for model in (start, end)]
assert same[0] == same[1]
assert start['animations'] == end['animations'] and start['groups'] == end['groups']
assert sha(base / 'assembly/atlas.png') == sha(work / 'assembly/atlas.png')

glb_tools = runpy.run_path(str(assets / '3D-ENM-004_v01/appearance-v14-review/fit-coat-motion.py'))
def inspect(path):
    glb, acc = glb_tools['glb'], glb_tools['accessor']
    doc, binary = glb(path)
    skin = doc['skins'][0]
    joint_names = [doc['nodes'][j]['name'] for j in skin['joints']]
    binds = acc(doc, binary, skin['inverseBindMatrices'])
    assert len(doc['images']) == len(doc['skins']) == len(doc['meshes']) == 1
    primitive = doc['meshes'][0]['primitives'][0]
    vertices = acc(doc, binary, primitive['attributes']['POSITION'])
    animations = {}
    for clip in doc['animations']:
        channels = {}
        for c in clip['channels']:
            target = c['target']
            sampler = clip['samplers'][c['sampler']]
            channels[(doc['nodes'][target['node']]['name'], target['path'])] = [
                acc(doc, binary, sampler[key]) for key in ('input', 'output')]
        animations[clip['name']] = channels
    return joint_names, binds, animations, len(vertices)

old_names, old_bind, old_actions, old_vertices = inspect(base / 'assembly/character.glb')
new_names, new_bind, new_actions, new_vertices = inspect(work / 'assembly/character.glb')
assert old_names == new_names and len(new_names) == 27 and np.array_equal(old_bind, new_bind)
assert set(old_actions) == set(new_actions) and len(new_actions) == 7
for name, action in old_actions.items():
    assert action.keys() == new_actions[name].keys()
    for channel, (time, value) in action.items():
        t, v = new_actions[name][channel]
        np.testing.assert_allclose(time, t, rtol=0, atol=1e-7)
        if channel[1] == 'rotation':
            v = np.where((value * v).sum(1, keepdims=True) >= 0, v, -v)
        np.testing.assert_allclose(value, v, rtol=0, atol=5e-7)
export = read(work / 'native/EXPORT.json')
assert export['version'] == '5.2.2'
assert export['source_sha256'] == sha(work / 'assembly/model.bbmodel')
assert export['glb_sha256'] == sha(work / 'native/character.glb')
structure = {'bones': 27, 'clips': sorted(new_actions), 'unchanged_nonsleeve_cubes': len(same[0]),
             'changed_or_added_sleeve_cubes': len(sleeve_ids),
             'cubes': [len(start['elements']), len(end['elements'])], 'vertices': [old_vertices, new_vertices],
             'atlas': sha(work / 'assembly/atlas.png'), 'native': export}
(work / 'checks/STRUCTURE.json').write_text(json.dumps(structure, indent=2) + '\n', encoding='utf-8')

old_contacts, new_contacts = (read(work / 'checks' / f'{name}.json') for name in ('BASELINE', 'CANDIDATE'))
assert old_contacts['packed_sha256'] == sha(base / 'assembly/character.glb')
assert new_contacts['packed_sha256'] == sha(work / 'assembly/character.glb')
assert new_contacts['sample_count'] == old_contacts['sample_count'] == 481
assert set(new_contacts['actions']) == set(new_actions)
restricted = {'body', 'own_wrist', 'own_hand', 'opposite_arm'}
def indices(ranges):
    return {i for low, high in ranges for i in range(low, high + 1)}
contact_summary = {}
for pose, new_pose in new_contacts['actions'].items():
    old_pose = old_contacts['actions'][pose]
    external = lambda checks: {name: pair for name, pair in checks.items()
                               if pair['category'] in restricted and pair['volume_overlap']}
    old, new = external(old_pose), external(new_pose)
    assert new.keys() <= old.keys()
    for name, record in new.items():
        assert indices(record['volume_overlap']) <= indices(old[name]['volume_overlap'])
        assert record['max_penetration_BB'] <= old[name]['max_penetration_BB'] + .0001
    join_stats = {}
    for side in 'LR':
        sample_sets = []
        for contacts in (old_pose, new_pose):
            touches = set()
            for name, relation in contacts.items():
                if relation['category'] == 'elbow_seam' and f'UpperArm{side}/' in name:
                    touches |= indices(relation['contact'])
            sample_sets.append(len(touches))
        join_stats[side] = sample_sets
        assert sample_sets[1] == 481
    contact_summary[pose] = {'connected_before_and_after': join_stats,
                             'external_pairs_before': len(old), 'external_pairs_after': len(new),
                             'remaining_external_pairs': new}
assert len(new_contacts['actions']) == 7
summary = {'sleeve_pairs': new_contacts['checked_pairs_per_sample'], 'samples_each': 481,
           'new_external_pair_or_phase': 0, 'actions': contact_summary}
(work / 'checks/SUMMARY.json').write_text(json.dumps(summary, indent=2) + '\n', encoding='utf-8')

def capture(dir_name, expected):
    folder = work / dir_name
    log = (folder / 'DORA_STDOUT.txt').read_text(encoding='utf-8')
    assert f'[ACTION] DONE {expected}' in log
    inputs = read(folder / 'ACTION_INPUTS.json')
    assert inputs['BASE']['sha256'] == sha(base / 'assembly/character.glb')
    assert inputs['NEW']['sha256'] == sha(work / 'assembly/character.glb')
    frames = {}
    for label, action, seconds in re.findall(r'\[ACTION\] FRAME (\w+) (\w+) ([\d.]+) 1080x720', log):
        p = folder / 'frames' / (label + '.png')
        assert Image.open(p).size == (1080, 720)
        frames[label] = {'action': action, 'seconds': float(seconds), 'sha256': sha(p)}
    assert len(frames) == expected
    assert all((frames[key]['action'], frames[key]['seconds'])
               == (frames[key[:-4] + 'NEW']['action'], frames[key[:-4] + 'NEW']['seconds'])
               for key in frames if key.endswith('_BASE'))
    return frames

def frame(dir_name, label):
    return Image.open(work / dir_name / 'frames' / (label + '.png')).convert('RGB')
near, far = capture('camera', 60), capture('distance', 8)
native = {tag: read(work / 'blockbench' / f'{tag}_POSED_SHOTS.json') for tag in ('BASE', 'NEW')}
assert native['BASE']['shots'] == native['NEW']['shots'] and len(native['BASE']['shots']) == 5
for tag, location in (('BASE', base), ('NEW', work)):
    assert native[tag]['source_sha256'] == sha(location / 'assembly/model.bbmodel')
    assert native[tag]['version'] == '5.2.2' and native[tag]['clip'] == 'Idle'
    assert native[tag]['t'] == native['BASE']['t']
distances = {}
for name in ('IDLE_FAR', 'IDLE_REAR', 'WALK_FAR', 'WALK_REAR'):
    before, after = [np.asarray(frame('distance', name + '_' + kind), dtype=int) for kind in ('BASE', 'NEW')]
    delta = np.abs(before - after).max(2)
    distances[name] = {'pixels_at_least_16': int((delta >= 16).sum()), 'any_difference': int((delta != 0).sum())}
info = {'reference_sha256': sha(ref), 'camera_matches': True, 'near_frames': near,
        'far_frames': far, 'distance': distances}
(work / 'camera/FRAMES.json').write_text(json.dumps(info, indent=2) + '\n', encoding='utf-8')

def write(draw, x, y, line, size):
    draw.text((x, y), line, fill='#26382f', font=ImageFont.truetype('C:/Windows/Fonts/msyh.ttc', size))
def tile(canvas, src, crop, x, y, width, height):
    picture = src.crop(crop).convert('RGB')
    picture.thumbnail((width, height), Image.Resampling.LANCZOS)
    canvas.paste(picture, (x + (width - picture.width) // 2, y + (height - picture.height) // 2))
board = Image.new('RGB', (1340, 884), '#f4eee4')
draw = ImageDraw.Draw(board)
write(draw, 20, 18, '长枪兵 · 深靛外袖与麻布翻口', 31)
write(draw, 20, 63, '上排取候选衣装图，下面两排为同机位、同待机时点的 Dora 实拍。', 17)
reference = Image.open(ref)
for i, (view, angle, rectangle) in enumerate((
    ('FRONT', '正面', (77, 137, 287, 299)),
    ('THREEQ', '斜侧', (1027, 139, 1216, 302)),
    ('SIDE', '侧面', (347, 130, 479, 302)),
    ('REAR', '背面', (799, 134, 1011, 298)))):
    x = 78 + i * 310
    write(draw, x, 109, angle, 18)
    tile(board, reference, rectangle, x, 135, 285, 195)
    for row, mode in enumerate(('BASE', 'NEW')):
        image = frame('camera', 'IDLE_' + view + '_' + mode)
        tile(board, image, (242, 147, 820, 615), x, 358 + row * 240, 285, 218)
for y, title in ((222, '设计'), (455, 'v02'), (699, 'v03')):
    write(draw, 18, y, title, 19)
write(draw, 20, 842, '深靛卷边与下方浅麻翻口已分层。袖口仍偏方直，正式游戏中的连续穿插与辨识待验。', 17)
board.save(work / 'SLEEVES_COMPARISON.png')

board = Image.new('RGB', (1250, 628), '#f4eee4')
draw = ImageDraw.Draw(board)
write(draw, 18, 18, '袖口动作同帧对照', 27)
write(draw, 18, 54, '上排 v02，下排 v03。短袖随上臂，浅麻袖口随前臂。', 17)
for idx, (key, title) in enumerate((('WALK_THREEQ', '行走'), ('RAISE_FRONT', '抬臂'), ('CROSS_THREEQ', '交臂'), ('BEND_FRONT', '深屈膝'))):
    x = 14 + idx * 308
    write(draw, x, 90, f'{title}  {near[key + "_BASE"]["seconds"]:.3f} s', 18)
    for row, mode in enumerate(('BASE', 'NEW')):
        tile(board, frame('camera', key + '_' + mode), (248, 90, 884, 626), x, 123 + row * 245, 293, 227)
board.save(work / 'SLEEVE_MOTION_COMPARISON.png')
print('joints, clips, shapes:', len(new_names), len(new_actions), structure['cubes'])
print('sleeve pairs:', summary['sleeve_pairs'], 'pose counts:', {k: (v['external_pairs_before'], v['external_pairs_after']) for k,v in contact_summary.items()})
print('distance:', distances)
