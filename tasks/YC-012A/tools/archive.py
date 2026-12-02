"""Archive successful Dora runs with their true framebuffer, timestamps and raw per-frame data."""
from pathlib import Path
import argparse, csv, hashlib, json, re, gzip, shutil, statistics
from PIL import Image

ROOT=Path(__file__).resolve().parents[1]
def digest(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def percentile(values,q):
    vals=sorted(values);idx=(len(vals)-1)*q;a=int(idx)
    return vals[a]+(vals[min(a+1,len(vals)-1)]-vals[a])*(idx-a)
def archive(names):
    target=ROOT/'evidence';target.mkdir(exist_ok=True); index=[];stats=[]
    for name in names:
        p=ROOT/'runs'/name
        assert p.parent==ROOT/'runs' and (p/'result.log').read_text().startswith('true')
        band=name.split('-')[0];out=target/band;out.mkdir(exist_ok=True)
        for src,dst in [('engine.log','engine.txt'),('trace.log','trace.txt'),('result.log','result.txt'),('profiler.jsonl','profiler.jsonl'),('process.csv','process.csv'),('frames.csv','frames.csv'),('stderr.log','stderr.txt')]:
            if (p/src).exists():shutil.copyfile(p/src,out/dst)
        trace=(p/'trace.log').read_text('utf8')
        if band=='restart':continue
        start,end=[float(re.search('benchmark-'+k+r' ([0-9.]+)',trace).group(1)) for k in ('start','end')]
        events=[json.loads(v) for v in (p/'profiler.jsonl').read_text().splitlines()]
        info=[v['data']['info'] for v in events if start<=v['at']<=end]
        frames=list(csv.DictReader((p/'frames.csv').open()));dt=[float(r['ms']) for r in frames];assert len(dt)==240 and min(dt)>0 and info
        # OS samples use process-start time rather than engine time. Bound the whole-run peak explicitly.
        mem=[int(v['working_set_bytes']) for v in csv.DictReader((p/'process.csv').open())]
        stats.append(dict(band=band,bufferX=info[0]['backBufferX'],bufferY=info[0]['backBufferY'],frames=len(dt),fps=round(1000/statistics.mean(dt),2),p95ms=round(percentile(dt,.95),2),meanCPUms=round(statistics.mean(i['avgCPU'] for i in info),2),meanGPUms=round(statistics.mean(i['avgGPU'] for i in info),2),worldDrawsMedian=statistics.median(int(f['draws']) for f in frames),totalDrawsMedian=statistics.median(i['drawCall'] for i in info),worldTriangles=statistics.median(int(f['triangles']) for f in frames),visibleVisuals=statistics.median(int(f['visible']) for f in frames),rendererModelInstances=statistics.median(int(f['modelInstances']) for f in frames),wholeRunPeakWorkingSetMiB=round(max(mem)/2**20,1),renderer=info[0]['renderer']))
        for src in sorted(p.glob('*.tga')):
            png=out/(src.stem+'.png');raw=src.read_bytes()
            with Image.open(src) as im:
                im.save(png)
                with Image.open(png) as check:assert check.tobytes()==im.tobytes()
                assert im.size==(info[0]['backBufferX'],info[0]['backBufferY'])
            zipped=out/(src.name+'.gz');zipped.write_bytes(gzip.compress(raw,compresslevel=6,mtime=0))
            assert gzip.decompress(zipped.read_bytes())==raw
            record=next(line for line in trace.splitlines() if line.startswith('frame '+src.stem+' '))
            index.append(dict(run=name,band=band,native=src.name,size=[im.width,im.height],rawSHA256=digest(src),png=str(png.relative_to(ROOT)),pngSHA256=digest(png),capture=record))
    (target/'frames.json').write_text(json.dumps(index,ensure_ascii=False,indent=2),encoding='utf8')
    with (target/'PERFORMANCE.csv').open('w',newline='',encoding='utf8') as f:
        w=csv.DictWriter(f,fieldnames=stats[0]);w.writeheader();w.writerows(stats)
if __name__=='__main__':
    parser=argparse.ArgumentParser();parser.add_argument('runs',nargs='+');archive(parser.parse_args().runs)
