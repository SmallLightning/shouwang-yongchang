"""Reassemble the existing R1 outfit, revising legs and footwear only."""
import copy
import shutil
import subprocess
import sys
import uuid
from pathlib import Path

repo, output = map(Path, sys.argv[1:])
assert output.resolve().drive.upper() == 'D:'
models = repo / 'asset_records/models'
base = models / '3D-SOL-002_v03'
standard = repo / 'asset_records/standards/ASSET-BASE-001-R1'
fixture = output / 'fixture'
fixture.mkdir(parents=True)
for item in ('tools', 'templates', 'modules/body'):
    shutil.copytree(standard / item, fixture / item)
for version in ('01', '02', '03'):
    shutil.copytree(models / ('3D-SOL-002_v' + version) / 'modules',
                    fixture / 'modules', dirs_exist_ok=True)
sys.path.insert(0, str(fixture / 'tools'))
import library as R

changed = set()
plans = {}
def module_edit(name, first_version, new_version, specs):
    source = fixture / 'modules' / name / first_version
    edited = fixture / 'modules' / name / new_version
    shutil.copytree(source, edited)
    meta = R.read(edited / 'module.json')
    meta['version'] = new_version
    R.write(edited / 'module.json', meta)
    d = R.read(edited / 'model.bbmodel')
    elements = {e['name']: e for e in d['elements']}
    legacy = copy.deepcopy(elements)
    _, groups, _, owners = R.index(d)
    parts = []
    for stem, low, high, owner, shade in specs:
        for side, sign in (('R', 1), ('L', -1)):
            label = f'{stem} {side}'
            parent = legacy[f'{owner} {side}']
            element = elements.get(label)
            if element is None:
                element = copy.deepcopy(parent)
                element['name'] = label
                element['uuid'] = str(uuid.uuid5(uuid.NAMESPACE_URL, f'yongchang/{name}/{new_version}/{label}'))
                d['elements'].append(element)
                groups[owners[parent['uuid']]]['children'].append(element['uuid'])
            x0, x1 = sorted((sign * low[0], sign * high[0]))
            element['from'] = [x0, *low[1:]]
            element['to'] = [x1, *high[1:]]
            element['origin'] = [round((a + b) / 2, 6) for a, b in zip(element['from'], element['to'])]
            element.pop('rotation', None)
            element['faces'] = copy.deepcopy(legacy[f'{shade} {side}']['faces'])
            changed.add(element['uuid'])
            parts.append({k: element[k] for k in ('uuid', 'name', 'from', 'to', 'origin')})
    R.write(edited / 'model.bbmodel', d)
    plans[name] = {'version': new_version, 'cubes': parts}
    return edited

outfit = module_edit('sol002_outfit', '2', '3', [
    ('outer baggy trouser panel', (2.70, 8.09, -1.67), (4.00, 10.73, 1.69), 'outer trouser break', 'lowered dark trousers'),
    ('front trouser fold', (.77, 8.50, -1.91), (3.86, 10.30, -1.46), 'outer trouser break', 'outer trouser break'),
    ('rear trouser fold', (.78, 8.52, 1.39), (3.85, 10.25, 1.80), 'outer trouser break', 'lowered dark trousers'),
    ('wide turned trouser lip', (.53, 7.63, -1.76), (3.95, 8.56, 1.73), 'cuffed trouser hem', 'cuffed trouser hem'),
    ('raised fold outside turned lip', (2.89, 7.68, -1.78), (4.10, 8.48, 1.60), 'cuffed trouser hem', 'outer trouser break'),
    ('cuffed trouser hem', (.78, 6.67, -1.63), (3.29, 7.68, 1.53), 'cuffed trouser hem', 'cuffed trouser hem'),
    ('upper linen band', (.84, 4.57, -1.42), (3.14, 5.58, 1.28), 'upper linen band', 'upper linen band'),
    ('middle linen band', (.90, 3.30, -1.37), (3.10, 4.28, 1.27), 'middle linen band', 'middle linen band'),
    ('lower linen band', (.91, 2.22, -1.41), (3.09, 3.16, 1.29), 'lower linen band', 'lower linen band'),
])
shoes = module_edit('sol002_shoes', '1', '2', [
    ('grey sole', (.54, 0, -2.17), (3.46, .53, .95), 'grey sole', 'grey sole'),
    ('sole stepped toe shoulder', (.63, 0, -2.60), (3.37, .53, -2.17), 'grey sole', 'grey sole'),
    ('sole toe tip', (.83, 0, -2.78), (3.17, .49, -2.60), 'grey sole', 'grey sole'),
    ('sole rear step', (.68, 0, .95), (3.32, .52, 1.31), 'grey sole', 'grey sole'),
    ('sole heel tip', (.87, 0, 1.31), (3.13, .48, 1.43), 'grey sole', 'grey sole'),
    ('grey shoe vamp', (.79, .50, -1.61), (3.21, 2.34, 1.19), 'grey shoe vamp', 'grey shoe vamp'),
    ('toe step', (.74, .49, -2.59), (3.26, 1.19, -.89), 'toe step', 'toe step'),
    ('inset nose step', (.89, .48, -2.72), (3.11, .98, -2.29), 'toe step', 'grey shoe vamp'),
    ('front topline', (1.02, 1.34, -1.78), (2.97, 1.73, -1.04), 'front topline', 'front topline'),
    ('dark heel block', (.79, .46, .90), (3.21, 1.61, 1.27), 'dark heel block', 'dark heel block'),
    ('shoe mouth outer edge', (2.81, 1.68, -.68), (3.23, 2.42, .98), 'grey shoe vamp', 'dark heel block'),
    ('shoe mouth inner edge', (.77, 1.68, -.66), (1.18, 2.40, .96), 'grey shoe vamp', 'dark heel block'),
    ('shoe mouth rear rim', (1.02, 1.83, .82), (2.98, 2.40, 1.22), 'grey shoe vamp', 'dark heel block'),
])
def run(script, *args):
    subprocess.run([sys.executable, str(fixture / 'tools' / script), *map(str, args)], cwd=fixture, check=True)
run('lint.py', outfit, shoes)
prior = R.read(base / 'assembly/model.bbmodel')
ids = ['body', 'sol002_head', 'sol002_headwrap@2', 'sol002_outfit@3', 'sol002_shoes@2']
run('build.py', '--name', prior['name'], '--modules', *ids)
assembled = fixture / 'assembled' / prior['name']
result = R.read(assembled / 'model.bbmodel')
assert result['groups'] == prior['groups'] and result['animations'] == prior['animations']
unchanged = lambda model: [e for e in model['elements'] if e['uuid'] not in changed]
assert unchanged(result) == unchanged(prior)
assert R.sha(assembled / 'atlas.png') == R.sha(base / 'assembly/atlas.png')
shutil.copytree(assembled, output / 'assembly')
shutil.copytree(outfit, output / 'modules/sol002_outfit/3')
shutil.copytree(shoes, output / 'modules/sol002_shoes/2')
R.write(output / 'LEGS_PLAN.json', {'ground': 'Y=0', 'front': '-Z', 'body_height_bb': 33.585,
    'base': base.name, 'assembly': ids,
    'references': ['REFERENCE_DETAIL_CLOTH_CAPE_DRAFT_v01.png','REFERENCE_DETAIL_ACCESSORIES_DRAFT_v01.png'],
    'modules': plans})
