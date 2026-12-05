"""Build an R1 clothing fit trial for the diagonal lapel from the project design board."""
import copy, hashlib, json, math, shutil, subprocess, sys, uuid
from pathlib import Path
repo, output = map(Path, sys.argv[1:3])
assert output.resolve().drive.upper() == 'D:' and not (output/'fixture').exists()
records = repo/'asset_records'
original = records/'models/3D-SOL-003_v04'
standard = records/'standards/ASSET-BASE-001-R1'
fixture = output/'fixture'
fixture.mkdir(parents=True)
def tree(source, dest):
    shutil.copytree(source, dest, dirs_exist_ok=True)
for sub in ('tools', 'templates', 'modules/body'):
    tree(standard/sub, fixture/sub)
for version in ('v01','v03','v04'):
    tree(records/f'models/3D-SOL-003_{version}'/'modules', fixture/'modules')
module = fixture/'modules/sol003_outfit/6'
tree(fixture/'modules/sol003_outfit/5', module)
sys.path.insert(0,str(fixture/'tools'))
import library as r
metadata = r.read(module/'module.json')
metadata['version'] = '6'
r.write(module/'module.json', metadata)
model = r.read(module/'model.bbmodel')
old_cubes = {cube['name']:copy.deepcopy(cube) for cube in model['elements']}
cubes = {cube['name']:cube for cube in model['elements']}
_, groups, _, owners = r.index(model)
def place(name, start, end, width, z, thickness, uv=None, pitch=0):
    if name in cubes:
        cube = cubes[name]
    else:
        cube = copy.deepcopy(cubes['front crossover collar'])
        cube['name'] = name
        cube['uuid'] = str(uuid.uuid5(uuid.NAMESPACE_URL, 'yongchang/sol003/outfit/6/'+name))
        groups[owners[cubes['front crossover collar']['uuid']]]['children'].append(cube['uuid'])
        model['elements'].append(cube)
    cx = (start[0]+end[0])*.5
    cy = (start[1]+end[1])*.5
    length = math.dist(start,end)
    angle = math.degrees(math.atan2(end[0]-start[0],start[1]-end[1]))
    cube.update(origin=[cx,cy,z],rotation=[pitch,0,angle], **{'from':[cx-width*.5,cy-length*.5,z-thickness*.5], 'to':[cx+width*.5,cy+length*.5,z+thickness*.5]})
    if uv:
        cube['faces'] = copy.deepcopy(old_cubes[uv]['faces'])
place('inner collar inset', (0.03,23.15),(0.03,21.44),1.30,-2.015,.28)
place('short grey collar',(1.42,23.28),(-.26,20.79),1.06,-2.038,.23,'inner collar inset',0.7)
place('front crossover collar',(-1.53,23.58),(1.62,17.64),1.47,-2.066,.252,'short grey collar',-0.7)
place('diagonal lapel folded edge',(-1.01,23.36),(1.98,17.80),.34,-2.196,.085,'inner collar inset',-0.7)
r.write(module/'model.bbmodel',model)
def invoke(*args):
    subprocess.run([sys.executable,*map(str,args)],cwd=fixture,check=True)
invoke(fixture/'tools/lint.py',module)
ref = r.read(original/'assembly/model.bbmodel')
modules = r.read(original/'assembly/packing.json')['inputs']
modules = ['sol003_outfit@6' if name == 'sol003_outfit@5' else name for name in modules]
invoke(fixture/'tools/build.py','--name',ref['name'],'--modules',*modules)
derived = fixture/'assembled'/ref['name']
full = r.read(derived/'model.bbmodel')
assert full['groups'] == ref['groups'] and ref['animations'][:len(full['animations'])] == full['animations']
full['animations'] = ref['animations']
r.write(derived/'model.bbmodel',full)
assert r.sha(derived/'atlas.png') == r.sha(original/'assembly/atlas.png')
tree(derived, output/'assembly')
tree(module, output/'modules/sol003_outfit/6')
r.write(output/'PLAN.json',dict(reference='3D-SOL-003_v01/REFERENCE_MAIN_DRAFT_v01.png',target_size=dict(blockbench_body_height=33.585),cubes=[{k:e[k] for k in ('name','from','to','origin','rotation')} for e in model['elements'] if e['name'] in ['inner collar inset','short grey collar','front crossover collar','diagonal lapel folded edge']],note='Reuse R1 swatches and existing skin. Front is -Z. Angles inherit model axes. Garment trial.'))
