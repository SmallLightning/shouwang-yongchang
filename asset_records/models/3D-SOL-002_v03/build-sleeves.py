"""R1 candidate update for the two upper sleeves and layered linen cuffs."""
import copy
import shutil
import subprocess
import sys
import uuid
from pathlib import Path

repo, out = map(Path, sys.argv[1:])
assert out.resolve().drive.upper() == 'D:'
models = repo / 'asset_records/models'
source, base = models / '3D-SOL-002_v01', models / '3D-SOL-002_v02'
standard = repo / 'asset_records/standards/ASSET-BASE-001-R1'
fixture = out / 'fixture'
fixture.mkdir(parents=True)
for key in ('tools', 'templates', 'modules/body'):
    shutil.copytree(standard / key, fixture / key)
for version in (source, base):
    shutil.copytree(version / 'modules', fixture / 'modules', dirs_exist_ok=True)
first = fixture / 'modules/sol002_outfit/1'
module = fixture / 'modules/sol002_outfit/2'
shutil.copytree(first, module)
sys.path.insert(0, str(fixture / 'tools'))
import library as R

metadata = R.read(module / 'module.json')
metadata['version'] = '2'
R.write(module / 'module.json', metadata)
model = R.read(module / 'model.bbmodel')
elements = {entry['name']: entry for entry in model['elements']}
originals = copy.deepcopy(elements)
_, groups, _, owners = R.index(model)
shapes = {
    'indigo': 'indigo sleeve R', 'facing': 'sleeve shoulder fold R',
    'shadow': 'plain rear hem R', 'linen': 'upper linen band R',
    'linen_shadow': 'linen hem seam R',
}
modified = set()

def pair(name, low, high, palette, attach, angles=(0, 0, 0)):
    for side, sign in (('R', 1), ('L', -1)):
        item_name = f'{name} {side}'
        parent_item = originals[f'{"indigo sleeve" if attach == "upper" else "bare forearm"} {side}']
        group = groups[owners[parent_item['uuid']]]
        piece = elements.get(item_name)
        if piece is None:
            piece = copy.deepcopy(parent_item)
            piece['name'] = item_name
            piece['uuid'] = str(uuid.uuid5(uuid.NAMESPACE_URL, 'yongchang/sol002/outfit/2/' + item_name))
            elements[item_name] = piece
            model['elements'].append(piece)
            group['children'].append(piece['uuid'])
        x = sorted((sign * low[0], sign * high[0]))
        piece['from'] = [x[0], *low[1:]]
        piece['to'] = [x[1], *high[1:]]
        piece['origin'] = parent_item['origin']
        piece['rotation'] = [angles[0], sign * angles[1], sign * angles[2]]
        piece['faces'] = copy.deepcopy(originals[shapes[palette]]['faces'])
        modified.add(piece['uuid'])

# An outer-facing shoulder fold and a rolled lower indigo edge share the upper-arm pivot.
pair('indigo sleeve', (3.26, 18.96, -1.51), (5.57, 22.99, 1.48), 'indigo', 'upper', (0, 0, 6))
pair('sleeve shoulder fold', (3.76, 21.41, -1.65), (5.82, 22.43, 1.61), 'facing', 'upper', (0, 0, 8))
pair('slanted shoulder outer panel', (4.65, 20.43, -1.58), (5.97, 21.43, 1.56), 'indigo', 'upper', (0, 0, 7))
for suffix in ('L', 'R'):
    fold = elements[f'grey linen lower fold {suffix}']
    fold['faces'] = copy.deepcopy(originals[shapes['indigo']]['faces'])
    modified.add(fold['uuid'])
pair('linen hem seam', (3.59, 18.41, -1.74), (5.86, 18.83, 1.69), 'shadow', 'upper', (0, 0, 6))
pair('indigo roll face', (4.65, 18.62, -1.69), (6.03, 19.27, 1.67), 'indigo', 'upper', (0, 0, 6))

# The linen under-sleeve turns with the forearm. Staggered widths reveal the lower cloth return.
pair('linen under-sleeve', (4.10, 17.65, -1.33), (5.77, 18.44, 1.11), 'shadow', 'fore', (0, 0, 3))
pair('linen cuff upper fold', (4.06, 17.42, -1.42), (5.91, 18.17, 1.21), 'linen', 'fore', (0, 0, 3))
pair('linen cuff rolled face', (4.00, 17.30, -1.60), (6.05, 17.96, 1.36), 'linen', 'fore', (0, 0, 3))
pair('linen cuff lower return', (4.05, 17.12, -1.44), (5.91, 17.56, 1.15), 'linen_shadow', 'fore', (0, 0, 3))

R.write(module / 'model.bbmodel', model)
def r1(script, *args):
    subprocess.run([sys.executable, str(fixture / 'tools' / script), *map(str, args)],
                   cwd=fixture, check=True)
r1('lint.py', module)
start = R.read(base / 'assembly/model.bbmodel')
packing = R.read(base / 'assembly/packing.json')
inputs = [f'{key}@2' if key in ('sol002_headwrap', 'sol002_outfit') else key for key in packing['inputs']]
r1('build.py', '--name', start['name'], '--modules', *inputs)
assembled = fixture / 'assembled' / start['name']
final = R.read(assembled / 'model.bbmodel')
assert final['groups'] == start['groups'] and final['animations'] == start['animations']
by_id = {e['uuid']: e for e in final['elements']}
assert all(by_id[entry['uuid']] == entry for entry in start['elements'] if entry['uuid'] not in modified)
assert R.sha(assembled / 'atlas.png') == R.sha(base / 'assembly/atlas.png')
shutil.copytree(assembled, out / 'assembly')
shutil.copytree(module, out / 'modules/sol002_outfit/2')
R.write(out / 'SLEEVE_PLAN.json', {
    'reference': '3D-SOL-002_v01/REFERENCE_DETAIL_CLOTH_CAPE_DRAFT_v01.png',
    'character_base': '3D-SOL-002_v02', 'body_height_bb': 33.585, 'ground': 'Y=0', 'front': '-Z',
    'parts': [{key: entry[key] for key in ('uuid', 'name', 'from', 'to', 'origin', 'rotation')}
              for entry in model['elements'] if entry['uuid'] in modified],
})
