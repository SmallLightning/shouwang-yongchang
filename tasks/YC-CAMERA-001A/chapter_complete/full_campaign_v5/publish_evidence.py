"""Summarize successful native runs and prepare explicitly labelled review plates."""
import csv, hashlib, math, statistics, sys
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont
root=Path(__file__).resolve().parent
out=root/'review'
out.mkdir(exist_ok=True)
project=root.parents[3]
def latest(mode):
    runs=sorted((p for p in (root/'evidence').glob(mode+'-*') if (p/'result.log').is_file() and not (p/'interruption.txt').exists()),key=lambda p:(p/'result.log').stat().st_mtime,reverse=True)
    return next(p for p in runs if (p/'result.log').is_file() and (p/'result.log').read_text().startswith('true'))
def hash_file(p):
    with p.open('rb') as f: return hashlib.file_digest(f,'sha256').hexdigest()
def release_hashes():
    with (root/'FILES_SHA256.csv').open('w',encoding='utf-8-sig',newline='') as f:
        w=csv.writer(f);w.writerow(['path','bytes','sha256'])
        for p in sorted(root.rglob('*')):
            if not p.is_file() or {'_runtime','__pycache__'}.intersection(p.relative_to(root).parts) or p.name=='FILES_SHA256.csv' or (len(p.relative_to(root).parts)==1 and p.suffix=='.sav'):continue
            w.writerow([p.relative_to(root).as_posix(),p.stat().st_size,hash_file(p)])
if sys.argv[-1]=='hash':
    release_hashes();sys.exit()
sources={}
for label,folder,manifest in [
 ('音频',project/'tasks/YC-AUDIO-001A','logs/SHA256SUMS.txt'),
 ('图标',project/'assets/ui/icons','SHA256SUMS.txt'),
 ('图册与印章',project/'assets/ui/illustrations','SHA256SUMS.txt')]:
    counted=0
    for line in (folder/manifest).read_text(encoding='utf-8-sig').splitlines():
        if not line.strip():continue
        digest,name=line.strip().split(maxsplit=1);name=name.strip('* ')
        if not name.endswith('.wav' if label=='音频' else '.png') or 'preview' in name:continue
        assert digest.lower()==hash_file(folder/name),name
        counted+=1
    sources[label]=counted
assert list(sources.values())==[59,15,10],sources
q=latest('v5QHD')
frames={}
for p in q.glob('*.tga'):
    with Image.open(p) as im:
        assert im.size==(2560,1440)
        im=im.convert('RGB')
        im.save(out/(p.stem+'-native-QHD.png'))
        frames[p.stem]=im.copy()
for p in latest('v5Geometry').glob('*.tga'):
    with Image.open(p) as im:
        assert im.size==(2560,1440)
        im.convert('RGB').save(out/(p.stem+'-native-QHD.png'))
frames['spotlight'].save(out/'v5-spotlight-tutorial-QHD.png')
font=ImageFont.truetype('C:/Windows/Fonts/msyh.ttc',29)
groups=[
 ('v5-formation-and-arrows-QHD',[('formation','军务 · 乡勇营混编'),('war-map','陆路、水岸与城墙哨报'),('zone-signals','主堡门 · 观察与派遣'),('horizon','城外地形')]),
 ('v5-duel-and-waterwalk-QHD',[('duel','决战 · 近身应战'),('waterwalk','河面 · 踏水滑步')]),
 ('v5-jade-converge-and-saves-QHD',[('jade','残时玉汇聚'),('saves','五个独立存档位'),('settlement','乡防纪事'),('codex','典籍插图')])]
for filename,panels in groups:
    canvas=Image.new('RGB',(2560,1440),'#282622');draw=ImageDraw.Draw(canvas)
    for i,(key,caption) in enumerate(panels):
        if key not in frames:continue
        size=(1280,720);im=frames[key].resize(size, Image.Resampling.LANCZOS)
        x,y=(i%2)*1280,(i//2)*720 if len(panels)>2 else 360
        canvas.paste(im,(x,y));draw.rectangle([x,y,x+len(caption)*32+52,y+52],fill='#302923');draw.text((x+18,y+4),caption,font=font,fill='#f4e8cc')
    canvas.save(out/(filename+'.png'))
# The folded frame is saved from the ordinary battle entry immediately before its start click.
def input_runs(mode):
    return sorted((p for p in (root/'evidence').glob(mode+'-*') if (p/'os-input.log').exists()
                   and (p/'result.log').exists() and (p/'result.log').read_text().startswith('true')
                   and 'PASS' in (p/'os-input.log').read_text(encoding='utf8')
                   and 'Traceback' not in (p/'os-input.log').read_text(encoding='utf8')),
                  key=lambda p:p.stat().st_mtime,reverse=True)

direct=next(p for p in input_runs('battle') if 'client 2560x1440' in (p/'os-input.log').read_text(encoding='utf8'))
with Image.open(direct/'battle-folded.tga') as im:
    assert im.size==(2560,1440)
    im.convert('RGB').save(out/'v5fix-battle-folded-and-multistack-QHD.png')
frames['formation'].save(out/'v5fix-hoi4-designer-QHD.png')
plate=Image.new('RGB',(2560,1440))
for i,key in enumerate(['jade-lotus','field-edge']):
    plate.paste(frames[key].crop((640,0,1920,1440)),(1280*i,0))
plate.save(out/'v5fix-jade-prop-and-horizon-QHD.png')
bench=latest('v5Perf')
dense=latest('v5Dense')
with (root/'performance.csv').open('w',encoding='utf-8-sig',newline='') as f:
    w=csv.writer(f);w.writerow(['native_run','resolution','camera','frames','mean_FPS','p95_ms','p99_ms','max_ms','peak_alive','max_in_camera_frustum','peak_draw_calls','process_peak_working_MiB'])
    for run,view in [(bench,'low'),(bench,'high'),(dense,'dense-low')]:
        with (run/'frametimes.csv').open() as source:
            sample=[r for r in csv.DictReader(source) if r['view']==view]
        if view=='dense-low':
            sample=[r for r in sample if int(r['inside_camera_frustum'])>=65 and int(r['enemies'])+int(r['allies'])>=100]
            assert len(sample)>=240
        times=sorted(float(r['wall_ms']) for r in sample)
        with (run/'memory.csv').open(encoding='utf-8-sig') as source:
            peak_mib=max(int(m['working_bytes']) for m in csv.DictReader(source))/1048576
        w.writerow([run.name,'1920x1080',view,len(times),round(1000/statistics.mean(times),2),
                    round(times[math.ceil(.95*len(times))-1],2),round(times[math.ceil(.99*len(times))-1],2),round(times[-1],2),
                    max(int(r['allies'])+int(r['enemies']) for r in sample),max(int(r['inside_camera_frustum']) for r in sample),
                    max(int(r['draw_calls']) for r in sample),round(peak_mib,1)])
lines=[f'{label} SHA-256 {n}/{n}' for label,n in sources.items()]
for mode,log in [('journey','journey.log'),('reload','journey.log'),('v5QHD','run.log'),('v5Load','run.log'),('v5Dispatch','run.log'),('v5Film','journey.log'),('v5Perf','benchmark.log'),('entrySmoke','entry-smoke.log'),('v5Checks','run.log'),('v5Details','run.log'),('v5Geometry','run.log')]:
    try:run=latest(mode)
    except StopIteration:
        lines.append(mode+' 未取得通过记录');continue
    lines.append(f'PASS {run.name} / {log}')
    lines.extend(s for s in (run/log).read_text(encoding='utf8').splitlines() if s.startswith(('PASS','fresh process','construction dispatch','market approach','framebuffer','continuous play entered','native effects','native particles')) or 'complete wave samples=' in s or 'active ship positions checked' in s or 'input loop 45 frames' in s)
film=latest('v5Film')
if (film/'archive-coverage.txt').exists():lines.append((film/'archive-coverage.txt').read_text(encoding='utf8').strip())
probe=latest('v5ArchiveCheck')
lines.append(f'PASS {probe.name} / archive.log: { (probe/"archive.log").read_text().strip() }')
lines.append('真人反馈精修复验 · 后台 Windows 独立桌面')
for mode in ['campaign','battle','chapter4']:
    for p in input_runs(mode):
        log=(p/'os-input.log').read_text(encoding='utf8')
        if 'Private Windows desktop confirmed' in log and 'resizable=False' in log:
            lines.append(p.name+' / os-input.log')
            lines.extend(log.splitlines()[1:])
lines.append('鼠标复验使用独立桌面 SDL 实际按下/抬起事件与显式客户区坐标，按当帧 ImGui 矩形及窗口边界命中。前台实体鼠标保留人工验证。')
second=latest('v5Second')
for stem in ('live-redeploy-slowmo','zone-capture-alert','key-prompt'):
    with Image.open(second/(stem+'.tga')) as im:
        assert im.size==(2560,1440)
        target='key-prompt-tutorial' if stem=='key-prompt' else stem
        im.convert('RGB').save(out/('v5fix2-'+target+'-QHD.png'))
lines.append(dense.name+' / '+(dense/'run.log').read_text(encoding='utf8'))
lines.append('V5 第二轮 · '+second.name+' / run.log')
lines.extend((second/'run.log').read_text(encoding='utf8').splitlines())
lines.append((root/'baseline-check.txt').read_text(encoding='utf8'))
(root/'verification.txt').write_text('\n'.join(lines)+'\n',encoding='utf8')
print(q.name,bench.name,sources)
