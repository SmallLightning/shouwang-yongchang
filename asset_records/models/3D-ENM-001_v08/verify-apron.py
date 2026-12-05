"""Verify revisions outside the new central apron and compose identical-camera comparisons."""
import hashlib
import json
import re
import runpy
import sys
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont
import numpy as np

repo, work = map(Path, sys.argv[1:])
asset_root = repo / 'asset_records/models'
original = asset_root / '3D-ENM-001_v07'
reference = asset_root / '3D-ENM-001_v01/REFERENCE_DETAIL_ACCESSORIES_DRAFT_v01.png'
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
plan=read(work/'APRON_PLAN.json')
changed={e['name'] for e in plan['cubes']}
old_unchanged,new_unchanged=([e for e in model['elements'] if e['name'] not in changed]
                            for model in (old_edit,new_edit))
assert len(old_unchanged)==271 and old_unchanged==new_unchanged
assert old_edit['groups']==new_edit['groups'] and old_edit['animations']==new_edit['animations']
edges={}
for side in ('front','rear'):
    lower=next(e for e in plan['cubes'] if e['name']==f'central {side} apron lower')
    edges[side]={'width_bb':round(lower['to'][0]-lower['from'][0],3),
                 'unrotated_min_y_bb':lower['from'][1],
                 'angle_deg':lower['rotation'][0]}
old_image, new_image = (sha(folder / 'assembly/atlas.png') for folder in (original, work))
assert old_image == new_image
j0, t0, a0, p0 = runtime(original / 'assembly/character.glb')
j1, t1, a1, p1 = runtime(work / 'assembly/character.glb')
assert j0 == j1 and len(j1) == 27 and np.array_equal(t0, t1)
assert set(a0) == set(a1) and len(a1) == 8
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
structure = {
    'joint_count': len(j1), 'unchanged_animation_channels': {c: len(v) for c, v in a1.items()},
    'editor_animations_sha256': hashlib.sha256(json.dumps(old_edit['animations'], sort_keys=True).encode()).hexdigest(),
    'unchanged_non_apron_cubes': len(old_unchanged), 'original_cubes': len(old_edit['elements']),
    'candidate_cubes': len(new_edit['elements']), 'original_vertices': len(p0), 'candidate_vertices': len(p1),
    'height_bb': [float(a[:, 1].max() * 16) for a in (p0, p1)], 'atlas_sha256': new_image,
    'native_version': native_export['version'], 'apron_lower_panels':edges,
}
(work / 'checks/STRUCTURE.json').write_text(json.dumps(structure, indent=2) + '\n', encoding='utf-8')


log=(work/'camera/DORA_STDOUT.txt').read_text(encoding='utf-8')
assert '[ACTION] DONE 32' in log
inputs=read(work/'camera/ACTION_INPUTS.json')
assert inputs['BASE']['sha256']==sha(original/'assembly/character.glb')
assert inputs['NEW']['sha256']==sha(work/'assembly/character.glb')
frames={}
for tag,clip,time in re.findall(r'\[ACTION\] FRAME (\w+) (\w+) ([\d.]+) 1080x720',log):
    path=work/'camera/frames'/f'{tag}.png'
    with Image.open(path) as im:assert im.size==(1080,720)
    frames[tag]={'clip':clip,'time':float(time),'sha256':sha(path)}
assert len(frames)==32
for tag,data in frames.items():
    if tag.endswith('_BASE'):
        match=frames[tag[:-4]+'NEW']
        assert (data['clip'],data['time'])==(match['clip'],match['time'])
shots=[read(work/'blockbench'/f'{tag}_POSED_SHOTS.json') for tag in ('BASE','NEW')]
assert shots[0]['source_sha256']==sha(original/'assembly/model.bbmodel')
assert shots[1]['source_sha256']==sha(work/'assembly/model.bbmodel')
assert all(x['version']=='5.2.2' and x['clip']=='Idle' and len(x['shots'])==5 for x in shots)
assert shots[0]['t']==shots[1]['t'] and shots[0]['shots'].keys()==shots[1]['shots'].keys()
for name,camera in shots[0]['shots'].items():
    for field,values in camera.items():
        np.testing.assert_allclose(values,shots[1]['shots'][name][field],rtol=0,atol=1e-9)
for final in read(work/'checks/REBUILD.json'):
    assert sha(work/final['path'])==final['sha256']
assert len(read(work/'checks/REBUILD.json'))==9
(work/'camera/CAMERA.json').write_text(json.dumps({'inputs':inputs,'frames':frames},indent=2)+'\n',encoding='utf-8')

pad='#f4eee4'
font=lambda n:ImageFont.truetype('C:/Windows/Fonts/msyh.ttc',n)
def image_at(canvas,path,crop,at,box):
    with Image.open(path) as source:
        im=source.convert('RGB').crop(crop)
        scale=min(box[0]/im.width,box[1]/im.height)
        im=im.resize((round(im.width*scale),round(im.height*scale)),Image.Resampling.LANCZOS)
        canvas.paste(im,(at[0]+(box[0]-im.width)//2,at[1]+(box[1]-im.height)//2))
board=Image.new('RGB',(1392,650),pad)
draw=ImageDraw.Draw(board)
draw.text((18,14),'基础敌方近战兵 · 前后中垂片',font=font(29),fill='#263831')
for col,title in enumerate(('设计稿局部','v07 · Dora','v08 · Dora')):
    draw.text((124+col*416,63),title,font=font(18),fill='#263831')
for row,(label,shot,ref_bounds) in enumerate((
    ('正面','FRONT',(48,586,293,750)),('背面','REAR',(608,587,832,749)))):
    y=103+row*255
    draw.text((18,y+38),label,font=font(17),fill='#263831')
    tiles=[(reference,ref_bounds),
           (work/'camera/frames'/f'IDLE_{shot}_BASE.png',(367,232,709,496)),
           (work/'camera/frames'/f'IDLE_{shot}_NEW.png',(367,232,709,496))]
    for col,(path,crop) in enumerate(tiles):
        image_at(board,path,crop,(104+col*416,y),(385,241))
board.save(work/'APRON_COMPARISON.png')
motion=Image.new('RGB',(1213,652),pad)
draw=ImageDraw.Draw(motion)
draw.text((16,12),'中垂片动作对照 · 上排 v07，下排 v08',font=font(27),fill='#263831')
for i,(clip,label) in enumerate((('WALK','步行'),('CROSS','交臂'),('DEEP','深屈'))):
    x=15+i*399
    draw.text((x,66),label,font=font(18),fill='#263831')
    for row,variant in enumerate(('BASE','NEW')):
        image_at(motion,work/'camera/frames'/f'{clip}_LEFT_{variant}.png',(290,182,805,643),
                 (x,98+row*276),(386,262))
motion.save(work/'APRON_MOTION.png')
print(structure)
