"""Audit the chosen fixed-thigh editor source, native export, and both live travel captures."""
from pathlib import Path
import hashlib
import json
import re
import runpy
import sys

import numpy as np
from PIL import Image, ImageDraw, ImageFont

repo, root = map(Path,sys.argv[1:])
assets = repo/'asset_records/models'
base = assets/'3D-SOL-002_v04'
chosen = root/'fixed-thigh'
kit = repo/'tasks/TEAM-ASSET-001/B/dora-preview-v01/walk-contact-v01/forward-travel-v04'
reader = runpy.run_path(str(assets/'3D-ENM-004_v01/appearance-v14-review/fit-coat-motion.py'))
Model = reader['Model']
replay = runpy.run_path(str(kit/'verify-forward-travel.py'))['native_replay']
shoe_vertices = runpy.run_path(str(assets/'3D-ENM-004_v01/locomotion-v32-review/build-profile.py'))['shoe_vertices']
def sha(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()
def data(p):
    return json.loads(p.read_bytes())

before = Model(base/'assembly/character.glb')
after = Model(chosen/'assembly/character.glb')
assert before.nodes==after.nodes
assert before.doc['skins']==after.doc['skins']
def mesh_arrays(model):
    raw = model.doc['meshes'][0]['primitives'][0]
    return {name:model.acc(ref) for name,ref in raw['attributes'].items()} | {
        'indices':model.acc(raw['indices']),
        'bind':model.acc(model.doc['skins'][0]['inverseBindMatrices']),
    }
assert all(np.array_equal(geometry,mesh_arrays(after)[k]) for k,geometry in mesh_arrays(before).items())
assert sha(base/'assembly/atlas.png')==sha(chosen/'assembly/atlas.png')
clip_names = {a['name'] for a in before.doc['animations']}
assert clip_names == {a['name'] for a in after.doc['animations']} and len(clip_names)==7
expected = {'Hips','ShinL','FootL','ShinR','FootR'}
for clip in clip_names:
    old_clips = before.curves(clip)
    new_clips = after.curves(clip)
    if clip != 'Walk':
        assert old_clips.keys()==new_clips.keys()
    for idx, channels in old_clips.items():
        if clip=='Walk' and before.nodes[idx]['name'] in expected:
            continue
        assert set(channels)==set(new_clips[idx])
        for kind,(t0,v0) in channels.items():
            t1,v1 = new_clips[idx][kind]
            assert np.array_equal(t0,t1)
            np.testing.assert_allclose(v0,v1,rtol=0,atol=1e-7)
original_edit = data(base/'assembly/model.bbmodel')
chosen_edit = data(chosen/'assembly/model.bbmodel')
def walk(m):
    return next(c for c in m['animations'] if c['name']=='Walk')
walk_edit = walk(chosen_edit)
native = data(chosen/'native/EXPORT.json')
assert native['source_sha256'] == sha(chosen/'assembly/model.bbmodel')
assert native['glb_sha256'] == sha(chosen/'native/character.glb')
scores = {}
for uid,animator in list(walk_edit['animators'].items()):
    name=animator['name']
    if name not in expected:
        continue
    keys=animator['keyframes']
    time = np.array([key['time'] for key in keys])
    points = np.array([[float(key['data_points'][0][axis]) for axis in 'xyz'] for key in keys])
    joint=after.ids[name]
    kind, = after.curves('Walk')[joint]
    a,c=after.curves('Walk')[joint][kind]
    assert len(a)==len(time)==481
    assert float(np.max(abs(time-a)))<1e-7
    if kind=='rotation':
        assert np.all(points[:,1:]==0)
        angles=np.deg2rad(points[:,0])/2
        values=np.c_[np.sin(angles),np.zeros((len(angles),2)),np.cos(angles)]
        c=np.where((c*values).sum(axis=1,keepdims=True)>=0,c,-c)
    else:
        values=points/16+after.nodes[joint]['translation']
    scores[name]=float(abs(values-c).max())
    if uid in walk(original_edit)['animators']:
        walk_edit['animators'][uid]=walk(original_edit)['animators'][uid]
    else:
        del walk_edit['animators'][uid]
assert set(scores)==expected and max(scores.values())<2e-6
assert chosen_edit==original_edit

baseline_contact = data(base/'checks/CANDIDATE.json')['actions']['Walk']
new_contact = data(chosen/'WALK_CONTACTS.json')
assert new_contact['packed_sha256']==sha(chosen/'assembly/character.glb')
internal={'same_bone_attachment','same_knee_layers','same_shin_boot'}
def external(choice):
    return {k:v for k,v in choice.items() if v['category'] not in internal and v['volume_overlap']}
old_pairs = external(baseline_contact)
new_pairs = external(new_contact['actions']['Walk'])
assert old_pairs.keys()==new_pairs.keys() and len(old_pairs)==52
for name,pair in old_pairs.items():
    comparison=new_pairs[name]
    assert pair['volume_overlap']==comparison['volume_overlap']
    assert abs(pair['max_penetration_BB']-comparison['max_penetration_BB'])<.0001
def joined_count(contact, category, side):
    return len({i for name,item in contact.items()
                if item['category']==category and (f'Thigh{side}/' in name or f'Foot{side}/' in name)
                for first,last in item['volume_overlap'] for i in range(first,last+1)})

seams = {category: {side: [joined_count(pose, category, side)
                          for pose in (baseline_contact, new_contact['actions']['Walk'])]
                   for side in 'LR'} for category in ('same_knee_layers','same_shin_boot')}
assert all(values==[481,481] for group in seams.values() for values in group.values())
def live(group, revision):
    log = (group/'DORA_STDOUT.txt').read_text(encoding='utf-8')
    assert '[WALKFIT] BOOT 1.10.2.17' in log
    assert re.search(r'\[WALKFIT\] DONE \d+ 27',log)
    hashes=data(group/'DORA_INPUTS.json')
    assert hashes['BASE.glb']==sha(base/'assembly/character.glb')
    assert hashes['POSE.glb']==hashes['SYNC.glb']==sha(revision)
    assert hashes['profile.lua']==sha(group/'profile.lua')
    paths={mode:[] for mode in ('BASE','POSE','SYNC')}
    for ix,key,t,z in re.findall(r'\[WALKFIT\] PATH (\d+) (\w+) ([\d.]+) ([\d.]+)',log):
        paths[key].append({'index':int(ix),'elapsed':float(t),'z':float(z)})
    assert all(len(p)==len(paths['BASE']) for p in paths.values()) and len(paths['BASE'])>60
    assert all(a['index']==b['index']==c['index'] and a['elapsed']==b['elapsed']==c['elapsed']
               for a,b,c in zip(*paths.values()))
    frames = {}
    for tag,when,size_x,size_y,index in re.findall(r'\[WALKFIT\] FRAME (\w+) ([\d.]+) (\d+)x(\d+) (\d+)',log):
        filename=group/'frames'/(tag+'.png')
        assert Image.open(filename).size==(int(size_x),int(size_y))==(1152,648)
        frames[tag]={'time':float(when),'index':int(index),'sha256':sha(filename)}
    assert len(frames)==27 and all(frames[k]['time']==frames[k[:-4]+'POSE']['time']==frames[k[:-4]+'SYNC']['time']
                                   for k in frames if k.endswith('BASE'))
    causes={'BASE':before,'POSE':Model(revision),'SYNC':Model(revision)}
    analysis={key:replay(causes[key],shoe_vertices(causes[key]),rows) for key,rows in paths.items()}
    return {'paths':paths,'frames':frames,'replay':analysis}
original_transfer = live(root,root/'legs/assembly/character.glb')
best = live(chosen,chosen/'assembly/character.glb')
numbers = {'source':sha(chosen/'assembly/model.bbmodel'),'export':sha(chosen/'native/character.glb'),
           'packed':sha(chosen/'assembly/character.glb'),'verified_curves':scores,'unchanged_external_pairs':52,'seam_samples':seams,
           'best':best,'direct_transfer':original_transfer}
(root/'LIVE_RESULTS.json').write_text(json.dumps(numbers,ensure_ascii=False,indent=1)+'\n',encoding='utf-8')
paper='#f4eee4'
board=Image.new('RGB',(1240,890),paper)
pen=ImageDraw.Draw(board)
def title(x,y,phrase,size):
    pen.text((x,y),phrase,fill='#233830',font=ImageFont.truetype('C:/Windows/Fonts/msyh.ttc',size))
title(18,12,'长枪兵 · 新鞋的移步与换脚',30)
title(18,57,'同一套裤鞋与相机。后两列使用保留原大腿旋转的接地候选。',17)
for j, label in enumerate(('原动作 · 等速','接地动作 · 等速','接地动作 · 随步态')):
    title(18+j*409,99,label,20)
for i,(moment, label) in enumerate((('BEFORE_HALF','半步换脚前'),('AFTER_HALF','半步换脚后'),('BEFORE_LOOP','循环接缝前'),('AFTER_LOOP','循环接缝后'))):
    t=best['frames'][moment+'_BASE']['time']
    y=136+i*180
    title(18,y,f'{label}  {t:.3f}s',16)
    for j,mode in enumerate(('BASE','POSE','SYNC')):
        img=Image.open(chosen/'frames'/(moment+'_'+mode+'.png')).convert('RGB')
        img=img.crop((250,205,945,550))
        img.thumbnail((389,143),Image.Resampling.LANCZOS)
        board.paste(img,(18+j*409+(389-img.width)//2,y+25))
title(18,858,'同一行冻结在同一动作时点，角色位置随试景推进方式而不同。',16)
board.save(root/'WALK_COMPARISON.png')
print('native track component error',scores)
print('direct transfer',original_transfer['replay'])
print('fixed thigh',best['replay'])
