"""Check the archived chapter candidate and create a reproducible file index."""
import csv
import hashlib
import json
from pathlib import Path
import subprocess
import sys
from PIL import Image
import imageio_ffmpeg

root=Path(__file__).resolve().parent
task=root.parent
def digest(path):
    with path.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
docs=['CHAPTER_MASTER_EXECUTION.md','CHAPTER_COMPLETION_MATRIX.md','MAP_GREYBOX_PLAN.md','ASSET_REPLACEMENT_MANIFEST.csv','ASSET_REPLACEMENT_MANIFEST.md','AUDIO_CUE_PLACEMENT.csv','AUDIO_CUE_PLACEMENT.md','SHOT_LIST.md','UI_FUNCTION_BINDINGS.md','MODEL_TEAM_HANDOFF_LOG.md','REPORT.md','README.md','ACCEPTANCE.md','UI_CAMERA_ADAPTER.md','TASK_LOG.md','BATTLE_TEST_PLAN.md']
assets=list(csv.DictReader((task/docs[3]).open(encoding='utf-8-sig')))
cues=list(csv.DictReader((task/docs[5]).open(encoding='utf-8-sig')))
assert len({r['logical_id'] for r in assets})==len(assets)
assert len({r['cue_id'] for r in cues})==len(cues)
for r in assets:
    assert digest(task/r['source_path'])==r['sha256'],r
hero=root/'hero/GuSuchuan-ACT-R1.glb'
assert digest(hero)=='11764fa3ded043f3f8bc28d3becde38ca9a538f4eac866c8110c2e8af2e19183'
out=root/'delivery'
for line in (out/'SHA256.txt').read_text().splitlines():
    sha,name=line.split('  ',1);assert digest(out/name)==sha,name
for p in out.glob('*.mp4'):
    subprocess.run([imageio_ffmpeg.get_ffmpeg_exe(),'-v','error','-i',str(p),'-f','null','-'],check=True)
for p in out.glob('*.png'):
    with Image.open(p) as im:im.verify()
files=[task/f for f in docs]+[p for p in root.iterdir() if p.suffix in {'.lua','.ps1','.js','.py'} or p.name=='audit_route.json']+list((root/'hero').glob('*'))+[out/'SHA256.txt']
files+=[p for p in out.iterdir() if p.suffix in {'.mp4','.png'}]
for mode in ['campaignTest','continueTest','branchTest','chapterUITest','introLive','chapterFilm','battleFilm','battleTest','interiors','villageTest','auditHD','auditFHD','auditQHD']:
    d=max((p for p in (root/'evidence').glob(mode+'-*') if (p/'result.log').is_file() and (p/'result.log').read_text().startswith('true')),key=lambda p:p.stat().st_ctime)
    if mode=='battleFilm':
        assert 'settled actual step=14' in (d/'chapter.log').read_text(encoding='utf8')
        assert json.loads((d/'web-checks.json').read_bytes())[-1][0]=='native report closed'
    files += [f for f in d.iterdir() if f.suffix in {'.log','.csv','.json'} or 'sha256' in f.name]
(root/'FILES_SHA256.txt').write_text('\n'.join(digest(p)+'  '+p.relative_to(task).as_posix() for p in sorted(set(files)))+'\n',encoding='utf8')
print(len(set(files)),'indexed artifacts;',len(assets),'asset records;',len(cues),'audio cues; all review media decoded')
