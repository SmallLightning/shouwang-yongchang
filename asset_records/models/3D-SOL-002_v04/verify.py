"""Validate the isolated leg/shoe rebuild and its original image evidence."""
import hashlib
import json
import re
import runpy
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFont

repo, work = map(Path, sys.argv[1:])
models = repo / 'asset_records/models'
base = models / '3D-SOL-002_v03'
art = models / '3D-SOL-002_v01'
clothes = art / 'REFERENCE_DETAIL_CLOTH_CAPE_DRAFT_v01.png'
accessories = art / 'REFERENCE_DETAIL_ACCESSORIES_DRAFT_v01.png'
def sha(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()
def read(p):
    return json.loads(p.read_bytes())

old = read(base / 'assembly/model.bbmodel')
new = read(work / 'assembly/model.bbmodel')
plan = read(work / 'LEGS_PLAN.json')
ids = {p['uuid'] for group in plan['modules'].values() for p in group['cubes']}
unchanged = [[e for e in model['elements'] if e['uuid'] not in ids] for model in (old, new)]
assert unchanged[0] == unchanged[1] and old['groups'] == new['groups']
assert old['animations'] == new['animations']
assert sha(base / 'assembly/atlas.png') == sha(work / 'assembly/atlas.png')

helper = runpy.run_path(str(models / '3D-ENM-004_v01/appearance-v14-review/fit-coat-motion.py'))
def shape(path):
    doc, buf = helper['glb'](path)
    acc = helper['accessor']
    skin = doc['skins'][0]
    names = [doc['nodes'][j]['name'] for j in skin['joints']]
    binds = acc(doc, buf, skin['inverseBindMatrices'])
    prim = doc['meshes'][0]['primitives'][0]
    data = {key: acc(doc, buf, prim['attributes'][key]) for key in ('POSITION', 'JOINTS_0')}
    vertices = data['POSITION']
    joints = data['JOINTS_0'][:, 0].astype(int)
    thigh = vertices[np.isin(joints,[names.index('ThighL'), names.index('ThighR')])]
    trousers_span = float((thigh[:, 0].max() - thigh[:, 0].min()) * 16)
    tracks = {}
    for animation in doc['animations']:
        clip = {}
        for channel in animation['channels']:
            target = channel['target']
            sampler = animation['samplers'][channel['sampler']]
            clip[(doc['nodes'][target['node']]['name'], target['path'])] = [
                acc(doc, buf, sampler[field]) for field in ('input', 'output')]
        tracks[animation['name']] = clip
    return names, binds, tracks, trousers_span, len(vertices)
a, b = (shape(location / 'assembly/character.glb') for location in (base, work))
assert a[0] == b[0] and len(b[0]) == 27 and np.array_equal(a[1], b[1])
assert a[2].keys() == b[2].keys() and len(b[2]) == 7
for clip, tracks in a[2].items():
    assert tracks.keys() == b[2][clip].keys()
    for channel, (time, value) in tracks.items():
        t, v = b[2][clip][channel]
        np.testing.assert_allclose(time, t, rtol=0, atol=1e-7)
        if channel[1] == 'rotation':
            v = v * np.where((value * v).sum(axis=1, keepdims=True) >= 0, 1, -1)
        np.testing.assert_allclose(value, v, rtol=0, atol=5e-7)
proof = read(work / 'native/EXPORT.json')
assert proof['version'] == '5.2.2'
assert proof['source_sha256'] == sha(work / 'assembly/model.bbmodel')
assert proof['glb_sha256'] == sha(work / 'native/character.glb')
structure = {'joints': len(b[0]), 'cubes': [len(old['elements']), len(new['elements'])], 'vertices': [a[4], b[4]],
             'thigh_mesh_span_bb': [a[3], b[3]], 'other_cubes_identical': len(unchanged[1]), 'atlas': sha(work/'assembly/atlas.png'),
             'clips': list(b[2]), 'source': proof['source_sha256'], 'runtime': sha(work/'assembly/character.glb')}
(work/'checks/STRUCTURE.json').write_text(json.dumps(structure, indent=2) + '\n', encoding='utf-8')

baseline, candidate = [read(work/'checks'/f'{n}.json') for n in ('BASELINE','CANDIDATE')]
assert baseline['packed_sha256'] == sha(base/'assembly/character.glb') and candidate['packed_sha256'] == structure['runtime']
assert baseline['sample_count'] == candidate['sample_count'] == 481
assert set(candidate['actions']) == set(b[2])
links = {'same_bone_attachment', 'same_shin_boot', 'same_knee_layers'}
def hits(pair):
    return {i for low, high in pair.get('volume_overlap', []) for i in range(low, high + 1)}
def touched(contacts, category, side):
    return set().union(*(hits(pair) for name, pair in contacts.items()
                         if pair['category'] == category and (f'Thigh{side}/' in name or f'Foot{side}/' in name)))
actions = {}
for name, new_pairs in candidate['actions'].items():
    old_pairs = baseline['actions'][name]
    old_outside = {key: pair for key,pair in old_pairs.items() if pair['category'] not in links and hits(pair)}
    new_outside = {key: pair for key,pair in new_pairs.items() if pair['category'] not in links and hits(pair)}
    assert new_outside.keys() <= old_outside.keys()
    for subject, check in new_outside.items():
        before = old_outside[subject]
        assert hits(check) <= hits(before) and check['max_penetration_BB'] <= before['max_penetration_BB'] + .0001
    joins = {}
    for side in 'LR':
        joins[side] = {}
        for category in ('same_shin_boot', 'same_knee_layers'):
            joins[side][category] = [len(touched(pairs, category, side)) for pairs in (old_pairs, new_pairs)]
            assert joins[side][category][1] >= joins[side][category][0]
    actions[name] = {'external_before': len(old_outside), 'external_after': len(new_outside), 'seam_samples_before_after': joins}
shoe_links = read(work/'checks/SHOE_JOINS.json')
assert shoe_links['packed_sha256'] == structure['runtime']
assert all(len(s['pieces']) == 13 and not s['not_reachable_from_sole'] for s in shoe_links['feet'].values())
support = read(work/'checks/SHOE_SUPPORT.json')
assert support['before']['sha256'] == baseline['packed_sha256'] and support['after']['sha256'] == structure['runtime']
assert all(row['worse_samples_gt_0_001_bb'] == 0 for row in support['lowest_foot_comparison'].values())
# The new five support patches tile along Z without overlap on each foot.
for side in 'LR':
    soles = sorted((p for p in plan['modules']['sol002_shoes']['cubes']
                    if p['name'].endswith(side) and (p['name'].startswith('sole ') or p['name'].startswith('grey sole '))),
                   key=lambda p: p['from'][2])
    assert len(soles) == 5 and all(e['from'][1] == 0 for e in soles)
    assert all(x['to'][2] == y['from'][2] for x, y in zip(soles, soles[1:]))
summary = {'samples_each': candidate['sample_count'], 'candidate_pair_count': candidate['checked_pairs_per_sample'],
           'external_regressions': 0, 'actions': actions,
           'ground_at_idle': {side:[support[tag]['ground_at_idle_0_28'][side]['support_bb2']
                                    for tag in ('before','after')] for side in 'LR'}}
(work/'checks/SUMMARY.json').write_text(json.dumps(summary, indent=2) + '\n', encoding='utf-8')

def series(folder, count):
    root = work / folder
    manifest = read(root / 'ACTION_INPUTS.json')
    assert manifest['BASE']['sha256'] == baseline['packed_sha256'] and manifest['NEW']['sha256'] == structure['runtime']
    log = (root/'DORA_STDOUT.txt').read_text(encoding='utf-8')
    assert f'[ACTION] DONE {count}' in log
    gathered = {}
    for key, clip, time in re.findall(r'\[ACTION\] FRAME (\w+) (\w+) ([\d.]+) 1080x720', log):
        file = root/'frames'/(key+'.png')
        assert Image.open(file).size == (1080, 720)
        gathered[key] = {'pose': clip, 'time': float(time), 'sha256': sha(file)}
    assert len(gathered) == count
    for key, item in gathered.items():
        if key.endswith('_BASE'):
            pair = gathered[key[:-4] + 'NEW']
            assert item['pose'] == pair['pose'] and item['time'] == pair['time']
    return gathered
near, far = series('camera', 60), series('distance', 8)
previous, changed = (read(work/'blockbench'/f'{v}_POSED_SHOTS.json') for v in ('BASE','NEW'))
assert previous['shots'] == changed['shots'] and len(changed['shots']) == 5
assert previous['t'] == changed['t'] and previous['clip'] == changed['clip'] == 'Idle'
assert previous['source_sha256'] == sha(base/'assembly/model.bbmodel')
assert changed['source_sha256'] == proof['source_sha256']
def pic(folder, name):
    return Image.open(work / folder / 'frames' / (name+'.png')).convert('RGB')
distance = {}
for name in ('IDLE_FAR','IDLE_REAR','WALK_FAR','WALK_REAR'):
    x,y = [np.asarray(pic('distance', name+'_'+label), dtype=np.int16) for label in ('BASE','NEW')]
    difference = np.abs(x-y).max(2)
    distance[name] = {'pixels_gte_16': int((difference >= 16).sum()), 'changed': int((difference != 0).sum())}
manifest = {'clothing_reference': sha(clothes), 'footwear_reference': sha(accessories),
            'near': near, 'far': far, 'distance': distance, 'native_angles_equal': True}
(work/'camera/FRAMES.json').write_text(json.dumps(manifest,indent=2)+'\n',encoding='utf-8')

def caption(draw, x, y, words, size):
    draw.text((x,y), words, fill='#243731', font=ImageFont.truetype('C:/Windows/Fonts/msyh.ttc',size))
def panel(sheet, source, box, x, y, wide, high):
    picture = source.crop(box).convert('RGB')
    picture.thumbnail((wide, high),Image.Resampling.LANCZOS)
    sheet.paste(picture,(x+(wide-picture.width)//2,y+(high-picture.height)//2))
theme='#f4eee4'
board=Image.new('RGB',(1320,917),theme)
ink=ImageDraw.Draw(board)
caption(ink,16,15,'长枪兵 · 扎脚裤、绑腿与鞋底',31)
caption(ink,16,60,'第一排为候选衣装和配饰图，下两排为同机位、同待机时点的 Dora 实拍。',17)
for index, (name, title, source, crop) in enumerate((
    ('FRONT','正面',accessories,(104,299,246,495)),
    ('THREEQ','斜侧',clothes,(1069,282,1218,475)),
    ('SIDE','侧面',accessories,(342,302,474,495)),
    ('REAR','背面',accessories,(579,303,740,497)))):
    x=76+index*305
    caption(ink,x,125,title,18)
    panel(board,Image.open(source),crop,x,155,283,213)
    for row, revision in enumerate(('BASE','NEW')):
        panel(board,pic('camera','IDLE_'+name+'_'+revision),(325,108,765,685),x,385+row*248,283,226)
for y, title in ((254,'设计'),(492,'v03'),(742,'v04')):
    caption(ink,14,y,title,18)
caption(ink,16,874,'裤腿在束口上方加宽。鞋底保留浅缘，并在趾端和后跟形成收阶。',17)
board.save(work/'LEGS_COMPARISON.png')
board=Image.new('RGB',(1260,639),theme)
ink=ImageDraw.Draw(board)
caption(ink,16,17,'扎脚裤与鞋 · 实机动作对照',28)
caption(ink,16,58,'上排 v03，下排 v04。每列版本间播放时间相同。',17)
for i,(shot,label) in enumerate((('WALK_SIDE','步行侧面'),('WALK_THREEQ','步行斜侧'),('KNEEL_SIDE','单膝屈曲'),('BEND_SIDE','深屈膝'))):
    x=16+i*310
    caption(ink,x,94,f'{label}  {near[shot+"_BASE"]["time"]:.3f}s',18)
    for row, revision in enumerate(('BASE','NEW')):
        panel(board,pic('camera',shot+'_'+revision),(235,70,880,697),x,126+row*244,292,231)
board.save(work/'LEGS_MOTION_COMPARISON.png')
print(structure)
print(summary)
print(distance)
