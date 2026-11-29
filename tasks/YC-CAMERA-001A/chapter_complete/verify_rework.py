"""Independently verify the R1 deliverables and actual pixels against capture sources."""
import csv,hashlib,json,re,subprocess
from pathlib import Path
from PIL import Image,ImageChops
import imageio_ffmpeg
from rework_media import O,R,frames,recent
TASK=R.parent
def sha(path):
    with path.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def source_index(path):
    count=0
    for line in path.read_text(encoding='utf8').splitlines():
        digest,name=line.split('  ',1);f=TASK/name
        assert f.is_file() and sha(f)==digest,name
        count+=1
    return count
def same(first,second):
    with Image.open(first) as one,Image.open(second) as two:
        assert one.size==two.size and ImageChops.difference(one.convert('RGB'),two.convert('RGB')).getbbox() is None,second
def main():
    media=list(O.glob('*.mp4'));assert len(media)==7
    for p in media:
        subprocess.run([imageio_ffmpeg.get_ffmpeg_exe(),'-v','error','-i',str(p),'-f','null','-'],check=True)
    f=recent('qualityReel');plates=frames(f,'plates.csv');assert len(plates)==32
    for r in plates:
        stem=r['site']+'-'+r['view'];same(f/(stem+'.tga'),O/(stem+'.png'))
    for m in ('HD','FHD','QHD'):
        folder=recent('quality'+m)
        for v in ('low','middle','high'):same(folder/(v+'.tga'),O/('battle-'+m+'-'+v+'.png'))
        assert len(frames(folder,'perf.csv'))==720
    rows=frames(f,'boatman.csv')
    assert all(x['hero_clip']=='TalkListen' for x in rows if x['shot']=='11')
    assert all(x['hero_clip']=='Wake' for x in rows if x['shot'] in ('07','08','09'))
    assert tuple(sorted(set(r['day'] for r in frames(recent('chapterFilm'),'frames.csv'))))==('1','2','3')
    for key in ['qualityReel','introLive','chapterFilm','continueTest','battleFilm','qualityRepeatFHD']:
        p=recent(key);assert (p/'stderr.log').stat().st_size==0,key
    t=(TASK/'QUALITY_REWORK_REPORT.md').read_text(encoding='utf8')
    for href in re.findall(r'\]\(([^)]+)\)',t):
        assert (TASK/href).is_file(),href
    assert 'chapter-4x-silent.mp4' in t
    indexed=source_index(O/'SHA256.txt');raw=source_index(O/'RAW_SHA256.txt')
    print(f'PASS: {indexed} deliverables, {raw} raw frames/logs, {len(plates)+9} pixel-identical PNGs, {len(media)} decoded silent videos')
if __name__=='__main__':main()
