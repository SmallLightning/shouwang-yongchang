"""Rebuild the R1 spearman with a revised cloth headwrap and unchanged source modules."""
import copy
import math
import shutil
import subprocess
import sys
import uuid
from pathlib import Path

repo, output = map(Path, sys.argv[1:])
assert output.resolve().drive.upper() == 'D:'
models = repo / 'asset_records/models'
source = models / '3D-SOL-002_v09'
r1 = repo / 'asset_records/standards/ASSET-BASE-001-R1'
fixture = output / 'fixture'
fixture.mkdir(parents=True)
for name in ('tools', 'templates', 'modules/body'):
    shutil.copytree(r1 / name, fixture / name)
for version in ('01', '02', '03', '04', '09'):
    shutil.copytree(models / f'3D-SOL-002_v{version}' / 'modules', fixture / 'modules', dirs_exist_ok=True)
first = fixture / 'modules/sol002_headwrap/2'
module = fixture / 'modules/sol002_headwrap/3'
shutil.copytree(first, module)
sys.path.insert(0, str(fixture / 'tools'))
import library as R

meta = R.read(module / 'module.json')
meta['version'] = '3'
R.write(module / 'module.json', meta)
model = R.read(module / 'model.bbmodel')
originals = {e['name']: copy.deepcopy(e) for e in model['elements']}
parts = {e['name']: e for e in model['elements']}
_, groups, _, owners = R.index(model)
group = groups[owners[parts['main grey cloth mass']['uuid']]]
swatch = {
    'cloth': 'grey outer wrap band', 'fold': 'main grey cloth mass',
    'rim': 'front elevated band', 'hair': 'dark lower hair mass',
    'hair_mid': 'dark rear hair rounding',
}

def form(name, low, high, color, rotation=(0, 0, 0)):
    part = parts.get(name)
    if part is None:
        part = copy.deepcopy(originals['grey outer wrap band'])
        part['name'] = name
        part['uuid'] = str(uuid.uuid5(uuid.NAMESPACE_URL, 'yongchang/sol002/headwrap/3/' + name))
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

# Narrow the permanent side mass and expose discrete locks around the visible ear.
mirrored('temple hairlock', (2.59,29.19,-3.04),(3.05,31.50,-2.73), 'hair', (0,3,-6))
mirrored('temple outer hairlock', (2.92,28.78,-2.33),(3.38,31.64,-1.63), 'hair_mid', (4,5,-4))
form('left hair side',(-3.30,28.63,-1.29),(-2.67,32.29,1.86),'hair')
form('right hair side',(2.67,28.61,-1.34),(3.29,32.22,1.85),'hair')
mirrored('sideburn forward step',(3.15,28.86,-2.02),(3.45,30.10,-1.54),'hair_mid',(0,0,-4))
mirrored('temple second lock',(3.18,28.87,-1.54),(3.44,30.63,-.98),'hair',(2,0,-3))
mirrored('behind ear short lock',(3.08,28.66,.63),(3.37,29.97,1.08),'hair_mid')
mirrored('behind ear rear lock',(2.98,28.43,1.11),(3.32,29.67,1.77),'hair')
mirrored('nape staggered lock',(1.74,27.92,2.37),(2.38,29.43,3.02),'hair_mid',(0,-4,0))
form('dark rear hair rounding',(-2.51,28.78,2.41),(2.50,32.27,3.04),'hair')
form('rear lower hair strip',(-1.85,27.92,2.38),(1.88,30.01,3.05),'hair')
for i,(x,w,y) in enumerate(((-1.62,.66,28.14),(-.79,.72,27.89),(.02,.75,27.84),(.84,.70,27.94),(1.62,.65,28.15))):
    form(f'nape outer strand {i+1}',(x-w/2,y,2.86),(x+w/2,29.23,3.19+(i%2)*.06),
         ('hair_mid','hair')[i%2])
form('central fringe notch',(-.44,30.90,-3.20),(.39,31.75,-2.85),'hair',(0,0,-7))
mirrored('fringe second notch',(.58,30.84,-3.16),(1.10,31.70,-2.91),'hair_mid',(0,0,4))
mirrored('fringe side notch',(1.89,30.50,-3.10),(2.42,31.71,-2.79),'hair',(0,1,3))

# The underlying laps stay connected. The visible faces are shorter staggered cloth panels.
form('grey outer wrap band',(-2.75,31.29,-3.405),(2.75,32.48,-2.84),'fold')
form('front elevated band',(-1.41,31.61,-3.39),(1.41,32.62,-3.13),'cloth')
for i,(x0,x1,y,z) in enumerate((
    (-2.60,-1.73,31.31,-3.49),(-1.79,-.84,31.39,-3.52),(-.90,.13,31.43,-3.56),
    (.07,1.04,31.40,-3.55),(.98,1.93,31.34,-3.52),(1.87,2.64,31.29,-3.47),
)):
    form(f'front lower lap panel {i+1}',(x0,y,z),(x1,y+.58,-3.28),'cloth')
for i,(x0,x1,y,z) in enumerate((
    (-2.65,-1.44,31.94,-3.40),(-1.50,-.36,32.01,-3.43),(-.42,.75,32.03,-3.46),
    (.69,1.84,31.97,-3.43),(1.78,2.65,31.91,-3.40),
)):
    form(f'front upper lap panel {i+1}',(x0,y,z),(x1,y+.65,-3.15),'cloth')

mirrored('front wrap corner',(2.50,31.26,-3.44),(3.41,32.35,-2.71),'cloth',(7,-26,-5))
mirrored('corner diagonal lap',(2.67,31.71,-3.34),(3.49,32.33,-2.56),'cloth',(9,-25,-5))
mirrored('long slanted side fold',(3.12,30.81,-2.91),(3.64,32.06,1.12),'fold',(16,0,0))
mirrored('rear slanted side fold',(3.06,30.14,.79),(3.62,31.42,2.58),'fold',(15,5,0))
# Calculate each panel center from one descending line, then rotate each short panel on that line.
for row,(base_y,height,depth) in enumerate(((31.08,.51,3.74),(31.66,.58,3.70),(32.34,.45,3.48))):
    stops=((-2.66,-1.21),(-1.29,.11),(.03,1.42),(1.34,2.48)) if row == 0 else (
        (-2.62,-1.08),(-1.16,.73),(.65,2.48)) if row == 2 else (
        (-2.65,-1.58),(-1.66,-.32),(-.40,.92),(.84,2.49))
    for i,(z0,z1) in enumerate(stops):
        mid=(z0+z1)/2
        top=base_y - mid*math.tan(math.radians(16))
        x1=depth - (.05 if i in (0,3) else .0) -(i%2)*.014
        mirrored(f'side lap row {row+1} panel {i+1}',(x1-.42,top-height/2,z0),
                 (x1,top+height/2,z1),'cloth',(16,0,0))

# Tile the upper roll, staying below the previous outermost height.
form('raised upper roll',(-2.68,32.48,-2.70),(2.68,33.70,2.53),'fold',(1,0,0))
form('headwrap crown',(-2.21,33.29,-2.12),(2.22,34.30,2.14),'fold')
form('flatter top cloth',(-1.31,33.92,-1.50),(1.30,34.69,1.72),'cloth')
for i,(x0,x1,y,z) in enumerate((
    (-2.64,-1.66,32.61,-2.82),(-1.72,-.65,32.65,-2.93),(-.71,.52,32.70,-2.97),
    (.46,1.58,32.66,-2.90),(1.52,2.64,32.62,-2.80),
)):
    form(f'upper crown front panel {i+1}',(x0,y,z),(x1,y+.64,-2.57),'cloth')
for i,(x0,x1,y,z) in enumerate((
    (-2.42,-1.47,32.64,3.00),(-1.53,-.36,32.71,3.06),(-.42,.79,32.74,3.10),
    (.73,1.83,32.69,3.06),(1.77,2.37,32.61,3.00),
)):
    form(f'upper crown rear panel {i+1}',(x0,y,2.16),(x1,y+.65,z),'cloth')
mirrored('top broad crease',(.62,33.81,-1.99),(1.89,34.43,1.93),'cloth',(0,0,-4))
for i,(x0,x1,y,z) in enumerate((
    (-2.50,-1.45,31.62,3.08),(-1.51,-.46,31.51,3.15),(-.52,.58,31.48,3.17),
    (.52,1.56,31.54,3.13),(1.50,2.49,31.65,3.08),
)):
    form(f'rear lower crown flap {i+1}',(x0,y,2.73),(x1,y+.59,z),'cloth')
form('rear knot',(-.74,29.92,3.30),(.75,31.08,4.13),'fold',(-3,0,0))
form('rear knot visible overlap',(-.59,30.02,3.77),(.59,31.01,4.22),'cloth',(-3,0,0))
mirrored('tie tail surface',(.23,28.46,3.77),(.89,30.01,4.22),'cloth',(-9,0,11))
mirrored('tie tail folded tip',(.37,27.38,3.75),(1.24,28.86,4.42),'cloth',(-8,3,8))
R.write(module / 'model.bbmodel', model)

def call(script, *arguments):
    subprocess.run([sys.executable, str(fixture / 'tools' / script), *map(str, arguments)],
                   cwd=fixture, check=True)

call('lint.py', module)
assembled = R.read(source / 'assembly/model.bbmodel')
ingredients = ['body','sol002_head@3','sol002_headwrap@3','sol002_outfit@3','sol002_shoes@2']
call('build.py', '--name', assembled['name'], '--modules', *ingredients)
built = fixture / 'assembled' / assembled['name']
candidate = R.read(built / 'model.bbmodel')
assert candidate['groups'] == assembled['groups']
for clip, old_clip in zip(candidate['animations'], assembled['animations'], strict=True):
    assert clip['name'] == old_clip['name']
    if clip['name'] != 'Walk':
        assert clip == old_clip
candidate['animations'] = assembled['animations']
R.write(built / 'model.bbmodel', candidate)
assert R.sha(built / 'atlas.png') == R.sha(source / 'assembly/atlas.png')
old_ids = {e['uuid']: e for e in assembled['elements']}
new_ids = {e['uuid']: e for e in candidate['elements']}
hair = {e['uuid'] for e in model['elements']}
assert old_ids.keys() <= new_ids.keys()
assert {u for u, e in new_ids.items() if e != old_ids.get(u)} <= hair
shutil.copytree(built, output / 'assembly')
shutil.copytree(module, output / 'modules/sol002_headwrap/3')
R.write(output / 'HEADWRAP_PLAN.json', {
    'source_character': '3D-SOL-002_v09', 'front': '-Z', 'ground': 'Y=0',
    'R1_body_height_BB': 33.585, 'design_limit_top_BB': 34.70,
    'reference': '3D-SOL-002_v01/REFERENCE_DETAIL_HEAD_HAIR_DRAFT_v01.png',
    'target_size': {'blockbench_units': [round(max(e['to'][axis] for e in assembled['elements']) - min(e['from'][axis] for e in assembled['elements']),6) for axis in range(3)], 'fit_policy': 'preserve R1 rig and 34.70 BB outer height'},
    'old_headwrap_cubes': len(originals), 'new_headwrap_cubes': len(parts),
    'cubes': [{k: e[k] for k in ('name', 'from', 'to', 'origin', 'rotation') if k in e}
              for e in model['elements']],
})
