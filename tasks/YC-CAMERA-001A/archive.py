"""Publish selected native frames and continuous captures. Each argument names an evidence run."""
from pathlib import Path
import argparse, csv, hashlib, json, math, statistics, subprocess
from PIL import Image,ImageDraw
import imageio_ffmpeg
ROOT=Path(__file__).resolve().parent
OUT=ROOT/'review'
def sha(p):
    h=hashlib.sha256()
    with p.open('rb') as f:
        for buf in iter(lambda:f.read(1<<20),b''):h.update(buf)
    return h.hexdigest()
def publish(args):
    OUT.mkdir(exist_ok=True);manifest={};perf={}
    dirs={}
    for tag,name in vars(args).items():
        p=(ROOT/'evidence'/name).resolve()
        assert p.parent==ROOT/'evidence' and (p/'result.log').read_text().startswith('true'),p
        dirs[tag]=p
    for tag in ('HD','FHD','QHD','campaign'):
        p=dirs[tag]; rows=[]
        for f in sorted(p.glob('*.tga')):
            dest=OUT/(tag+'-'+f.stem+'.png')
            with Image.open(f) as im:
                rgb=im.convert('RGB');rgb.save(dest)
                with Image.open(dest) as clean: assert clean.tobytes()==rgb.tobytes()
            rows.append({'source':f.relative_to(ROOT).as_posix(),'raw_sha256':sha(f),'png':dest.name,'png_sha256':sha(dest),'pixels':rgb.size})
        manifest[tag]=rows
        if tag!='campaign':
            with (p/'perf.csv').open() as f: records=list(csv.DictReader(f))[1:]
            ms=sorted(float(row['frame_ms']) for row in records)
            perf[tag]=dict(frames=len(ms),median_ms=round(statistics.median(ms),3),p95_ms=round(ms[math.ceil(.95*len(ms))-1],3),
                draw_range=[min(int(r['draw_calls']) for r in records),max(int(r['draw_calls']) for r in records)])
    for tag in ('film','chapterFilm'):
        p=dirs[tag];frames=list(csv.DictReader((p/'frames.csv').open(encoding='utf-8-sig')))
        key='time_s' if tag=='film' else 'simulation_s'
        pace=1 if tag=='film' else 4
        ls=[];records=[]
        for i,row in enumerate(frames):
            f=p/('f%04d.tga'%int(row.get('i',row.get('frame'))));assert f.is_file(),f
            delta=float(frames[i+1][key])-float(row[key]) if i+1<len(frames) else .20
            ls.extend(["file '"+f.name+"'","duration %.6f"%max(.01,delta/pace)])
            records.append(f'{sha(f)}  {f.name}')
        ls.append(ls[-2]);(p/'timing.ffconcat').write_text('ffconcat version 1.0\n'+'\n'.join(ls),encoding='ascii')
        (p/'frame-sha256.txt').write_text('\n'.join(records),encoding='ascii')
        out=OUT/('chapter-route-4x.mp4' if tag=='chapterFilm' else 'camera-rehearsal.mp4')
        subprocess.run([imageio_ffmpeg.get_ffmpeg_exe(),'-hide_banner','-loglevel','error','-y','-f','concat','-safe','0','-i',str(p/'timing.ffconcat'),'-an','-c:v','libx264','-preset','veryfast','-crf','19','-pix_fmt','yuv420p','-r','25','-movflags','+faststart',str(out)],cwd=p,check=True)
        manifest[tag]=dict(video=out.name,sha256=sha(out),native_frames=len(frames),clock=key,start=frames[0][key],end=frames[-1][key],speed=pace)
    (OUT/'capture-manifest.json').write_text(json.dumps(manifest,ensure_ascii=False,indent=2),encoding='utf-8')
    (OUT/'performance.json').write_text(json.dumps(perf,indent=2),encoding='utf-8')
    (OUT/'runs.json').write_text(json.dumps({k:v.name for k,v in dirs.items()},indent=2))
if __name__=='__main__':
    p=argparse.ArgumentParser()
    for k in ('HD','FHD','QHD','campaign','film','chapterFilm','bridge','resume'):p.add_argument('--'+k,required=True)
    publish(p.parse_args())
