"""Timestamp native frames against the PID-only Windows loopback recording."""
from pathlib import Path
import csv,json,subprocess,sys,zipfile,io
from PIL import Image
import numpy as np
import imageio_ffmpeg
R=Path(__file__).resolve().parent
OUT=R/'review'
OUT.mkdir(exist_ok=True)
mode,name=sys.argv[1:3]
d=next(p for p in sorted((R/'evidence').glob(mode+'-*'),key=lambda p:(p/'result.log').stat().st_mtime if (p/'result.log').exists() else 0,reverse=True) if (p/'result.log').exists() and (p/'result.log').read_text().startswith('true') and (p/'frames.csv').exists()) if len(sys.argv)<4 else R/'evidence'/sys.argv[3]
frames=list(csv.DictReader((d/'frames.csv').open(encoding='utf-8-sig')))
times=np.array([float(f['wall_s']) for f in frames]);fps=24
if not len(times) or np.any(np.diff(times)<0):raise ValueError('invalid native frame times')
packed=zipfile.ZipFile(d/'native-frames.zip') if (d/'native-frames.zip').exists() else None
def image_for(frame):
    name=f"f{int(frame['frame']):05d}.tga"
    return Image.open(io.BytesIO(packed.read(name)) if packed else d/name)
with image_for(frames[0]) as im: w,h=im.size
pcm=d/'loopback.pcm'
metadata=dict(csv.reader((d/'loopback-clock.csv').open()))
pcm_start=(int(metadata['filetime_100ns'])-116444736000000000)/10000000
# A.totalTime is sampled once per engine frame. Loading a world within a frame can
# delay the first filesystem marker. Fit many native readbacks to the OS clock.
calibration=d/'capture-timing.csv'
if not calibration.exists():
    with calibration.open('w',encoding='ascii',newline='') as f:
        writer=csv.writer(f);writer.writerow(['frame','readback_unix_ns'])
        for frame in frames:
            file=d/f"f{int(frame['frame']):05d}.tga"
            writer.writerow([frame['frame'],file.stat().st_mtime_ns])
with calibration.open() as f:
    anchors=list(csv.DictReader(f))
assert [int(x['frame']) for x in anchors]==[int(x['frame']) for x in frames]
offsets=np.array([int(x['readback_unix_ns'])/1e9 for x in anchors])-times
clock_fit=float(np.quantile(offsets,.1))
readback_p95=float(np.quantile(np.abs(offsets-clock_fit),.95))
first_wall=clock_fit+times[0]
seek=first_wall-pcm_start
samples=np.memmap(pcm,dtype='<i2',mode='r')
assert seek>=0 and len(samples)>2*48000*(seek+times[-1]-times[0])-.25*96000
peak=int(np.max(np.abs(samples.astype(np.int32))))
assert peak>0,'no signal captured'
cmd=[imageio_ffmpeg.get_ffmpeg_exe(),'-hide_banner','-loglevel','error','-y','-f','rawvideo','-s',f'{w}x{h}','-pix_fmt','rgb24','-r',str(fps),'-i','pipe:0','-ss',f'{seek:.6f}','-f','s16le','-ar','48000','-ac','2','-i',str(pcm),'-map','0:v:0','-map','1:a:0','-c:v','libx264','-preset','veryfast','-crf','19','-pix_fmt','yuv420p','-c:a','aac','-b:a','192k','-shortest','-movflags','+faststart',str(OUT/(name+'.mp4'))]
previous=-1;count=round((times[-1]-times[0])*fps)+1
with subprocess.Popen(cmd,stdin=subprocess.PIPE) as proc:
    for i in range(count):
        idx=max(0,min(len(times)-1,int(np.searchsorted(times,times[0]+i/fps,side='right')-1)))
        if idx!=previous:
            with image_for(frames[idx]) as im: data=im.convert('RGB').tobytes()
            previous=idx
        proc.stdin.write(data)
    proc.stdin.close()
    if proc.wait(): raise RuntimeError('ffmpeg')
(OUT/(name+'.json')).write_text(json.dumps(dict(run=d.name,size=[w,h],duration_s=count/fps,native_samples=len(frames),presentation_fps=fps,median_native_interval=float(np.median(np.diff(times))),audio='PID-specific WASAPI process loopback, captured live; stereo PCM encoded to AAC',offset_s=seek,peak_pcm16=peak,readback_residual_p95_s=readback_p95,alignment='Windows native TGA readback timestamps fit to Dora frame times (10th percentile intercept); audio QPC and precise FILETIME; presented at 24fps holding last native sample'),indent=2),encoding='utf-8')
print(name,count/fps,len(frames),peak)