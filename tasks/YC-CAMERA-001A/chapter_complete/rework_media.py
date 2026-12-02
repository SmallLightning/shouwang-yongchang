"""Collect original-size PNGs and timestamped silent videos from genuine engine frames."""
import csv,json,hashlib,subprocess,sys
from pathlib import Path
from PIL import Image,ImageDraw
import imageio_ffmpeg
R=Path(__file__).resolve().parent
O=R/'delivery_r1'; O.mkdir(exist_ok=True)
E=R/'evidence'
def recent(name):
    return max((x for x in E.glob(name+'-*') if (x/'result.log').is_file() and (x/'result.log').read_text().startswith('true')),key=lambda x:x.stat().st_ctime)
def frames(folder,table):
    return list(csv.DictReader((folder/table).open(encoding='utf-8-sig')))
def stream(folder,pairs,target):
    out=O/(target+'.mp4');entries=['ffconcat version 1.0']
    for j,(name,t) in enumerate(pairs):
        dt=pairs[j+1][1]-t if j+1<len(pairs) else .12
        entries.extend(["file '"+name+"'","duration %.6f"%max(.015,dt)])
    entries.append("file '"+pairs[-1][0]+"'")
    script=folder/(target+'.ffconcat');script.write_text('\n'.join(entries)+'\n',encoding='ascii')
    subprocess.run([imageio_ffmpeg.get_ffmpeg_exe(),'-loglevel','error','-y','-f','concat','-safe','0','-i',str(script),'-vf','fps=24','-c:v','libx264','-threads','3','-crf','20','-pix_fmt','yuv420p','-movflags','+faststart',str(out)],check=True)
def png(src,name):
    with Image.open(src) as im: im.convert('RGB').save(O/(name+'.png'))
def plate():
    f=recent('qualityReel')
    items=[]
    for row in frames(f,'plates.csv'):
        key=row['site']+'-'+row['view'];png(f/(key+'.tga'),key);items.append(key)
    sheet=Image.new('RGB',(960,((len(items)+3)//4)*157),'#f2eee8');d=ImageDraw.Draw(sheet)
    for i,k in enumerate(items):
        im=Image.open(O/(k+'.png'));im.thumbnail((238,133));x=i%4*240;y=i//4*157;sheet.paste(im,(x,y));d.text((x+3,y+134),k,fill='black')
    sheet.save(O/'regions-review.jpg',quality=89)
def actor_review():
    f=recent('qualityReel');intro=recent('introLive')
    samples=[]
    for path,table,prefix,shots in [(intro,'intro.csv','live',['03','04','06','07','08','09']),
                                    (f,'boatman.csv','boatman',['10','11','12']),
                                    (f,'hall.csv','hall',['14','15','16','17'])]:
        rr=frames(path,table)
        for shot in shots:
            rows=[x for x in rr if x['shot']==shot]
            row=rows[len(rows)//2];name=prefix+row['index'].zfill(4)+'.tga'
            png(path/name,'shot-'+shot)
            samples.append((shot,Image.open(O/('shot-'+shot+'.png'))))
    sheet=Image.new('RGB',(960,((len(samples)+3)//4)*159),'#ede9df');dr=ImageDraw.Draw(sheet)
    for i,(s,img) in enumerate(samples):
        img.thumbnail((240,135));x=i%4*240;y=i//4*159;sheet.paste(img,(x,y));dr.text((x+2,y+136),'SHOT '+s,fill='black');img.close()
    sheet.save(O/'cinematic-review.jpg',quality=90)
def movies():
    actor_review()
    f=recent('qualityReel')
    for key in ['boatman','hall','orbit']:
        stream(f,[(key+r['index'].zfill(4)+'.tga',float(r['wall_s'])) for r in frames(f,key+'.csv')],key+'-silent')
    f=recent('introLive')
    stream(f,[('live'+r['index'].zfill(4)+'.tga',float(r['wall_s'])) for r in frames(f,'intro.csv')],'intro-silent')
def battle():
    f=recent('battleFilm');checks=json.loads((f/'web-checks.json').read_bytes())
    assert checks[-1][0]=='native report closed'
    rows=frames(f,'wall.csv')
    names=['live'+r['frame'].zfill(5)+'.tga' for r in rows]
    stream(f,list(zip(names,[float(r['wall_s']) for r in rows])),'battle-silent')
    web=json.loads((f/'edge-wall.json').read_bytes())
    assert len(web)>10
    # Match Edge samples with the nearest native capture file clock (same Windows host).
    from bisect import bisect_left
    from tempfile import TemporaryDirectory
    times=[(f/p).stat().st_mtime for p in names]
    with TemporaryDirectory(dir=f) as tmp:
        tmp=Path(tmp);pairs=[];matches=[]
        for idx,(t,file) in enumerate(web):
            idx2=bisect_left(times,t);idx2=min(range(max(0,idx2-1),min(len(times),idx2+2)),key=lambda j:abs(times[j]-t))
            canvas=Image.new('RGB',(1440,450))
            with Image.open(f/names[idx2]) as game,Image.open(f/file) as ui:
                game.thumbnail((720,450));ui.thumbnail((720,450));canvas.paste(game,(0,(450-game.height)//2));canvas.paste(ui,(720,0))
            nm=f'pair{idx:04}.jpg';canvas.save(tmp/nm,quality=88);pairs.append((nm,t));matches.append([file,names[idx2],round(t-times[idx2],4)])
        stream(tmp,pairs,'battle-ui-silent');(f/'matched-wall.json').write_text(json.dumps(matches))
    for mode in ['HD','FHD','QHD']:
        perf=recent('quality'+mode)
        for v in ['low','middle','high']:png(perf/(v+'.tga'),'battle-'+mode+'-'+v)
def chapter():
    f=recent('chapterFilm')
    rr=frames(f,'frames.csv')
    assert rr[-1]['step']=='15' and {'1','2','3'}<={r['day'] for r in rr}
    stream(f,[('f'+r['frame'].zfill(4)+'.tga',float(r['simulation_s'])/4) for r in rr],'chapter-4x-silent')
def interface():
    q=recent('qualityUiHD');b=recent('battleFilm')
    group=[(q/'long-dialogue.tga','long-dialogue'),(q/'hud-long-name.tga','long-name'),
           (b/'web-settle.png','edge-settlement'),(recent('battleTest')/'07-report.tga','native-settlement')]
    sheet=Image.new('RGB',(960,558),'#f2efe9');draw=ImageDraw.Draw(sheet)
    for idx,(f,k) in enumerate(group):
        png(f,'ui-'+k);im=Image.open(f);im.thumbnail((480,258));x=idx%2*480;y=idx//2*279
        sheet.paste(im,(x,y));draw.text((x+4,y+259),k,fill='black');im.close()
    sheet.save(O/'ui-review.jpg',quality=91)
    sheet=Image.new('RGB',(1200,225))
    for j,key in enumerate(['low','middle','high']):
        for mode in ['HD','FHD','QHD']:
            png(recent('quality'+mode)/(key+'.tga'),'battle-'+mode+'-'+key)
        with Image.open(O/('battle-FHD-'+key+'.png')) as im:sheet.paste(im.resize((400,225)),(j*400,0))
    sheet.save(O/'battle-framing.jpg',quality=90)
if __name__=='__main__':
    for action in sys.argv[1:]:{'plate':plate,'movies':movies,'battle':battle,'interface':interface,'chapter':chapter}[action]()
