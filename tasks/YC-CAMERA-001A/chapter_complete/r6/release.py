"""Package verified native frames and reproducible measurements for R6."""
from pathlib import Path
import csv, json, re, hashlib, subprocess, sys, wave
from PIL import Image
from package_review import R, A, latest, rows, write, performance, hashes
import imageio_ffmpeg

def publish():
    evidence=[]
    def record(text): evidence.append(text); print(text)
    for mode,token in [('campaignTest','5 waves played'),('continueTest','fresh process loaded chapter ending'),
                       ('checks','all nine road interactions'),('rulesAudit','eight lifecycle cycles'),
                       ('settingsAudit','saved/reloaded independent three audio controls')]:
        p=latest(mode)
        log=next(p.glob({'rulesAudit':'rules.log','settingsAudit':'settings.log'}.get(mode,'chapter.log'))).read_text(encoding='utf-8')
        assert token in log,mode
        if mode=='campaignTest':
            assert set(map(int,re.findall(r'day [123] step (\d+)',log)))==set(range(1,15))
            waves=re.findall(r'wave_duration (\d+)/(\d+) ([\d.]+)',log)
            assert len(waves)==5 and all(35<=float(w[2])<=55 for w in waves)
            write('wave_durations.csv',['chapter_encounter_wave','encounter_waves','simulation_seconds'],waves)
            record('Actual encounter simulation seconds: '+', '.join(w[2] for w in waves))
        record('PASS '+mode+' '+p.name)
    metrics=[]
    for label,w in [('HD',1280),('FHD',1920),('QHD',2560)]:
        p=latest('review'+label); types=latest('type'+label)
        log=(p/'chapter.log').read_text(encoding='utf-8')
        for key in ('region 王氏宗祠','region 内弯码头','confirmed melee hit:', 'clipSpeed 0','calendar stamp day=2','orbit held','talk contiguous frames'):
            assert key in log,(p,key)
        if label=='FHD':
            assert 'native material flash and health bar visible at actual hit' in log
        assert '16 camera-relative walks' in (types/'audit.log').read_text(encoding='utf-8')
        for line in rows(types/'items.csv'):
            assert float(line['outer_max_error_px'])<.06 and float(line['glyph_height_px'])>0
            metrics.append([types.name]+list(line.values()))
        files={f.name:f for f in p.glob('ui-*.tga')};files.update({f.name:f for f in types.glob('ui-*.tga') if f.name not in ('ui-battle-deploy.tga','ui-battle-live.tga')})
        day=latest('day'+label)
        assert 'measured day 3' in (day/'calendar.log').read_text(encoding='utf-8')
        files.update({f.name:f for f in day.glob('ui-*.tga')})
        for name,source in files.items():
            suffix='' if label=='FHD' else '-'+label
            output=R/'review'/(source.stem+suffix+'.png')
            with Image.open(source) as frame:
                assert frame.size==(w,9*w//16)
                rgb=frame.convert('RGB');rgb.save(output)
                with Image.open(output) as png:assert png.tobytes()==rgb.tobytes()
        record(f'PASS {w}x{w*9//16} native RGB PNG {len(files)}, {p.name}, {types.name}')
    write('viewport_checks.csv',['run']+list(rows(latest('typeHD')/'items.csv')[0]),metrics)
    record(f'PASS {len(metrics)} item/stepped frame measurements')
    performance()
    for v in rows(R/'performance.csv'):record('PERFORMANCE '+str(v))
    from inventory import sha
    count=0
    for line in (A/'logs/SHA256SUMS.txt').read_text(encoding='utf-8-sig').splitlines():
        digest,path=line.split(None,1)
        if path.endswith('.wav') and 'archive/' not in path:
            assert sha(A/path)==digest.lower()
            with wave.open(str(A/path)) as f:assert f.getsampwidth()==2 and f.getframerate()==48000
            count+=1
    assert count==59
    record('PASS 59/59 original audio hashes and formats')
    meta=json.loads((R/'review/r6-polish-showcase.json').read_text())
    assert meta['peak_pcm16']>0 and meta['run']==latest('reviewFilm').name
    subprocess.run([imageio_ffmpeg.get_ffmpeg_exe(),'-loglevel','error','-i',str(R/'review/r6-polish-showcase.mp4'),'-map','0:v:0','-map','0:a:0','-f','null','-'],check=True)
    record('PASS PID-specific loopback and timestamped native video '+str(meta))
    base=(R/'baseline-verification.txt').read_text(encoding='utf-8-sig').strip()
    assert re.fullmatch(r'protected \d+',base);record('PASS '+base)
    (R/'verification.txt').write_text('\n'.join(evidence)+'\n',encoding='utf-8')
if __name__=='__main__':
    if sys.argv[-1]=='hash':hashes()
    else:publish()
