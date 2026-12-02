import csv,json,hashlib,struct,sys,subprocess
from pathlib import Path
from PIL import Image,ImageDraw,ImageFont
import numpy as np
import imageio_ffmpeg
R=Path(__file__).resolve().parent
review=R/'review';review.mkdir(exist_ok=True)
names=['combo_heavy','perfect_dodge','rally_horn','oil_fire','boss_break','cook_golden']
def last(mode):
    f=max((R/'evidence').glob(mode+'-*/result.log'),key=lambda p:p.stat().st_mtime)
    assert f.read_text().startswith('true'),f
    return f.parent
def sha(p):
    with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def rows(p):
    with p.open(encoding='utf-8-sig') as f:return list(csv.DictReader(f))
def save(name,head,data):
    with (R/name).open('w',encoding='utf-8-sig',newline='') as f:
        w=csv.writer(f);w.writerow(head);w.writerows(data)
def siege_still(mode,tag):
    d=last(mode)
    samples=[];pulse=[]
    for p in d.glob('charged-*.tga'):
        if p.stem=='charged-before':continue
        im=Image.open(p).convert('RGB');a=np.asarray(im)
        # The authored opaque flame colors come from the native effect texture.
        pixels=int(np.all(a==[243,166,78],axis=2).sum()+np.all(a==[255,222,176],axis=2).sum())
        samples.append((pixels,p))
        k=im.width/1920
        assert a[round(212*k),round(125*k)].tolist()==[181,64,47]
        pulse.append(int(a[round(209*k),round(125*k),1]))
    assert max(pulse)>min(pulse), 'gold pulse not captured'
    pixels,p=max(samples)
    assert pixels>80,(tag,pixels)
    Image.open(p).convert('RGB').save(review/f'v4-siege-climax-{tag}.png')
    return [tag,p.stem,pixels,d.name]
def plate(mode,tag,w):
    d=last(mode);h=w*9//16
    def load(name):
        im=Image.open(d/(name+'.tga')).convert("RGB");assert im.size==(w,h);return im
    off=np.asarray(load('off')).astype('int16');after=np.asarray(load('after')).astype('int16')
    assert np.array_equal(off,after), 'scene did not return to original pixels'
    canvas=Image.new('RGB',(w,h),'#292622');pen=ImageDraw.Draw(canvas)
    data=[]
    for i,name in enumerate(names):
        im=load(name);a=np.asarray(im).astype('int16')
        delta=(np.abs(a-off).max(2)>14)&(np.abs(a-after).max(2)>14)
        delta[:h//4]=False;delta[h*3//4:]=False;delta[:,:w//3]=False;delta[:,w*2//3:]=False
        y,x=np.where(delta);assert len(x)>100,(name,len(x))
        data.append([tag,name,len(x),int(x.min()),int(y.min()),int(x.max()),int(y.max()),d.name])
        cw,ch=w//3,h//2
        crop=im.crop((w//2-cw//2,h//2-ch//2,w//2+cw//2,h//2+ch//2))
        col,row=i%3*cw,i//3*ch;canvas.paste(crop,(col,row));pen.rectangle((col,row,col+cw-1,row+ch-1),outline='#aa8c67',width=2)
        font=ImageFont.truetype('C:/Windows/Fonts/msyh.ttc',round(w/95));pen.text((col+12,row+8),['破阵','玉光','众志成城','火油','破架','珍品'][i],font=font,fill='#fff3d7',stroke_width=2,stroke_fill='#3d322a')
    canvas.save(review/f'v4-effekseer-vfx-plate-{tag}.png')
    for src,dst in [('v4-siege-climax','v4-siege-climax'),('story-paper-dispatch-echo','v4-paper-centered')]:load(src).save(review/f'{dst}-{tag}.png')
    return data
if __name__=='__main__':
    if sys.argv[1]=='release':
        evidence=plate('v4FHD','FHD',1920)+plate('v4QHD','QHD',2560)
        save('siege_capture.csv',['resolution','capture','flame_color_pixels','run'],[siege_still('v4SiegeFHD','FHD'),siege_still('v4SiegeQHD','QHD')])
        save('pixel_diff.csv' ,['resolution','effect','changed_pixels','x0','y0','x1','y1','run'],evidence)
        log=[]
        for m in ('v4FHD','v4QHD','v4Film','v4SiegeFHD','v4SiegeQHD','journey','reload','v3Rules','entrySmoke','v4Perf'):
            d=last(m);log.append(d.name)
            engine=(d/'engine.log').read_text(encoding='utf8',errors='replace')
            assert '[error]' not in engine.lower(),d
            assert (d/'engine-version.txt').read_text().strip()=='1.10.2.10'
            if m=='journey':
                nodes=[l for l in (d/'journey.log').read_text(encoding='utf8').splitlines() if l.startswith('node=')]
                assert len(nodes)==32 and 'cumulative_waves=18' in nodes[-1]
                log.append('PASS '+nodes[-1])
            for f in ('test.log','journey.log','entry-smoke.log','benchmark.log'):
                if (d/f).exists():log.extend(x for x in (d/f).read_text(encoding='utf8').splitlines() if x.startswith(('PASS','effect ','gameplay ','native effects','fresh process','low complete','high complete','native particles')) or '45 frames and exit' in x)
        for folder,idx,n in [(R.parents[3]/'assets/ui/icons','SHA256SUMS.txt',15),(R.parents[3]/'tasks/YC-AUDIO-001A','logs/SHA256SUMS.txt',59)]:
            items=(folder/idx).read_text(encoding='utf-8-sig').splitlines();assert len(items)==n
            for l in items:
                v,p=l.split(None,1);assert sha(folder/p)==v.lower()
            log.append(f'PASS {n}/{n} {folder.name} checksums')
        bench=last('v4Perf');samples=rows(bench/'frametimes.csv');data=[]
        for view in ['low','high']:
            r=[x for x in samples if x['view']==view];ms=np.array([float(x['wall_ms']) for x in r]);data.append([view,len(r),round(1000/ms.mean(),2),*np.round(np.percentile(ms,[95,99,100]),2),max(int(x['draw_calls']) for x in r),bench.name])
        save('performance.csv',['camera','frames','fps','p95_ms','p99_ms','max_ms','peak_draw_calls','run'],data)
        paper=[]
        for mode,tag in [('v4FHD','FHD'),('v4QHD','QHD')]:
            d=last(mode)
            a=np.array(Image.open(d/'story-paper-dispatch-echo.tga').convert('RGB'))
            h,w=a.shape[:2];k=w/1920
            y0,y1=round(817*k),round(844*k);x0,x1=round(850*k),round(1070*k)
            y,x=np.where(a[y0:y1,x0:x1].min(2)>135)
            assert len(x)>100
            glyph_center=(x.min()+x.max())/2+x0
            bar=a[round(829*k),round(740*k):round(1180*k)]
            bx=np.flatnonzero(bar.max(1)<120)+round(740*k)
            assert len(bx)>200
            box_center=(bx.min()+bx.max())/2
            assert abs(glyph_center-w/2)<5*k and abs(box_center-w/2)<2*k
            paper.append([tag,w,glyph_center,box_center,round(glyph_center-box_center,2)])
        save('paper_alignment.csv',['buffer','width','text_ink_center','button_center','ink_offset_px'],paper)
        log+=['PASS 12 on/off comparisons' , (R/'baseline-check.txt').read_text()]
        subprocess.run([imageio_ffmpeg.get_ffmpeg_exe(),'-v','error','-i',str(review/'v4-master-showcase.mp4'),'-map','0:v:0','-map','0:a:0','-f','null','-'],check=True)
        (R/'verification.txt').write_text('\n'.join(log)+'\n',encoding='utf8')
    elif sys.argv[1]=='hash':
        files=sorted(p for p in R.rglob('*') if p.is_file() and p.name!='FILES_SHA256.csv' and not set(p.relative_to(R).parts)&{'_runtime','__pycache__'})
        save('FILES_SHA256.csv',['path','sha256'],((p.relative_to(R).as_posix(),sha(p)) for p in files))
        assert all(sha(R/r['path'])==r['sha256'] for r in rows(R/'FILES_SHA256.csv'))
