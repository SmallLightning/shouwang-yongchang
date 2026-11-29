"""Encode only real Dora framebuffer captures; keep raw TGA and log the time basis."""
import csv, hashlib, shutil, subprocess
from pathlib import Path
from PIL import Image
import imageio_ffmpeg

base=Path(__file__).resolve().parent
e=base/'evidence'
out=base/'delivery'
out.mkdir(exist_ok=True)
def recent(mode):
    return max((p for p in e.glob(mode+'-*') if (p/'result.log').exists() and (p/'result.log').read_text().startswith('true')),key=lambda p:p.stat().st_ctime)
def digest(p):
    with p.open('rb') as f: return hashlib.file_digest(f,'sha256').hexdigest()
def encode(mode,csvname,column,pattern,dest,speed):
    src=recent(mode)
    rows=list(csv.DictReader((src/csvname).read_text(encoding='utf-8-sig').splitlines()))
    entries=['ffconcat version 1.0']; sums=[]
    for i,row in enumerate(rows):
        name=pattern%(i+1); t=float(row[column])
        dt=float(rows[i+1][column])-t if i+1<len(rows) else .12
        entries.extend(["file '"+name+"'","duration %.7f"%(max(.01,dt)/speed)])
        sums.append(digest(src/name)+'  '+name)
    entries.append("file '"+name+"'")
    (src/'source_sha256.txt').write_text('\n'.join(sums)+'\n',encoding='ascii')
    timeline=src/'frames.ffconcat';timeline.write_text('\n'.join(entries)+'\n',encoding='ascii')
    ff=imageio_ffmpeg.get_ffmpeg_exe()
    subprocess.run([ff,'-loglevel','error','-y','-f','concat','-safe','0','-i',str(timeline),'-vf','fps=24','-c:v','libx264','-threads','3','-crf','19','-pix_fmt','yuv420p','-movflags','+faststart',str(out/dest)],check=True)
    subprocess.run([ff,'-loglevel','error','-i',str(out/dest),'-f','null','-'],check=True)
    print(src.name,len(rows),dest)
def convert(src,name):
    with Image.open(src) as im: im.convert('RGB').save(out/(name+'.png'))
encode('introLive','intro.csv','wall_s','live%04d.tga','prologue-realtime-silent.mp4',1)
encode('chapterFilm','frames.csv','simulation_s','f%04d.tga','chapter-flow-4x-silent.mp4',4)
import json
b=recent('battleFilm')
assert any(x[0]=='native report closed' for x in json.loads((b/'web-checks.json').read_bytes()))
assert 'settled actual step=14' in (b/'chapter.log').read_text(encoding='utf-8')
if not (b/'battle-live.mp4').is_file():
    subprocess.run(['python',str(base.parent/'battle/encode_live.py'),str(b)],check=True)
shutil.copyfile(b/'battle-live.mp4',out/'three-waves-silent.mp4')
film=recent('chapterFilm')
for pattern,name in [('???-title','title'),('???-ending','chapter-end'),('???-cinema-16','hall-dialogue'),('???-cinema-21','future-site')]:
    convert(next(film.glob(pattern+'.tga')),name)
for n in ['dock','smith','main_bridge','yard','market','farm','granary']:
    convert(recent('auditFHD')/(n+'-follow.tga'),n)
for i in ['01','02','04','07']:
    src=next(recent('battleTest').glob(i+'*.tga'),None)
    if src: convert(src,'battle-'+i)
intro=recent('introLive')
rr=list(csv.DictReader((intro/'intro.csv').open()))
for shot in ['04','06','07','09']:
    matches=[r for r in rr if r['shot']==shot]
    convert(intro/('live%04d.tga'%int(matches[len(matches)//2]['index'])),'intro-'+shot)
(out/'SHA256.txt').write_text('\n'.join(digest(p)+'  '+p.name for p in sorted(out.iterdir()) if p.name!='SHA256.txt')+'\n',encoding='ascii')
