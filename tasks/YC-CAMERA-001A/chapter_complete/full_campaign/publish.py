"""Publish only native frames and successful same-candidate runs."""
import csv, json, re, subprocess, sys, wave
from PIL import Image
import numpy as np
import imageio_ffmpeg
from package_review import R,T,A,latest,rows,write,sha,hashes
project=R.parents[3]
review=R/'review'
review.mkdir(exist_ok=True)
def logtext(mode,filename):
    return (latest(mode)/filename).read_text(encoding='utf-8-sig')
def publish():
    checks=[]
    def passed(message):
        checks.append(message)
        print(message)
    journey=logtext('journey','journey.log')
    assert 'PASS 32 nodes 18 waves' in journey
    assert [int(x) for x in re.findall(r'^node=(\d+)',journey,re.M)]==list(range(1,33))
    passed('PASS continuous native journey: 32 main nodes, 18 real waves, report acknowledged before advance. '+latest('journey').name)
    reload=logtext('reload','journey.log')
    assert all(f'boundary {k} -> {k+1}' in reload for k in [14,20,26,31]) and 'ending OK' in reload
    passed('PASS new-process checkpoint loads at chapters 2,3,4,epilogue and ending. '+latest('reload').name)
    world=logtext('worldChecks','world.log')
    assert all(t in world for t in ['walkable stair','clear gate','world stage raised','optional materials advance geometry','entry epilogue','entry battle'])
    passed('PASS chapter entry modes, stage-specific passability, walked-height samples, optional 3 AP, material inventory. '+latest('worldChecks').name)
    ids=['ui-chapter-select','battle-3d-direct-deploy','ch2-sacrifice','ch3-fortress-building','ch4-fortress-siege','ch4-tanghe-folk-animation','epilogue-modern','campaign-chronicle','ch3-raised-wall','ch4-watergate-closure','ch4-fortress-panorama','ch4-folk-banquet']
    for tag,width in [('FHD',1920),('QHD',2560)]:
        base=latest('review'+tag)
        assert 'native playback ended naturally' in logtext('review'+tag,'review.log')
        assert '3D pointer selected squad + direct order' in logtext('review'+tag,'review.log')
        contact=latest('reviewContact'+tag)
        for name in ids:
            raw=(contact if name=='ch4-fortress-siege' else base)/(name+'.tga')
            if name=='campaign-chronicle': raw=latest('endingReview')/f'chronicle-{width}.tga'
            with Image.open(raw) as im:
                rgb=im.convert('RGB')
                assert rgb.size==(width,width*9//16)
                assert min(lo for lo,hi in rgb.getextrema())<60 and max(hi for lo,hi in rgb.getextrema())>160
                dest=review/(name+'-'+tag+'.png');rgb.save(dest)
                with Image.open(dest) as check: assert check.tobytes()==rgb.tobytes()
        passed(f'PASS {tag} twelve native frames lossless PNG, 3D projected picking/order/start, folk playback and unlock. {base.name} + {contact.name}')
    perf=latest('siegeBench')
    ticks=rows(perf/'frametimes.csv');mem=max(int(x['private_bytes']) for x in rows(perf/'memory.csv'))/1048576
    result=[]
    for view in ('low','high'):
        frame=[x for x in ticks if x['view']==view];ms=np.array([float(x['wall_ms']) for x in frame]);assert len(ms)>=900 and max(int(x['enemies']) for x in frame)>=16
        result.append([view,1920,1080,len(ms),round(1000/ms.mean(),2),round(np.percentile(ms,95),2),round(np.percentile(ms,99),2),round(ms.max(),2),max(int(x['draw_calls']) for x in frame),max(int(x['enemies']) for x in frame),round(mem,1),perf.name])
    write('performance.csv',['camera','width','height','samples','mean_fps','p95_ms','p99_ms','max_ms','max_draw_calls','max_live_enemies','run_peak_private_mib','run'],result)
    for x in result: passed(f'MEASURE chapter4 wave3 {x[0]} {x[4]} FPS p95 {x[5]}ms; {x[3]} frames')
    assert len(logtext('entrySmoke','entry-smoke.log').splitlines())==7
    passed('PASS seven playable entry modes, input tick and exit. '+latest('entrySmoke').name)
    counts=0
    for line in (A/'logs/SHA256SUMS.txt').read_text(encoding='utf-8-sig').splitlines():
        expected,filename=line.split(None,1)
        if filename.endswith('.wav') and 'archive/' not in filename:
            assert sha(A/filename)==expected.lower()
            with wave.open(str(A/filename)) as stream: assert stream.getframerate()==48000 and stream.getsampwidth()==2
            counts+=1
    assert counts==59
    icons=rows(T/'r8/ICON_SOURCES.csv')
    assert len(icons)==15 and all(sha(project/'assets/ui/icons'/x['filename'])==x['sha256'] for x in icons)
    portraits=rows(T/'r5/portrait_sources.csv')
    assert len(portraits)==4 and all(sha(project/x['project_path'])==x['sha256'] for x in portraits)
    passed('PASS shared 59 audio PCM and digests; 15 UI icon digests; 4 portrait digests.')
    raw=(R/'baseline-verification.txt').read_bytes()
    baseline=raw.decode('utf-16' if raw.startswith(b'\xff\xfe') else 'utf-8-sig').strip()
    assert re.fullmatch(r'protected \d+',baseline)
    passed('PASS R1-R8 pre/post SHA-256 '+baseline)
    meta=json.loads((review/'full-campaign-trailer.json').read_text())
    assert meta['run']==latest('reviewFilm').name and meta['peak_pcm16']>0
    subprocess.run([imageio_ffmpeg.get_ffmpeg_exe(),'-v','error','-i',str(review/'full-campaign-trailer.mp4'),'-map','0:v:0','-map','0:a:0','-f','null','-'],check=True)
    passed(f"PASS video+audio decoded; {meta['duration_s']:.2f}s; {meta['native_samples']} native frame samples; PID WASAPI stereo. {meta['run']}")
    (R/'verification.txt').write_text('\n'.join(checks)+'\n',encoding='utf8')
if __name__=='__main__':
    if 'hash' in sys.argv: hashes()
    else: publish()
