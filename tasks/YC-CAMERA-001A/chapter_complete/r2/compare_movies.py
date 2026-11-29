"""Pair R1 and R2 shots at their scene cuts. Keep both native clocks and hold the shorter ending."""
from pathlib import Path
import tempfile,subprocess
import imageio_ffmpeg
from package import movie,read,latest,r
m=r/'review';m.mkdir(exist_ok=True)
a=latest('paceOld');b=latest('filmFinal');old=read(a/'frames.csv');new=read(b/'frames.csv')
ff=imageio_ffmpeg.get_ffmpeg_exe()
with tempfile.TemporaryDirectory(dir=m) as tmp:
 t=Path(tmp)
 for name,ids in [('collapse',{'03','04'}),('awakening',{'07','08','09'})]:
  rows=[[x for x in rr if x['shot'] in ids] for rr in (old,new)]
  sources=[]
  for j,(source,part) in enumerate(zip((a,b),rows)):
   path=t/(name+str(j)+'.mp4');movie(source,part,path);sources.append(path)
  duration=max(float(rr[-1]['wall_s'])-float(rr[0]['wall_s'])+.12 for rr in rows)
  subprocess.run([ff,'-loglevel','error','-y','-i',str(sources[0]),'-i',str(sources[1]),'-filter_complex','[0:v]scale=640:360,tpad=stop_mode=clone:stop_duration=10[l];[1:v]scale=640:360,tpad=stop_mode=clone:stop_duration=10[r];[l][r]hstack=inputs=2[v]','-map','[v]','-t',str(duration),'-an','-c:v','libx264','-threads','4','-preset','veryfast','-crf','20','-pix_fmt','yuv420p',str(m/(name+'-R1-left-R2-right.mp4'))],check=True)
