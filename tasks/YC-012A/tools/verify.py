"""Verify the packaged candidate, even without the original project or the Dora engine."""
from pathlib import Path
import csv, gzip, hashlib, io, json, sys
from PIL import Image
ROOT=Path(__file__).resolve().parents[1]
def sha(b):return hashlib.sha256(b).hexdigest()
def read(path):return json.loads((ROOT/path).read_text('utf8'))
def verify():
    contract=read('ASSET_CONTRACT.json'); source=read('source/MAP007.json')
    assert sha((ROOT/'source/MAP003.json').read_bytes()).upper()==source['source']['sha256']
    assert set(contract['buildings'])=={s['id'] for s in source['structures']}
    assert len(contract['byAsset'])==38 and len(contract['instances'])==224
    for i in contract['instances']:
        assert i['variant'] in contract['byAsset'][i['asset_id']]
        spec=contract['variants'][i['variant']]
        for field in ('gray','candidate','testReplacement'):
            if spec.get(field):assert (ROOT/spec[field]).read_bytes()[:4]==b'glTF'
    for b in contract['buildings'].values():
        assert all(k in contract['variants'] for k in b['parts'])
    ix=read('evidence/frames.json');assert len(ix)==18
    for pic in ix:
        path=ROOT/pic['png'];raw=gzip.decompress((path.parent/(pic['native']+'.gz')).read_bytes())
        assert sha(raw)==pic['rawSHA256'] and sha(path.read_bytes())==pic['pngSHA256']
        with Image.open(io.BytesIO(raw)) as r, Image.open(path) as p:
            assert p.tobytes()==r.tobytes() and list(p.size)==pic['size']
    with (ROOT/'evidence/PERFORMANCE.csv').open() as f:
        assert {(r['band'],r['frames']) for r in csv.DictReader(f)}=={(b,'240') for b in ['HD','FHD','QHD']}
    for m in ['HD','FHD','QHD','restart']:
        assert (ROOT/f'evidence/{m}/result.txt').read_text().startswith('true')
    manifest=ROOT/'SHA256SUMS.txt'
    for line in manifest.read_text('utf8').splitlines():
        digest,path=line.split('  ',1)
        assert sha((ROOT/path).read_bytes())==digest,path
    print('All listed hashes, map binding, registry, four process outcomes, 18 raw/PNG pairs and three 240-frame windows verified.')
if __name__=='__main__': verify()
