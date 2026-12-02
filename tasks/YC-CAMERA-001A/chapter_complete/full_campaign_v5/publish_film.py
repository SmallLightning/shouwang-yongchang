"""Encode continuous Dora playback at 8x and a shorter chapter-by-chapter edit."""
import csv,sys,subprocess,zipfile,io
from pathlib import Path
from PIL import Image,ImageDraw,ImageFont
import imageio_ffmpeg

root=Path(__file__).resolve().parent
source=Path(sys.argv[1])
rows=list(csv.DictReader((source/'frames.csv').open(encoding='utf-8-sig')))
assert (source/'result.log').read_text().startswith('true') and len(rows)>1000
titles=['乡土初识','烽火乡关','石筑永昌','百年守望','记忆长存']
font=ImageFont.truetype('C:/Windows/Fonts/msyh.ttc',20)
def encoder(name,size):
    return subprocess.Popen([imageio_ffmpeg.get_ffmpeg_exe(),'-y','-loglevel','error','-f','rawvideo','-pix_fmt','rgb24','-s',f'{size[0]}x{size[1]}','-r','16','-i','-','-an','-vcodec','libx264','-preset','veryfast','-crf','20','-pix_fmt','yuv420p','-movflags','+faststart',str(root/'review'/name)],stdin=subprocess.PIPE)
archives={}
members={}
for p in source.glob('native-*.zip'):
    archive=zipfile.ZipFile(p)
    archives[p]=archive
    for name in archive.namelist(): members[name]=archive
def frame(name):
    if name in members: return Image.open(io.BytesIO(members[name].read(name)))
    return Image.open(source/name)
with frame('f00001.tga') as first: size=first.size
full=encoder('v5-unabridged-8x.mp4',size)
digest=encoder('v5-full-playthrough-timelapse.mp4',size)
groups={}
for i,r in enumerate(rows):
    groups.setdefault((r['step'],r['phase'],r['wave'],r['page']),[]).append(i)
selected=set()
for indices in groups.values():
    # Keep contiguous motion at 8x. Cut only between marked intervals.
    budget=min(len(indices),max(3,round(len(indices)*min(.92,1185/len(rows)))))
    front=(budget+1)//2
    selected.update(indices[:front])
    selected.update(indices[len(indices)-(budget-front):] if budget>front else [])
details=Path(sys.argv[2]) if len(sys.argv)>2 else None
inserts={}
if details:
    assert (details/'result.log').read_text().startswith('true')
    for step,clip,caption in [('1','prologue','序章 · 玉光汇聚'),('2','spotlight','初入水乡 · 高光导览'),('4','water','探索 · 踏水'),('7','formation','军务 · 拆编小队'),('13','saves','手动留档 · 五个章节进度'),('28','arrows','战前 · 防区哨报'),('29','duel','终战 · 近身应战'),('30','settlement','战果 · 乡防纪事'),('29','jade','援护 · 残时玉')]:
        start=next(i for i,r in enumerate(rows) if int(r['step'])>=int(step))
        inserts.setdefault(start,[]).append((clip,caption))
for i,r in enumerate(rows):
    for clip,caption in inserts.get(i,[]):
        for shot in sorted(details.glob('detail-'+clip+'-*.tga')):
            with Image.open(shot) as raw:im=raw.convert('RGB').resize(size,Image.Resampling.LANCZOS)
            d=ImageDraw.Draw(im);d.rectangle((0,size[1]-36,size[0],size[1]),fill=(40,36,32))
            d.text((13,size[1]-33),caption+'    ·    专项实机近景',font=font,fill=(245,228,198))
            d.rectangle((0,size[1]-4,int(i/len(rows)*size[0]),size[1]),fill=(199,154,95))
            digest.stdin.write(im.tobytes())
    with frame(f"f{int(r['frame']):05d}.tga") as raw:im=raw.convert('RGB')
    w,h=size
    day=int(r['day'])
    ch=0 if day<4 else 1 if day<6 else 2 if day<8 else 3 if day<10 else 4
    tag='序章' if r['page'] in ('序章','命名') else titles[ch]
    sub=(f"第 {r['wave']} 波 · {r['phase']}" if r['battle']=='1' else r['page'])
    d=ImageDraw.Draw(im);d.rectangle((0,h-35,w,h),fill=(40,36,32));d.text((13,h-33),f"{tag}   /   {sub}     ·     8× 实机流程",font=font,fill=(242,227,200))
    d.rectangle((0,h-4,int((i+1)*w/len(rows)),h),fill=(199,154,95))
    data=im.tobytes();full.stdin.write(data)
    if i in selected:digest.stdin.write(data)
for p in (full,digest):
    p.stdin.close()
    assert p.wait()==0
print('continuous',len(rows)/16,'excerpt without optional closeups',len(selected)/16)
