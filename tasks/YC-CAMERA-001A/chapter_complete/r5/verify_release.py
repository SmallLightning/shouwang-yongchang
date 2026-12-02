"""Verify the saved evidence, including source audio, native frames and their encoded stream."""
import csv,json,re,subprocess,wave
from pathlib import Path
from PIL import Image
import imageio_ffmpeg
from package_review import R,latest,rows
from inventory import A,sha

def test(mode,file,tokens):
    d=latest(mode)
    data=(d/file).read_text(encoding='utf-8-sig')
    for token in tokens:assert token in data,(mode,token)
    print('PASS',mode,d.name)
    return data

def verify():
    log=test('campaignTest','chapter.log',['5 waves played','title and continue restored chapter ending'])
    assert set(map(int,re.findall(r'day [123] step (\d+) ',log)))==set(range(1,15))
    test('continueTest','chapter.log',['fresh process loaded chapter ending'])
    test('checks','chapter.log',['all nine road interactions','no AP'])
    test('rulesAudit','rules.log',['2 orders','single rewind','eight lifecycle cycles'])
    test('settingsAudit','settings.log',['15s real-time timeout restored','saved/reloaded independent three audio controls','bird silent'])
    for m,w,sfx in [('reviewHD',1280,'-HD'),('reviewFHD',1920,''),('reviewQHD',2560,'-QHD')]:
        d=latest(m)
        test(m,'chapter.log',['native FX slash','native FX spark','native FX jade','three bus gains real','native music MUS_THEME_BATTLE_HIGH'])
        native=[*sorted(d.glob('ui-*.tga')),d/'vfx-slash.tga']
        for f in native:
            name='ui-battle-live' if f.stem=='vfx-slash' else f.stem
            with Image.open(f) as a,Image.open(R/'review'/(name+sfx+'.png')) as b:
                assert a.size==b.size==(w,w*9//16) and a.convert('RGB').tobytes()==b.convert('RGB').tobytes()
        print('PASS native RGB comparison',m,len(native),'screens; sampled buttons',len(rows(d/'rects.csv')))
    for f in rows(R/'portrait_sources.csv'):
        assert sha(R.parents[3]/f['project_path'])==f['sha256']
    for name in ('corners','arrow','impact','jade','spark','slash'):
        b=(R/'fx'/(name+'.glb')).read_bytes()
        n=int.from_bytes(b[12:16],'little');j=json.loads(b[20:20+n])
        assert len(j['meshes'][0]['primitives'])==1 and j['materials'][0]['alphaMode']=='BLEND'
    print('PASS portraits and 6 single-primitive GLBs')
    audio=0
    for line in (A/'logs/SHA256SUMS.txt').read_text(encoding='utf-8-sig').splitlines():
        h,rel=line.split(None,1)
        if not rel.endswith('.wav') or 'archive' in rel:continue
        f=A/rel;assert sha(f)==h.lower()
        with wave.open(str(f)) as wav:assert wav.getsampwidth()==2 and wav.getframerate()==48000
        audio+=1
    assert audio==59 and '_DRAFT' not in (R/'AudioBindings.lua').read_text()
    print('PASS 59 original WAV hashes; no draft bindings')
    meta=json.loads((R/'review/chapter1-final-showcase.json').read_text())
    assert meta['peak_pcm16']>0 and meta['duration_s']>30
    subprocess.run([imageio_ffmpeg.get_ffmpeg_exe(),'-v','error','-i',str(R/'review/chapter1-final-showcase.mp4'),'-map','0:v:0','-map','0:a:0','-f','null','-'],check=True)
    print('PASS native showcase decoded with its process loopback',meta)
    print((R/'baseline-verification.txt').read_text(encoding='utf-8-sig').strip())
    for row in rows(R/'performance.csv'):print('MEASURED',row)
    for row in rows(R/'hud_coverage.csv'):print('HUD geometry',row)
    try:d=latest('pointerAudit')
    except ValueError:print('Foreground cover button exercise still pending')
    else:test('pointerAudit','pointer.log',['practice preserved chapter slot and restored title'])
if __name__=='__main__':verify()
