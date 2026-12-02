"""Validate this release's native captures, encoded media and the read-only upstream package."""
from pathlib import Path
from PIL import Image,ImageChops
import csv,hashlib,json,subprocess
from archive import sha,ROOT
import imageio_ffmpeg
def main():
    review=ROOT/'review';ev=ROOT/'evidence'
    runs=json.loads((review/'runs.json').read_text())
    runs.update(api='api-0a109d61',village='villageTest-bfabab2c',entry='entryTest-7d6897cb')
    checks={}
    for k,n in runs.items():
        assert (ev/n/'result.log').read_text().startswith('true'),n
    m=json.loads((review/'capture-manifest.json').read_text(encoding='utf-8'))
    for group in ['HD','FHD','QHD','campaign']:
        for row in m[group]:
            assert sha(ROOT/row['source'])==row['raw_sha256'] and sha(review/row['png'])==row['png_sha256']
    for group in ['film','chapterFilm']:
        p=review/m[group]['video'];assert sha(p)==m[group]['sha256']
        subprocess.run([imageio_ffmpeg.get_ffmpeg_exe(),'-v','error','-i',str(p),'-f','null','-'],check=True)
    p=ROOT.parent/'YC-012A';count=0
    for line in (p/'SHA256SUMS.txt').read_text(encoding='utf-8-sig').splitlines():
        digest,sep,name=line.partition('  ')
        if sep and (name.endswith(('.lua','.glb')) or name=='ASSET_CONTRACT.json'):
            assert sha(p/name)==digest.lower(),name
            count+=1
    checks['original_package_files_verified']=count
    a,b=[Image.open(next((ev/runs['FHD']).glob('material-local-'+k+'*.tga'))).convert('RGB') for k in ['blend','opaque']]
    diff=ImageChops.difference(a,b)
    checks['controlled_frame_changed_pixels']=sum(any(px) for px in diff.get_flattened_data())
    checks['controlled_frame_change_extent']=diff.getbbox()
    rows=list(csv.DictReader((ev/runs['campaign']/'capture.csv').open(encoding='utf-8')))
    assert rows[-1]['page']=='结尾' and rows[-1]['step']=='15'
    checks['chapter_stills']=len(rows);checks['all_native_stills_verified']=sum(len(m[k]) for k in ['HD','FHD','QHD','campaign'])
    checks['runs']=runs
    (review/'verification.json').write_text(json.dumps(checks,indent=2),encoding='utf-8')
    files=[p for p in ROOT.iterdir() if p.is_file() and p.name not in (
        'SHA256SUMS.txt','camera-state.json','ui-events.txt','chapter-acceptance.sav','chapter-player.sav')]
    files+=list(review.glob('*'))
    for n in runs.values():
        files.extend(p for p in (ev/n).iterdir() if p.is_file() and not p.name.startswith('f0') and not p.name[:5].startswith('f1'))
    # Continuous raw sequences have their own full per-frame manifests; their digests are listed here.
    lines=[sha(p)+'  '+p.relative_to(ROOT).as_posix() for p in sorted(set(files)) if p.is_file()]
    (ROOT/'SHA256SUMS.txt').write_text('\n'.join(lines)+'\n',encoding='utf-8')
    print(json.dumps(checks,ensure_ascii=True)); print(len(lines),'delivery checksums')
if __name__=='__main__': main()
