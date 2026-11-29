"""Publish the most recent successful R8 native runs and verify their artifacts."""
import csv
import json
import re
import subprocess
import sys
import wave

from PIL import Image
import imageio_ffmpeg
from package_review import R, A, latest, rows, write, sha, performance, hashes

def publish():
    results = []
    def record(line):
        results.append(line)
        print(line)
    review = R / 'review'
    review.mkdir(exist_ok=True)
    for mode, token, filename in [('campaignTest','5 waves played','chapter.log'),
                                 ('continueTest','fresh process loaded chapter ending','chapter.log'),
                                 ('checks','all nine road interactions','chapter.log'),
                                 ('rulesAudit','eight lifecycle cycles','rules.log')]:
        path = latest(mode)
        text = (path / filename).read_text(encoding='utf8')
        assert token in text, (mode, token)
        if mode=='continueTest':assert 'and guide flag' in text
        if mode=='rulesAudit':assert 'tutorial skip persisted on disk and after post-report rewind' in text and 'receipt uses inventory deltas' in text
        if mode == 'campaignTest':
            assert set(map(int,re.findall(r'day [123] step (\d+)', text))) == set(range(1,15))
            seconds = list(map(float,re.findall(r'wave_duration \d/\d ([\d.]+)',text)))
            assert len(seconds)==5 and all(35<=s<=55 for s in seconds)
            assert 'report accepted -> chapter day 2' in text and 'report accepted -> chapter day 3' in text
            record('PASS 14 story steps / 5 played waves '+str(seconds))
        record(f'PASS {mode} {path.name}')
    samples = []
    for tag, width in [('HD',1280),('FHD',1920),('QHD',2560)]:
        path = latest('review'+tag)
        text = (path/'chapter.log').read_text(encoding='utf8')
        for token in ['future memory 18 actors; 2 pooled volleys x 12','reverse verified','compass ','live contact zone=','passed native icon, tutorial, map fold']:
            assert token in text,(tag,token)
        native=list(path.glob('ui-*.tga'))+[path/'prologue-battle.tga']
        expected={'prologue-battle','ui-hud-bagua-icons','ui-toast-redesign','ui-inventory-icons','ui-battle-tutorial','ui-battle-3d-toggle','ui-battle-squad-focus','ui-battle-live','ui-battle-board-icons','ui-battle-tutorial-02','ui-battle-tutorial-03','ui-inventory-carry'}
        assert expected=={p.stem for p in native},(tag,expected-{p.stem for p in native})
        for raw in native:
            suffix = '' if tag=='FHD' else '-'+tag
            out = review/(raw.stem+suffix+'.png')
            with Image.open(raw) as im:
                assert im.size == (width,width*9//16)
                rgb=im.convert('RGB')
                assert max(b-a for a,b in rgb.getextrema())>65, ('empty render',raw)
                rgb.save(out)
                with Image.open(out) as png:assert rgb.tobytes()==png.tobytes()
        for item in rows(path/'viewport.csv'):
            samples.append([path.name]+list(item.values()))
        record(f'PASS {tag} {path.name} {len(native)} native images')
    write('viewport_checks.csv',['run']+list(rows(path/'viewport.csv')[0]),samples)
    performance()
    for row in rows(R/'performance.csv'):record('PERF '+str(row))
    iconroot=R.parents[3]/'assets/ui/icons'
    icons=rows(R/'ICON_SOURCES.csv');assert len(icons)==15
    for item in icons:
        path=iconroot/item['filename'];assert sha(path)==item['sha256']
        with Image.open(path) as im:assert im.size==(64,64) and im.mode=='RGBA'
    record('PASS 15 authoritative RGBA icons and hashes')
    import numpy as np
    prof=latest('reviewFHD')/'prologue-frames.csv'
    if prof.exists():
        q=rows(prof);ms=np.array([float(x['wall_ms']) for x in q]);assert len(ms)>90
        record(f'PROLOGUE FHD samples={len(ms)} fps={1000/ms.mean():.2f} p95_ms={np.percentile(ms,95):.3f} peak_draw_calls={max(int(x["draw_calls"]) for x in q)}')
    sounds=0
    for line in (A/'logs/SHA256SUMS.txt').read_text(encoding='utf-8-sig').splitlines():
        expected, relative=line.split(None,1)
        if relative.endswith('.wav') and 'archive/' not in relative:
            file=A/relative
            assert sha(file)==expected.lower()
            with wave.open(str(file)) as wav:assert wav.getsampwidth()==2 and wav.getframerate()==48000
            sounds+=1
    assert sounds==59
    record('PASS audio v0.2.1 59/59 SHA256 and PCM format')
    meta=json.loads((review/'r8-grand-showcase.json').read_text())
    assert meta['run']==latest('reviewFilm').name and meta['peak_pcm16']>0
    subprocess.run([imageio_ffmpeg.get_ffmpeg_exe(),'-loglevel','error','-i',str(review/'r8-grand-showcase.mp4'),'-map','0:v:0','-map','0:a:0','-f','null','-'],check=True)
    record('PASS decoded native video and PID-specific WASAPI audio '+str(meta))
    baseline=(R/'baseline-verification.txt').read_text(encoding='utf-8-sig').strip()
    assert re.fullmatch(r'protected \d+',baseline)
    record('PASS R1-R7 '+baseline)
    (R/'verification.txt').write_text('\n'.join(results)+'\n',encoding='utf8')
if __name__=='__main__':
    if sys.argv[-1]=='hash':hashes()
    else:publish()
