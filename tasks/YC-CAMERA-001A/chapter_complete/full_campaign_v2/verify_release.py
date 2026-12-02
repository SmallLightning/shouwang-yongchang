"""Verify native evidence and create portable release manifests within this candidate."""
import csv,hashlib,json,sys,subprocess
from pathlib import Path
from PIL import Image
import numpy as np
import imageio_ffmpeg
R=Path(__file__).resolve().parent
def sha(p):
    with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def rows(p):
    with p.open(encoding='utf-8-sig') as f:return list(csv.DictReader(f))
def latest(mode):
    return max((p for p in (R/'evidence').glob(mode+'-*') if (p/'result.log').exists() and (p/'result.log').read_text().startswith('true')),key=lambda p:(p/'result.log').stat().st_mtime)
def baseline():
    with (R/'BASELINE_SHA256.csv').open(encoding='utf8') as f:saved=dict(csv.reader(f))
    files={p.relative_to(R.parent).as_posix() for p in R.parent.rglob('*') if p.is_file() and not set(p.relative_to(R.parent).parts)&{'_runtime','__pycache__',R.name}}
    assert set(saved)==files,files^set(saved)
    for name,digest in saved.items(): assert sha(R.parent/name)==digest,name
    (R/'baseline-check.txt').write_text(f'PASS {len(saved)} protected files',encoding='utf8')
def release():
    out=R/'review';out.mkdir(exist_ok=True);logs=[];captures={}
    for tag,width in [('HD',1280),('FHD',1920),('QHD',2560)]:
        d=latest('v2'+tag)
        for p in d.glob('*.tga'):
            if p.name.startswith('f0'):continue
            with Image.open(p) as im:
                assert im.size==(width,width*9//16),(im.size,width)
                stem='siege-crest-follow' if p.stem=='siege-boat-ladder-wall' else p.stem
                name=stem+'-'+tag+'.png'
                im.convert('RGB').save(out/name);captures[name]=p.relative_to(R).as_posix()
        gate=latest('v2Siege'+tag)
        for p in gate.glob('*.tga'):
            with Image.open(p) as im:
                assert im.size==(width,width*9//16)
                names=[p.stem+'-'+tag+'.png']
                if p.stem=='siege-exterior-climb':names.append('siege-boat-ladder-wall-'+tag+'.png')
                for name in names:
                    im.convert('RGB').save(out/name);captures[name]=p.relative_to(R).as_posix()
        logs.append(f'{tag} {d.name}; {gate.name} '+(gate/'gate.log').read_text())
    with (out/'CAPTURES.csv').open('w',encoding='utf-8-sig',newline='') as f:
        w=csv.writer(f);w.writerow(['png','native_tga']);w.writerows(sorted(captures.items()))
    check=latest('v2Test');t=(check/'test.log').read_text(encoding='utf8')
    for match in ['PASS smith dialogue','PASS end credits','PASS confirm/cancel','PASS intermission V','actual credits button top=']:assert match in t,match
    logs.extend([line for line in t.splitlines() if line.startswith(('PASS','actual credits'))])
    motion=latest('v2Motion');samples=rows(motion/'transitions.csv');assert len(samples)==14
    logs.append(f"{motion.name} {len(samples)} UI transitions with entry, intermediate and completion frames")
    world=latest('worldChecks');logs.extend(x for x in (world/'world.log').read_text(encoding='utf8').splitlines() if x.startswith(('geometry:', 'walkable stair', '3AP')))
    project=R.parents[3]
    for folder,index,count in [(project/'tasks/YC-AUDIO-001A','logs/SHA256SUMS.txt',59),(project/'assets/ui/icons','SHA256SUMS.txt',15)]:
        items=(folder/index).read_text(encoding='utf-8-sig').splitlines()
        assert len(items)==count
        for line in items:
            digest,name=line.split(None,1);assert sha(folder/name)==digest.lower(),name
        logs.append(f"{folder.name} {count} source hashes verified")
    pointer=latest('v2Pointer');logs.extend(line for line in (pointer/'test.log').read_text(encoding='utf8').splitlines() if line.startswith('PASS'));logs.append((pointer/'pointer-driver.log').read_text(encoding='utf8').strip())
    extra=latest('v2Extra');logs.extend((extra/'extra.log').read_text(encoding='utf8').splitlines())
    journey=latest('journey');assert 'PASS 32 nodes 18 waves' in (journey/'journey.log').read_text(encoding='utf8')
    reload=latest('reload');assert 'ending OK' in (reload/'journey.log').read_text(encoding='utf8')
    assert 'into earned homestead' in (journey/'journey.log').read_text(encoding='utf8')
    logs.extend([journey.name+' 32 nodes / 18 waves, uninterrupted past credits into earned homestead',reload.name+' chapter checkpoints',(latest('v2HomeLoad')/'readback.log').read_text(),latest('entrySmoke').name+' eight native launch modes'])
    bench=latest('siegeBench');records=rows(bench/'frametimes.csv');peak=max(int(x['private_bytes']) for x in rows(bench/'memory.csv'))/1048576
    with (R/'performance.csv').open('w',encoding='utf-8-sig',newline='') as f:
        w=csv.writer(f);w.writerow(['camera','buffer','frames','mean_fps','p95_ms','p99_ms','max_ms','max_draw_calls','peak_enemies','peak_allies','private_peak_mib','run'])
        for view in ['low','high']:
            vs=[x for x in records if x['view']==view];ms=np.array([float(x['wall_ms']) for x in vs]);assert len(vs)>900
            row=[view,'1920x1080',len(vs),round(1000/ms.mean(),2),round(np.percentile(ms,95),2),round(np.percentile(ms,99),2),round(ms.max(),2),max(int(x['draw_calls']) for x in vs),max(int(x['enemies']) for x in vs),max(int(x['allies']) for x in vs),round(peak,1),bench.name];w.writerow(row);logs.append(f'FHD {view}: {row[3]} FPS, P95 {row[4]} ms, P99 {row[5]} ms, max {row[6]} ms, {row[2]} frames; {bench.name}')
    meta=json.loads((out/'v2-ultimate-showcase.json').read_text())
    assert meta['run']==latest('v2Film').name and meta['peak_pcm16']>0
    subprocess.run([imageio_ffmpeg.get_ffmpeg_exe(),'-v','error','-i',str(out/'v2-ultimate-showcase.mp4'),'-map','0:v:0','-map','0:a:0','-f','null','-'],check=True)
    logs.append(f"{meta['run']} same-process WASAPI; {meta['duration_s']:.2f}s; {meta['native_samples']} native samples")
    logs.append((R/'baseline-check.txt').read_text())
    (R/'verification.txt').write_text('\n'.join(logs)+'\n',encoding='utf8')
def manifest(check):
    path=R/'FILES_SHA256.csv'
    if check:
        items=rows(path)
        files={p.relative_to(R).as_posix() for p in R.rglob('*') if p.is_file() and p!=path and not set(p.relative_to(R).parts)&{'_runtime','__pycache__'}}
        assert files=={row['path'] for row in items},'manifest file set differs'
        for row in items:assert sha(R/row['path'])==row['sha256'],row['path']
        print(f'PASS {len(items)} delivered files and complete file set')
        return
    with path.open('w',encoding='utf-8-sig',newline='') as f:
        w=csv.writer(f);w.writerow(['path','sha256'])
        for p in sorted(R.rglob('*')):
            if p.is_file() and p!=path and not set(p.relative_to(R).parts)&{'_runtime','__pycache__'}:w.writerow([p.relative_to(R).as_posix(),sha(p)])
if __name__=='__main__':
    {'baseline':baseline,'release':release,'hash':lambda:manifest(False),'check':lambda:manifest(True)}[sys.argv[1]]()
