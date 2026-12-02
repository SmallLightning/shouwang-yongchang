"""Archive native TGA chunks losslessly and verify every byte before releasing the spool."""
from pathlib import Path
import hashlib
import re
import sys
import time
import zipfile

base = Path(__file__).resolve().parent
capture = Path(sys.argv[1]).resolve(strict=True)
superseded = '--superseded' in sys.argv
allowed = r'v5(?:QHD|Details|Geometry|Checks)-[0-9a-f]{8}' if superseded else r'v5(?:Film|ArchiveCheck)-[0-9a-f]{8}'
if capture.parent != (base / 'evidence').resolve() or not re.fullmatch(allowed, capture.name):
    raise SystemExit('Unexpected capture directory')
watch = '--watch' in sys.argv
pattern = re.compile(r'[A-Za-z0-9_-]+\.tga' if superseded else r'f\d{5}\.tga')
if superseded and (watch or not (capture / 'result.log').exists()):
    raise SystemExit('Only finished review runs can be archived offline')
glob = '*.tga' if superseded else 'f*.tga'
last_change = time.monotonic()
while True:
    done = (capture / 'result.log').exists() or (capture / 'recording-stopped.flag').exists()
    names = sorted(p for p in capture.glob(glob) if pattern.fullmatch(p.name))
    ready = [p for p in names if time.time() - p.stat().st_mtime > .5 and (p.stat().st_size > 18 if superseded else p.stat().st_size == 18 + 960*540*4)]
    if len(ready) >= 16 or ready and (done or not watch):
        files = ready[:32]
        dst = capture / ('native-' + files[0].stem + '-' + files[-1].stem + '.zip')
        tmp = dst.with_suffix('.partial')
        hashes = {}
        with zipfile.ZipFile(tmp, 'w', compression=zipfile.ZIP_DEFLATED, compresslevel=1) as archive:
            for p in files:
                data = p.read_bytes()
                hashes[p.name] = hashlib.sha256(data).digest()
                archive.writestr(p.name, data)
        with zipfile.ZipFile(tmp) as archive:
            for name, digest in hashes.items():
                if hashlib.sha256(archive.read(name)).digest() != digest:
                    raise IOError('Archive verification failed: ' + name)
        tmp.replace(dst)
        for p in files:
            if p.parent != capture or not pattern.fullmatch(p.name):
                raise RuntimeError('Spool path changed')
            p.unlink()
        last_change = time.monotonic()
        continue
    if not watch or done and not names:
        break
    if done and not ready and names:
        if time.time() - max(p.stat().st_mtime for p in names) > 5:
            raise IOError('Incomplete native frame in finished capture')
    if time.monotonic() - last_change > 200:
        raise TimeoutError('No complete capture frames for 200 seconds')
    time.sleep(.25)
print('verified native archives', len(list(capture.glob('native-*.zip'))))
