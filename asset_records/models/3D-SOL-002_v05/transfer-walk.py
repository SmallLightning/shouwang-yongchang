"""Put the existing long-spear Walk contact tracks into the new editor source."""
import hashlib
import json
from pathlib import Path
import shutil
import sys

repo, out = map(Path, sys.argv[1:3])
mode = sys.argv[3]
assert mode in ('legs', 'full') and out.resolve().drive.upper() == 'D:'
source = repo / 'asset_records/models/3D-SOL-002_v04/assembly'
donor = (repo / 'tasks/TEAM-ASSET-001/B/dora-preview-v01/walk-contact-v01/forward-travel-v04'
         / 'candidates/3D-SOL-002/model.bbmodel')
assembly = out / 'assembly'
assembly.mkdir(parents=True)
old_file = source / 'model.bbmodel'
base = json.loads(old_file.read_bytes())
motion = json.loads(donor.read_bytes())
def walk(value):
    return next(clip for clip in value['animations'] if clip['name'] == 'Walk')

target, source_animation = walk(base), walk(motion)
assert target['length'] == source_animation['length'] == 1
base_groups = {group['name']: group for group in base['groups']}
donor_groups = {group['name']: group for group in motion['groups']}
targets = {'Hips', *(f'{piece}{side}' for piece in ('Thigh','Shin','Foot') for side in 'LR')}
if mode == 'full':
    targets = {a['name'] for a in source_animation['animators'].values()}
for name in targets:
    group = base_groups[name]
    incoming = donor_groups[name]
    assert all(group.get(key) == incoming.get(key) for key in ('uuid', 'name', 'origin', 'rotation'))
    owner = group['uuid']
    assert source_animation['animators'][owner]['name'] == name
    target['animators'][owner] = source_animation['animators'][owner]

edited = assembly / 'model.bbmodel'
edited.write_text(json.dumps(base, ensure_ascii=False, separators=(',', ':')), encoding='utf-8')
shutil.copyfile(source / 'atlas.png', assembly / 'atlas.png')
shutil.copyfile(source / 'packing.json', assembly / 'packing.json')
sha = lambda file: hashlib.sha256(file.read_bytes()).hexdigest()
(out / 'WALK_INPUTS.json').write_text(json.dumps({
    'mode': mode, 'targets': sorted(targets), 'base_bbmodel_sha256': sha(old_file),
    'donor_bbmodel_sha256': sha(donor), 'candidate_bbmodel_sha256': sha(edited),
    'atlas_sha256': sha(assembly / 'atlas.png'),
}, ensure_ascii=False, indent=2)+'\n', encoding='utf-8')
