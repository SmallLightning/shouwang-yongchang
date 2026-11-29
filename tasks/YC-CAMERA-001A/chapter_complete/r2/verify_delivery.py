"""Verify original files, media readability, action frames, progression, and artifact hashes."""
from pathlib import Path
import hashlib,json,csv,subprocess,io
import imageio_ffmpeg
r=Path(__file__).resolve().parent
def rows(p):return list(csv.DictReader(p.open(encoding='utf-8-sig')))
def sha(p):
 with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def good(mode):
 candidates=[p for p in (r/'evidence').glob(mode+'-*') if (p/'result.log').exists() and (p/'result.log').read_text().startswith('true')]
 return max(candidates,key=lambda p:p.stat().st_mtime)
base=rows(r/'BASELINE_SHA256.csv');assert all(sha(r.parent/e['R1_path'])==e['SHA256'] for e in base)
expected='1f6d49dc891518b283116649259a7d4b768789302a4afa16b9c51f95221e3226'
assert sha(r/'motion/GuSuchuan-ACT-R2.glb')==expected
assert all(c['sha256']==expected for c in json.loads((r/'motion/CLIPS.json').read_bytes()))
stills=rows(good('filmFinal')/'frames.csv');coma=[a for a in stills if a['shot'] in {'07','08'}]
assert coma and all(a['clip']=='ComaBreath' for a in coma)
wake=[a for a in stills if a['shot']=='09' and a['clip']=='Wake'];assert max(float(a['clip_s']) for a in wake)>=139/30
log=(good('filmFinal')/'chapter.log').read_text('utf-8')
assert all(tag in log for tag in ['BODY_STILL','FINGER_TWITCH','EYES_OPEN','PALM_BRACE','STAND_SETTLED'])
log=(good('campaignTest')/'chapter.log').read_text('utf-8')
assert '5 waves played' in log and 'continue restored chapter ending' in log
assert 'fresh process loaded chapter ending' in (good('continueTest')/'chapter.log').read_text('utf-8')
assert 'all nine road interactions' in (good('checks')/'chapter.log').read_text('utf-8')
assert len(json.loads((good('chapterUITest')/'ui-checks.json').read_bytes()))>=10
movies=sorted((r/'review').glob('*.mp4'))
assert len(movies)==7
for path in movies:
 subprocess.run([imageio_ffmpeg.get_ffmpeg_exe(),'-v','error','-i',str(path),'-map','0:v:0','-frames:v','2','-f','null','-'],check=True)
reviewed=[good(i) for i in ['paceOld','paceFinal','filmFinal','routeHD','campaignTest','continueTest','checks','chapterUITest','chapter']]
# Include Windows foreground tests, preserving partial captures and their exact traces.
reviewed+=sorted((r/'evidence').glob('inputLive-*'))
native=[p for d in reviewed for p in d.glob('*.tga')]
with (r/'NATIVE_SHA256.csv').open('w',encoding='utf-8-sig',newline='') as f:
 w=csv.writer(f);w.writerow(['frame','SHA256'])
 for p in sorted(native):w.writerow([p.relative_to(r).as_posix(),sha(p)])
files=[p for p in r.iterdir() if p.is_file() and p.suffix.lower() in {'.lua','.py','.ps1','.csv','.json','.md'} and p.name not in {'FILES_SHA256.csv','camera-state.json','chapter-state.json','battle-state.json'}]
files+=list((r/'motion').glob('*'))+list((r/'review').glob('*'))
files +=[p for d in reviewed for p in d.iterdir() if p.suffix in {'.log','.csv','.json','.txt'}]
with (r/'FILES_SHA256.csv').open('w',encoding='utf-8-sig',newline='') as f:
 w=csv.writer(f);w.writerow(['file','bytes','SHA256'])
 for p in sorted(set(files)):
  if p.is_file():w.writerow([p.relative_to(r).as_posix(),p.stat().st_size,sha(p)])
print(len(base),'R1 files unchanged,',len(native),'native frames hashed,',len(movies),'decodable silent review films')
