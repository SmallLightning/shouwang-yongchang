"""Rebuild the R1 spearman with a revised cloth headwrap and unchanged source modules."""
import copy
import json
import shutil
import subprocess
import sys
import uuid
from pathlib import Path

repo, output = map(Path, sys.argv[1:])
assert output.resolve().drive.upper() == 'D:'
source = repo / 'asset_records/models/3D-SOL-002_v01'
r1 = repo / 'asset_records/standards/ASSET-BASE-001-R1'
fixture = output / 'fixture'
fixture.mkdir(parents=True)
for name in ('tools', 'templates', 'modules/body'):
    shutil.copytree(r1 / name, fixture / name)
shutil.copytree(source / 'modules', fixture / 'modules', dirs_exist_ok=True)
first = fixture / 'modules/sol002_headwrap/1'
module = fixture / 'modules/sol002_headwrap/2'
shutil.copytree(first, module)
sys.path.insert(0, str(fixture / 'tools'))
import library as R

meta = R.read(module / 'module.json')
meta['version'] = '2'
R.write(module / 'module.json', meta)
model = R.read(module / 'model.bbmodel')
originals = {e['name']: copy.deepcopy(e) for e in model['elements']}
parts = {e['name']: e for e in model['elements']}
_, groups, _, owners = R.index(model)
group = groups[owners[parts['main grey cloth mass']['uuid']]]
swatch = {
    'cloth': 'main grey cloth mass', 'fold': 'grey outer wrap band',
    'rim': 'front elevated band', 'hair': 'dark lower hair mass',
    'hair_mid': 'dark rear hair rounding',
}

def form(name, low, high, color, rotation=(0, 0, 0)):
    part = parts.get(name)
    if part is None:
        part = copy.deepcopy(originals['grey outer wrap band'])
        part['name'] = name
        part['uuid'] = str(uuid.uuid5(uuid.NAMESPACE_URL, 'yongchang/sol002/headwrap/2/' + name))
        parts[name] = part
        group['children'].append(part['uuid'])
        model['elements'].append(part)
    part['from'], part['to'] = list(low), list(high)
    part['origin'] = [round((a + b) / 2, 6) for a, b in zip(low, high)]
    part['rotation'] = list(rotation)
    part['faces'] = copy.deepcopy(originals[swatch[color]]['faces'])

def mirrored(name, low, high, color, angle=(0, 0, 0)):
    for side, direction in (('R', 1), ('L', -1)):
        a, b = sorted((low[0] * direction, high[0] * direction))
        form(f'{name} {side}', (a, *low[1:]), (b, *high[1:]), color,
             (angle[0], angle[1] * direction, angle[2] * direction))

# Enclose the forehead with a short hairline below the raised wrap.
form('left hair side', (-3.47, 28.64, -1.29), (-2.79, 32.29, 1.86), 'hair')
form('small left temple lock', (-3.04, 29.53, -3.08), (-2.52, 31.38, -2.58), 'hair')
form('main grey cloth mass', (-3.42, 31.26, -2.98), (3.42, 33.32, 2.93), 'fold')
form('front hairline foundation', (-2.99, 31.07, -3.125), (2.99, 32.44, -2.76), 'hair')
form('central fringe notch', (-.45, 30.92, -3.18), (.35, 31.71, -2.86), 'hair', (0, 0, -9))
mirrored('temple hairlock', (2.58, 29.12, -3.03), (3.09, 31.81, -2.75), 'hair', (0, 3, -6))
mirrored('temple outer hairlock', (2.93, 28.7, -2.47), (3.45, 31.79, -1.58), 'hair_mid', (4, 5, -4))

# The mid-gray wrap is high at the forehead and low at the rear fastening.
form('grey outer wrap band', (-2.74, 31.28, -3.47), (2.74, 32.48, -2.84), 'cloth')
form('front elevated band', (-1.43, 31.57, -3.53), (1.43, 32.60, -3.14), 'cloth', (0, 0, -2))
mirrored('front wrap corner', (2.25, 31.17, -3.45), (3.52, 32.40, -2.67), 'cloth', (10, -23, -5))
mirrored('long slanted side fold', (3.15, 30.79, -2.91), (3.73, 32.03, 1.12), 'cloth', (16, 0, 0))
mirrored('rear slanted side fold', (3.08, 30.14, .79), (3.71, 31.40, 2.58), 'cloth', (15, 5, 0))
mirrored('back wrap corner', (2.64, 30.04, 2.13), (3.57, 31.28, 3.20), 'cloth', (10, -26, 0))
mirrored('wrap behind ear', (3.28, 30.00, -.02), (3.66, 30.52, 2.44), 'fold', (14, 0, 0))
form('rear band crease', (-.72, 29.92, 2.92), (.73, 31.13, 3.50), 'fold')
mirrored('rear fold into knot', (.39, 30.14, 2.86), (3.01, 31.08, 3.50), 'cloth', (0, 0, 16))

# Raised panels and staggered upper cloth contours below the previous 34.70 BB top.
form('raised upper roll', (-2.76, 32.51, -2.76), (2.75, 33.72, 2.51), 'cloth', (1, 0, 0))
form('headwrap crown', (-2.30, 33.24, -2.10), (2.28, 34.34, 2.11), 'fold', (0, 0, 0))
form('flatter top cloth', (-1.32, 33.90, -1.59), (1.31, 34.69, 1.79), 'cloth')
form('central crown fold', (-.94, 33.60, -2.18), (.91, 34.42, 2.02), 'cloth', (0, 0, -2))
form('left wedge of wrap', (-3.39, 31.97, -.48), (-2.72, 32.92, 2.48), 'fold', (14, -5, 0))
form('right wedge of wrap', (2.72, 31.93, -.42), (3.37, 32.92, 2.43), 'fold', (14, 5, 0))
mirrored('upper strip side', (1.95, 32.96, -2.25), (2.87, 33.55, 1.64), 'cloth', (8, 6, -6))

# Both folded ends remain attached at the knot. Their lower corners flare away from the nape.
form('rear knot', (-.83, 29.85, 3.26), (.84, 31.05, 4.05), 'cloth', (-4, 0, 1))
form('rear left cloth tab', (-.75, 27.92, 3.54), (-.10, 30.19, 4.12), 'cloth', (-11, -4, -13))
form('rear right cloth tab', (.12, 27.99, 3.55), (.76, 30.20, 4.15), 'cloth', (-13, 5, 13))
form('rear left folded end', (-1.17, 27.04, 3.60), (-.33, 28.62, 4.37), 'cloth', (-9, -5, -7))
form('rear right folded end', (.31, 27.16, 3.63), (1.17, 28.74, 4.36), 'cloth', (-8, 5, 8))
form('left tail inner crease', (-.89, 27.45, 3.58), (-.37, 29.37, 4.08), 'fold', (-10, 0, -11))
form('right tail inner crease', (.39, 27.49, 3.60), (.90, 29.44, 4.10), 'fold', (-10, 0, 11))
R.write(module / 'model.bbmodel', model)

def call(script, *arguments):
    subprocess.run([sys.executable, str(fixture / 'tools' / script), *map(str, arguments)],
                   cwd=fixture, check=True)

call('lint.py', module)
assembled = R.read(source / 'assembly/model.bbmodel')
oldpack = R.read(source / 'assembly/packing.json')
ingredients = ['sol002_headwrap@2' if id == 'sol002_headwrap' else id for id in oldpack['inputs']]
call('build.py', '--name', assembled['name'], '--modules', *ingredients)
built = fixture / 'assembled' / assembled['name']
candidate = R.read(built / 'model.bbmodel')
assert candidate['groups'] == assembled['groups']
assert candidate['animations'] == assembled['animations']
assert R.sha(built / 'atlas.png') == R.sha(source / 'assembly/atlas.png')
old_ids = {e['uuid']: e for e in assembled['elements']}
new_ids = {e['uuid']: e for e in candidate['elements']}
hair = {e['uuid'] for e in model['elements']}
assert old_ids.keys() <= new_ids.keys()
assert {u for u, e in new_ids.items() if e != old_ids.get(u)} <= hair
shutil.copytree(built, output / 'assembly')
shutil.copytree(module, output / 'modules/sol002_headwrap/2')
R.write(output / 'HEADWRAP_PLAN.json', {
    'source_character': '3D-SOL-002_v01', 'front': '-Z', 'ground': 'Y=0',
    'R1_body_height_BB': 33.585, 'design_limit_top_BB': 34.70,
    'reference': '3D-SOL-002_v01/REFERENCE_DETAIL_HEAD_HAIR_DRAFT_v01.png',
    'old_headwrap_cubes': len(originals), 'new_headwrap_cubes': len(parts),
    'cubes': [{k: e[k] for k in ('name', 'from', 'to', 'origin', 'rotation') if k in e}
              for e in model['elements']],
})
