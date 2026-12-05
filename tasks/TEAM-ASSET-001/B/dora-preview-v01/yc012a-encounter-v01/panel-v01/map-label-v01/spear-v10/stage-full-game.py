"""Restage the pinned full game and substitute only the local v10 spearman fixture."""
from pathlib import Path
import hashlib,json,runpy,shutil,sys
repo,stage,transfer,output=map(Path,sys.argv[1:])
base=repo/'tasks/TEAM-ASSET-001/B/dora-preview-v01/yc012a-encounter-v01/panel-v01'
runpy.run_path(str(base/'prepare-panel-trial.py'))['main'](repo,stage,transfer)
root=stage/'tasks/YC-012A'
source=repo/'asset_records/models/3D-SOL-002_v10/assembly/character.glb'
report=stage/'PANEL_INPUTS.json'
manifest=json.loads(report.read_bytes())
sha=lambda path:hashlib.sha256(path.read_bytes()).hexdigest()
for name,digest in manifest['game_files'].items():
    assert sha(root/name)==digest
item='models/3D-SOL-002.glb'
previous=manifest['candidate_files'][item]
shutil.copyfile(source,root/item)
overlay='map-selection-overlay.lua'
shutil.copyfile(Path(__file__).with_name(overlay),root/overlay)
manifest['candidate_files'][item]=sha(root/item)
manifest['candidate_files'][overlay]=sha(root/overlay)
manifest['spearman']={'source':source.relative_to(repo).as_posix(),'sha256':sha(source),'previous_sha256':previous}
for name,digest in manifest['candidate_files'].items():
    assert sha(root/name)==digest
(output/'INPUTS.json').write_text(json.dumps(manifest,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
