"""Archive native frames; use recorded simulation timestamps as MP4 presentation times."""
import argparse
import csv
import hashlib
import json
import math
from pathlib import Path
import statistics
import subprocess
import imageio_ffmpeg
from PIL import Image

def sha(path):
    with path.open("rb") as f:
        return hashlib.file_digest(f,"sha256").hexdigest()

def main():
    parser=argparse.ArgumentParser()
    parser.add_argument('run',type=Path)
    args=parser.parse_args()
    source=args.run.resolve()
    if not (source/'result.log').read_text().startswith('true'): raise ValueError("failed run")
    out=source/'delivery'
    out.mkdir(exist_ok=True)
    with (source/'film.csv').open(encoding='utf-8') as f: frames=list(csv.DictReader(f))
    plan=['ffconcat version 1.0']
    for index,row in enumerate(frames):
        image='f%04d.tga'%int(row['frame'])
        assert (source/image).exists()
        delta=float(frames[index+1]['time_s'])-float(row['time_s']) if index+1<len(frames) else .24
        plan.extend(["file '"+image+"'","duration %.5f"%delta])
    plan.append("file '"+image+"'")
    timeline=source/'native.ffconcat'
    timeline.write_text('\n'.join(plan)+'\n',encoding='ascii')
    ffmpeg=imageio_ffmpeg.get_ffmpeg_exe()
    video=out/'three-waves.mp4'
    subprocess.run([ffmpeg,'-y','-loglevel','error','-f','concat','-safe','0','-i',str(timeline),'-vf','fps=24','-c:v','libx264','-crf','17','-pix_fmt','yuv420p','-movflags','+faststart',str(video)],check=True)
    subprocess.run([ffmpeg,'-v','error','-i',str(video),'-f','null','-'],check=True)
    for file in sorted(source.glob('*.tga')):
        if file.stem.startswith('f'): continue
        with Image.open(file) as im:
            assert im.size==(1280,720)
            im.save(out/(file.stem+'.png'))
    with (source/'perf.csv').open() as f: perf=list(csv.DictReader(f))
    ms=[float(r['ms']) for r in perf]
    draws=[int(r['draw_calls']) for r in perf]
    report={'frames':len(frames),'first_sim_time_s':frames[0]['time_s'],'last_sim_time_s':frames[-1]['time_s'],'native_buffer':[1280,720],'sampled_intervals':len(ms),'mean_fps':round(1000/statistics.mean(ms),2),'p50_ms':round(statistics.median(ms),2),'p95_ms':round(sorted(ms)[math.ceil(len(ms)*.95)-1],2),'draw_call_range':[min(draws),max(draws)],'video_encoder':subprocess.check_output([ffmpeg,'-version'],text=True).splitlines()[0],'run':source.name}
    (out/'metrics.json').write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding='utf-8')
    files=[p for p in sorted(source.rglob('*')) if p.is_file() and p.name!='SHA256SUMS.txt']
    (out/'SHA256SUMS.txt').write_text(''.join(f'{sha(p)}  {p.relative_to(source).as_posix()}\n' for p in files),encoding='utf-8')
    print(json.dumps(report,ensure_ascii=False))
if __name__=='__main__':main()