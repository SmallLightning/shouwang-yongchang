from pathlib import Path
import csv,json,subprocess,sys
from collections import Counter
import imageio_ffmpeg
from inventory import R,digest
from delivery import latest,rows
ffmpeg=imageio_ffmpeg.get_ffmpeg_exe()
output=[]
def ok(message):print(message,flush=True);output.append(message)
for mode in ('paceTiming','campaignTest','continueTest','checks','chapterUITest','filmFinal','worldFilm','combatFilm','combatAudit','rulesAudit','cueAudit','soundAudit','hotAudit','entryAudit'):
    d=latest(mode);assert (d/'result.log').read_text().startswith('true')
    ok(f'{mode} PASS {d.name}')
assert len(json.loads((latest('chapterUITest')/'ui-checks.json').read_text(encoding='utf-8')))==11
ok('Antigravity browser to Dora 11 checks')
for name,mode in [('01-prologue-waking','filmFinal'),('02-riverside-hall','worldFilm'),('03-three-waves','combatFilm')]:
    movie=R/'review'/(name+'.mp4')
    info=json.loads(movie.with_suffix('.json').read_text())
    assert info['run']==latest(mode).name and info['peak_pcm16']>0
    result=subprocess.run([ffmpeg,'-v','error','-i',str(movie),'-map','0:v:0','-map','0:a:0','-f','null','-'],capture_output=True)
    assert result.returncode==0 and not result.stderr,result.stderr
    ok(f'{name} decoded video and audio; native {info["native_samples"]} frames, {info["duration_s"]:.2f}s, PCM peak {info["peak_pcm16"]}')
assets=[r for r in rows(R/'AUDIO_CUE_PLACEMENT.csv') if r['record_type']=='asset']
assert len(assets)==53 and len(set(r['cue_id'] for r in assets))==53
counts=dict(Counter(r['playback_status'] for r in assets));ok('Audio catalog '+str(counts))
for row in assets:
    if row['playback_status']=='playback_verified':assert row['native_evidence'] and (R/row['native_evidence'].split(' | ')[0]).is_file()
r=subprocess.run([sys.executable,str(R/'inventory.py'),'verify'],check=True,capture_output=True,text=True)
ok(r.stdout.strip())
(R/'verification.txt').write_text('\n'.join(output)+'\n',encoding='utf-8')
