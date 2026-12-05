"""Compare packed Grounding translations, shoe height and non-Walk identity."""
import hashlib
import json
import runpy
import sys
from pathlib import Path

import numpy as np

repo, work = map(Path, sys.argv[1:])
assets = repo / 'asset_records/models'
base = assets / '3D-SOL-002_v04/assembly/character.glb'
source = repo / 'tasks/TEAM-ASSET-001/B/dora-preview-v01/walk-contact-v01/forward-travel-v04'
walker = runpy.run_path(str(source/'build-moving-contact.py'))
helpers = runpy.run_path(str(assets/'3D-ENM-004_v01/appearance-v14-review/fit-coat-motion.py'))
model_type = helpers['Model']
asset_paths = {'BASE': base, 'LEGS': work/'legs/assembly/character.glb',
               'FULL': work/'full/assembly/character.glb'}
donor = model_type(source/'candidates/3D-SOL-002/moving-contact.glb')
modes = {key: model_type(path) for key,path in asset_paths.items()}
joints = modes['BASE'].doc['skins'][0]['joints']
assert len(joints) == 27
layers = {'Hips', *(f'{stem}{side}' for stem in ('Thigh','Shin','Foot') for side in 'LR')}

def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()
def mesh(model):
    primitive, = model.doc['meshes'][0]['primitives']
    attrs = primitive['attributes']
    return {name: model.acc(index) for name,index in attrs.items()} | {'indices': model.acc(primitive['indices'])}
def textures(model):
    result = []
    for image in model.doc['images']:
        view = model.doc['bufferViews'][image['bufferView']]
        start = view.get('byteOffset',0)
        result.append(hashlib.sha256(model.data[start:start+view['byteLength']]).hexdigest())
    return result
def channels(model, clip):
    return {model.nodes[node]['name']: group for node,group in model.curves(clip).items()}
def same(before, after):
    assert before.keys() == after.keys()
    err = 0.
    for kind,(t0,p0) in before.items():
        t1,p1 = after[kind]
        assert len(t0) == len(t1), (kind,len(t0),len(t1))
        assert np.max(np.abs(t0-t1)) < 1e-7
        if kind=='rotation':
            p1 = np.where((p0*p1).sum(axis=1,keepdims=True) >= 0,p1,-p1)
        err = max(float(np.max(abs(p0-p1))),err)
    return err

original = modes['BASE']
points = mesh(original)
vertices = points['POSITION']
slots = points['JOINTS_0'][:,0].astype(int)
inverse = original.acc(original.doc['skins'][0]['inverseBindMatrices']).reshape(-1,4,4).transpose(0,2,1)
shoes = {}
for side in 'LR':
    name = 'Foot'+side
    slot = joints.index(original.ids[name])
    selected = vertices[slots == slot]
    assert len(selected) > 100
    shoes[name] = np.unique(np.round(np.c_[selected,np.ones(len(selected))] @ inverse[slot].T,9),axis=0)

tracks = {}
for key,m in modes.items():
    assert m.nodes == original.nodes and m.doc['skins'][0]['joints'] == joints
    assert np.array_equal(m.acc(m.doc['skins'][0]['inverseBindMatrices']),original.acc(original.doc['skins'][0]['inverseBindMatrices']))
    assert all(np.array_equal(v,mesh(m)[name]) for name,v in points.items())
    assert textures(m) == textures(original)
    old_clips = {a['name'] for a in original.doc['animations']}
    assert old_clips == {a['name'] for a in m.doc['animations']}
    for clip in old_clips - {'Walk'}:
        old, new = (channels(x,clip) for x in (original,m))
        assert old.keys()==new.keys()
        assert all(same(old[e],new[e]) < 2e-7 for e in old)
    if key != 'BASE':
        donor_channels = channels(donor,'Walk')
        own = channels(m,'Walk')
        expected_edit = layers if key=='LEGS' else set(donor_channels)
        assert set(own) == set(donor_channels)
        stay = channels(original,'Walk')
        errors = {name:same(donor_channels[name] if name in expected_edit else stay[name],curve)
                  for name,curve in own.items()}
        assert max(errors.values()) < 2e-6
        tracks[key] = {'keys': {name: len(next(iter(curve.values()))[0]) for name,curve in own.items()},
                       'max_component_error': max(errors.values())}

with (work/'ACTUAL_NATIVE.json').open('w',encoding='utf8') as stream:
    json.dump(tracks,stream,indent=2)

def height_data(model, positions, times):
    r,l = [positions[s][:,:,1].min(axis=1) for s in 'RL']
    right = (times < .5) | (times == 1)
    intended = np.where(right,r,l)
    swing = np.where(right,l,r)
    pre,post = (model.world(model.curves('Walk'),t) for t in (0., 1.))
    gap = max(float(np.max(abs(q-r))) for q,r in zip(pre,post))
    curve = model.curves('Walk')
    hip_y = [model.world(curve, t)[model.ids['Hips']][1,3] * walker['SCALE'] for t in (0, 1/60, 1-1/60, 1)]
    hips = float(abs((hip_y[1]-hip_y[0])-(hip_y[3]-hip_y[2]))*60)
    return {'minimum_sole_dora':float(np.minimum(r,l).min()),'max_intended_sole_y_dora':float(intended.max()),
            'max_swing_height_dora':float(swing.max()),'hips_sixty_hz_seam_velocity_delta':hips,
            'max_endpoint_world_matrix_delta':gap, 'foot_right':r.tolist(),'foot_left':l.tolist()}

samples = np.linspace(0,1,1919+1)
motion = {key:walker['positions'](m,shoes,m.curves('Walk'),samples) for key,m in modes.items()}
metrics = {key:height_data(m, motion[key], samples) for key,m in modes.items()}
before = motion['BASE']
for label in ('LEGS','FULL'):
    report, profile = walker['moving_stats'](before,motion[label],samples)
    metrics[label]['movement_with_same_distance'] = report
    assert metrics[label]['minimum_sole_dora'] > -.00030 and metrics[label]['max_intended_sole_y_dora'] < .00015
    assert metrics[label]['max_endpoint_world_matrix_delta'] < .00005
    # Reduce the replay table to the established 480 Hz authoring rate for the engine probe.
    coarse = np.interp(np.linspace(0,1,481),samples,profile)
    if label == 'LEGS':
        row=','.join(f'{v:.10f}' for v in coarse)
        (work/'profile.lua').write_text(
            f'return {{rate=480,distance={float(coarse[-1]):.10f},walk={{{row}}}}}\n',
            encoding='utf8')
summary = {'art_sha256':sha(base),'track_donor':sha(source/'candidates/3D-SOL-002/moving-contact.glb'),
           'runtime_files':{key:sha(path) for key,path in asset_paths.items()},'confirmed_same_mesh_atlas_bind':True,
           'sample_rate':1919,'metrics':metrics}
(work/'FOOT_CONTACT.json').write_text(json.dumps(summary,indent=1)+'\n',encoding='utf8')
for key,m in metrics.items():
    print(key,{k:v for k,v in m.items() if not k.startswith('foot_')})
