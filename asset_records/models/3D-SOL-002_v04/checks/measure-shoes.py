"""Measure the packed footwear on the preserved animation tracks."""
from pathlib import Path
import hashlib
import json
import runpy
import sys

import numpy as np

repo, output = map(Path, sys.argv[1:])
models = repo / 'asset_records/models'
helpers = runpy.run_path(str(models / '3D-ENM-004_v01/appearance-v14-review/fit-coat-motion.py'))
model_type = helpers['Model']
read_glb = helpers['glb']

def parts(path):
    model = object.__new__(model_type)
    model.doc, model.data = read_glb(path)
    model.nodes = model.doc['nodes']
    model.ids = {node['name']: idx for idx, node in enumerate(model.nodes)}
    model.parents = {i: j for j, n in enumerate(model.nodes) for i in n.get('children', [])}
    skin = model.doc['skins'][0]
    bones = skin['joints']
    bind = model.acc(skin['inverseBindMatrices']).reshape(-1, 4, 4).transpose(0, 2, 1)
    shell, = model.doc['meshes'][0]['primitives']
    points = model.acc(shell['attributes']['POSITION'])
    indices = model.acc(shell['indices']).astype(int).reshape(-1, 3)
    j = model.acc(shell['attributes']['JOINTS_0'])[:, 0].astype(int)
    weights = model.acc(shell['attributes']['WEIGHTS_0'])
    assert np.all(weights[:, 0] == 1) and np.all(weights[:, 1:] == 0)
    foot = {}
    for side in ('L', 'R'):
        slot = bones.index(model.ids['Foot' + side])
        mask = j == slot
        assert np.any(mask)
        p = np.column_stack((points, np.ones(len(points))))
        foot[side] = {
            'bone': bones[slot],
            'vertices': p[mask] @ bind[slot].T,
            'triangles': p[indices[np.all(mask[indices], axis=1)]] @ bind[slot].T,
        }
    return model, foot

def state(model, foot, curve, when):
    world = model.world(curve, when)
    return {side: meta['vertices'] @ world[meta['bone']].T for side, meta in foot.items()}

def solve(path):
    model, foot = parts(path)
    records = {}
    ground = {}
    for animation in model.doc['animations']:
        key = animation['name']
        curve = model.curves(key)
        length = max(model.acc(s['input'])[-1, 0] for s in animation['samplers'])
        times = np.linspace(0, length, 481)
        rows = np.array([[points[:, 1].min() * 16 for points in state(model, foot, curve, float(t)).values()]
                         for t in times])
        records[key] = {'duration_s': float(length), 'foot_minimum_coordinates_bb': rows.tolist()}
        if key == 'Idle':
            world = model.world(curve, .28)
            for side, meta in foot.items():
                tri = (meta['triangles'] @ world[meta['bone']].T)[:, :, :3] * 16
                mask = np.all(abs(tri[:, :, 1]) < 1e-5, axis=1)
                chosen = tri[mask][:, :, [0, 2]]
                assert len(chosen)
                vectors = chosen[:, 1:] - chosen[:, :1]
                areas = abs(vectors[:, 0, 0] * vectors[:, 1, 1] - vectors[:, 0, 1] * vectors[:, 1, 0]) * .5
                bottom = chosen[areas > 1e-7]
                ground[side] = {'support_bb2': float(areas.sum()), 'triangle_count': len(bottom),
                                'xz_bb': [bottom.min(axis=(0, 1)).tolist(), bottom.max(axis=(0, 1)).tolist()]}
    sha = hashlib.sha256(path.read_bytes()).hexdigest()
    return {'sha256': sha, 'ground_at_idle_0_28': ground, 'poses': records}

before = solve(models / '3D-SOL-002_v03/assembly/character.glb')
after = solve(output / 'assembly/character.glb')
assert set(before['poses']) == set(after['poses']) and len(before['poses']) == 7
comparisons = {}
for name in before['poses']:
    a, b = (res['poses'][name] for res in (before, after))
    assert a['duration_s'] == b['duration_s']
    a, b = (np.array(res['foot_minimum_coordinates_bb']) for res in (a, b))
    before_min, after_min = a.min(1), b.min(1)
    delta = after_min - before_min
    comparisons[name] = {
        'old_lowest_foot_bb': float(before_min.min()),
        'new_lowest_foot_bb': float(after_min.min()),
        'smallest_new_minus_old_lowest_bb': float(delta.min()),
        'largest_new_minus_old_lowest_bb': float(delta.max()),
        'worse_samples_gt_0_001_bb': int((delta < -.001).sum()),
    }
result = {'before': before, 'after': after, 'lowest_foot_comparison': comparisons}
(output / 'checks/SHOE_SUPPORT.json').write_text(json.dumps(result, indent=1) + '\n', encoding='utf-8')
print('Idle flat support', before['ground_at_idle_0_28'], after['ground_at_idle_0_28'])
print('Minimum floor differences', comparisons)
