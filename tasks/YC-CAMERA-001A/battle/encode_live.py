"""Package native frames from every battle update at original wall-clock timestamps."""
import csv
import hashlib
from pathlib import Path
import subprocess
import sys
from PIL import Image
import imageio_ffmpeg

def main(source):
    assert (source/'result.log').read_text().startswith('true')
    rows=list(csv.DictReader((source/'wall.csv').read_text().splitlines()))
    entries=['ffconcat version 1.0']
    last=float(rows[0]['wall_s'])
    manifest=[]
    for i,row in enumerate(rows):
        stamp=float(row['wall_s'])
        name='live%05d.tga'%int(row['frame'])
        file=source/name
        with Image.open(file) as im: assert im.size==(1280,720)
        with file.open('rb') as f: manifest.append(f'{hashlib.file_digest(f,"sha256").hexdigest()}  {name}')
        interval=(float(rows[i+1]['wall_s'])-stamp) if i+1<len(rows) else max(.015,stamp-last)
        assert interval>0
        entries.extend(["file '"+name+"'","duration %.6f"%interval])
        last=stamp
    entries.append("file '"+name+"'")
    timeline=source/'wall.ffconcat';timeline.write_text('\n'.join(entries)+'\n')
    ff=imageio_ffmpeg.get_ffmpeg_exe()
    video=source/'battle-live.mp4'
    subprocess.run([ff,'-y','-loglevel','error','-f','concat','-safe','0','-i',str(timeline),'-vf','fps=30','-c:v','libx264','-crf','18','-threads','3','-pix_fmt','yuv420p','-movflags','+faststart',str(video)],check=True)
    subprocess.run([ff,'-v','error','-i',str(video),'-f','null','-'],check=True)
    with video.open('rb') as f: manifest.append(f'{hashlib.file_digest(f,"sha256").hexdigest()}  {video.name}')
    (source/'native-sha256.txt').write_text('\n'.join(manifest)+'\n',encoding='ascii')
    print(len(rows),round(float(rows[-1]['wall_s'])-float(rows[0]['wall_s']),3),'seconds')
if __name__=='__main__':main(Path(sys.argv[1]).resolve())