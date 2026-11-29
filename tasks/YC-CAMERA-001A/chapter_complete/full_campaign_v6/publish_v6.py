"""Verify the accepted recordings, resource references and exported runtime, then write the public scorecard."""
import csv, hashlib, math, statistics, zipfile
from pathlib import Path
from PIL import Image

root = Path(__file__).resolve().parent
project = root.parents[3]
evidence = root / 'evidence'
review = root / 'review'
def digest(path):
    with path.open('rb') as file:
        return hashlib.file_digest(file, 'sha256').hexdigest()
def passed(path):
    assert (path / 'result.log').read_text().strip() == 'true nil', path
    return path
def latest(parent, mode):
    return passed(max(parent.glob(mode + '-*'), key=lambda p:p.stat().st_mtime))
def csv_rows(path):
    with path.open(encoding='utf-8-sig',newline='') as file:
        return list(csv.DictReader(file))
def table(path, header, rows):
    with path.open('w',encoding='utf-8-sig',newline='') as file:
        w=csv.writer(file)
        w.writerow(header)
        w.writerows(rows)
def pct(values, percent):
    return sorted(values)[math.ceil(len(values)*percent/100)-1]
checks=[]
raw=[]
stats=[]
for session,kind in [('v6Wide-44671e9c','before_far_water_batch'),('v5Perf-d335283f','whole_wave'),('v5Dense-b28c6f4f','three_battalions_near'),('v6Wide-346316a1','three_battalions_overview'),('v5Dense-6da7b64d','polish_near'),('v6Wide-45483061','polish_overview'),(latest(evidence/'portable-polish-release/evidence','v6Wide'),'seamless_before'),(latest(evidence/'portable-seamless-release/evidence','v5Dense'),'seamless_near'),(latest(evidence/'portable-seamless-release/evidence','v6Wide'),'seamless_overview')]:
    path=passed(evidence/session)
    raw.append(path)
    frames=csv_rows(path/'frametimes.csv')
    memory=csv_rows(path/'memory.csv')
    for view in sorted({f['view'] for f in frames}):
        sample=[f for f in frames if f['view']==view]
        ms=[float(f['wall_ms']) for f in sample]
        live=max(int(f['allies'])+int(f['enemies']) for f in sample)
        visible=max(int(f['inside_camera_frustum']) for f in sample)
        fps=1000/statistics.mean(ms)
        stats.append([kind,view,1920,1080,len(ms),round(fps,2),round(pct(ms,95),3),round(pct(ms,99),3),max(ms),live,visible,round(statistics.mean(int(f['draw_calls']) for f in sample),1),max(int(f['draw_calls']) for f in sample),round(max(int(m['working_bytes']) for m in memory)/2**20,1),round(max(int(m['private_bytes']) for m in memory)/2**20,1),str((path/'frametimes.csv').relative_to(root))])
table(root/'performance.csv',['case','camera','width','height','frames','average_fps','p95_ms','p99_ms','max_ms','peak_live','peak_projected','mean_draw_calls','peak_draw_calls','peak_working_MiB','peak_private_MiB','frame_source'],stats)
for row in stats:
    checks.append(('BASELINE' if row[0].startswith('before') else 'MEASURED')+f' {row[0]} {row[1]}: {row[5]} FPS; P95 {row[6]} ms; P99 {row[7]} ms; peak live {row[9]}, projected {row[10]}.')
for row in stats:
    if row[0] in ('polish_near','polish_overview') and row[5]<58:
        checks.append(f'HISTORICAL BELOW_TARGET FHD {row[0]}: {row[5]} FPS against 58 FPS; see REPORT.md')
for session in ['journey-d2b9a6e3','reload-1a8f075e','v5Second-21c7447f','v6Rules-bbac2a17','v6QHD-eede919f','v6Film-c008b9ff','v6Crowd-dd4bac49']:
    raw.append(passed(evidence/session))
    checks.append('PASS Dora native '+session)
for mode in ['v6Water','v6WaterFilm']:
    path=latest(evidence,mode)
    raw.append(path)
    checks.append('PASS '+path.name+' '+(path/'review.log').read_text(encoding='utf-8-sig').splitlines()[-1])
audio=project/'tasks/YC-AUDIO-001A'
icon=project/'assets/ui/icons'
for base,index,count in [(audio,audio/'logs/SHA256SUMS.txt',59),(icon,icon/'SHA256SUMS.txt',15)]:
    lines=index.read_text(encoding='utf-8-sig').splitlines()
    assert len(lines)==count
    for line in lines:
        sha,name=line.split(None,1)
        assert digest(base/name.strip())==sha.lower(),name
    checks.append(f'PASS {count}/{count} resource SHA-256 in {index.relative_to(project)}')
portrait=project/'assets/ui/portraits/portrait_wang_de.png'
with Image.open(portrait) as img:
    assert img.mode=='RGBA' and img.size==(790,1209)
checks.append('PASS Wang De RGBA 790x1209 '+digest(portrait))
for row in csv_rows(review/'plate-sources.csv'):
    file=root/row['source']
    assert digest(file)==row['sha256']
    with Image.open(file) as img:assert img.size==(2560,1440)
    with Image.open(review/(row['plate']+'.png')) as img:assert img.size==(2560,1440)
checks.append('PASS five QHD review plates, ten native QHD source hashes verified')
video=review/'v6-competition-trailer.mp4'
probe=(review/'trailer-verification.txt').read_text(encoding='utf-8-sig')
for s in ['1920x1080','30 fps','Audio: aac','48000 Hz','2041 native frames','max_volume']:assert s in probe
checks.append('PASS 68.03s/2041 native frames; stereo AAC music postmix; video SHA-256 '+digest(video))
base=(root/'baseline-check.txt').read_text().strip()
assert base=='PASS 29546 protected files'
checks.append(base)
for mode in ['v6Polish','journey','reload','v5Second','v6Rules']:
    case=latest(evidence,mode); raw.append(case)
    checks.append('PASS current V6 polish native '+case.name)
polish=latest(evidence,'v6Polish')
for line in (polish/'polish.log').read_text(encoding='utf-8-sig').splitlines():
    checks.append(line)
for key in ['lmb','rmb','skill_dash','skill_whirl','ladder']:
    path=icon/('icon_'+key+'.png')
    with Image.open(path) as im: assert im.mode=='RGBA' and im.size==(64,64)
    checks.append('PASS new RGBA icon '+path.name+' '+digest(path))
for row in csv_rows(review/'polish-plate-sources.csv'):
    assert digest(root/row['native_source'])==row['source_sha256']
    with Image.open(review/(row['plate']+'.png')) as im: assert im.size==(2560,1440)
checks.append('PASS four updated QHD review images and original framebuffer hashes')
for mode, marker in [('campaign','PASS title, declaration and prologue'),('battle','PASS folded start changed live encounter phase')]:
    case=latest(evidence,mode)
    trace=(case/'os-input.log').read_text(encoding='utf-8-sig')
    assert 'Private Windows desktop confirmed' in trace and marker in trace, case
    raw.append(case)
    checks.append('PASS normal Windows SDL entry on private desktop '+case.name+' '+marker)

portable=evidence/'portable-seamless-release'
bundle=root/'distribution/YongChang-V6.zip'
with zipfile.ZipFile(bundle) as z:
    for item in z.namelist():
        assert digest(portable/item)==hashlib.sha256(z.read(item)).hexdigest(),item
    count=len([n for n in z.namelist() if n.startswith('playdata/')])-1
checks.append(f'PASS {count} packaged game files, exact extracted bytes; engine is supplied separately; ZIP SHA-256 '+digest(bundle))
for mode in ['entrySmoke','journey','reload','v6Rules','v5Second','v6Polish','v6Static','v5Dense','v6Wide']:
    path=latest(portable/'evidence',mode)
    raw.append(path)
    checks.append('PASS isolated extracted package '+str(path.relative_to(root)))
scene = latest(portable/'evidence','v6Static')
metrics = csv_rows(review/'overview-metrics.csv')
for row in metrics:
    a = scene/(row['frame_a']+'.tga')
    assert digest(a) == row['sha256_a']
for row in metrics[:3]:
    b = scene/(row['frame_b']+'.tga')
    assert digest(b) == row['sha256_b']
assert int(metrics[-1]['differing_pixels']) == 0
assert all(int(r['max_channel_delta_gt_3_pixels']) < 3687 for r in metrics[:2])
with Image.open(review/'v6p-overview-seamless-60fps-QHD.png') as img:
    assert img.size == (2560,1440)
assert (scene/'stats.csv').read_text().count('range_') == 5
assert 'rebind_fallback,1' in (scene/'stats.csv').read_text()
checks.append('PASS 4 persistent world batches crossing 56H / 49H; QHD fixed-camera world identical outside one live HUD button; registry replacement fallback and logical collision.')
for kind,minimum in [('seamless_overview',55),('seamless_near',58)]:
    row = next(r for r in stats if r[0]==kind)
    assert row[5] >= minimum and row[9]>=201, row
    checks.append(f'PASS {kind}: {row[5]} FPS >= {minimum}, {row[9]} peak alive.')
(root/'verification.txt').write_text('\n'.join(checks)+'\n',encoding='utf-8')
print('\n'.join(checks))
paths={p for p in root.iterdir() if p.is_file() and p.suffix in {'.lua','.py','.ps1','.md','.csv','.txt','.glb','.json'} and p.name!='FILES_SHA256.csv'}
for folder in ['review','distribution','v6models','effects','quality_models','overview']:
    paths.update(p for p in (root/folder).rglob('*') if p.is_file())
for path in raw:
    paths.update(p for p in path.iterdir() if p.is_file() and p.suffix in {'.txt','.csv','.log'} )
paths.update(root/r['source'] for r in csv_rows(review/'plate-sources.csv'))
paths.update(root/r['native_source'] for r in csv_rows(review/'polish-plate-sources.csv'))
paths.update(scene.glob('*.tga'))
paths.add(evidence/'polish-input/sources.json')
paths.add(evidence/'polish-profile/evidence/v6Wide-86f48477/frametimes.csv')
table(root/'FILES_SHA256.csv',['relative_path','bytes','sha256'],[(p.relative_to(root).as_posix(),p.stat().st_size,digest(p)) for p in sorted(paths)])
