"""Losslessly package our generated numbered screenshots after their run has exited."""
import csv,hashlib,re,zipfile
from pathlib import Path
from verify_release import R,sha as digest
root=(R/'evidence').resolve()
for run in root.iterdir():
    if not run.is_dir() or run.resolve().parent!=root or not (run/'result.log').is_file():continue
    shots=sorted(p for p in run.glob('f*.tga') if re.fullmatch(r'f\d{5}\.tga',p.name) and p.resolve().parent==run.resolve())
    if not shots:continue
    dest=run/'native-frames.zip'
    if dest.exists():continue
    timing=run/'capture-timing.csv'
    if not timing.exists():
        with timing.open('x',encoding='ascii',newline='') as out:
            writer=csv.writer(out);writer.writerow(['frame','readback_unix_ns'])
            writer.writerows((int(p.stem[1:]),p.stat().st_mtime_ns) for p in shots)
    sums={p.name:digest(p) for p in shots}
    with zipfile.ZipFile(dest,'x',zipfile.ZIP_DEFLATED,compresslevel=1) as z:
        for p in shots:z.write(p,p.name)
    with zipfile.ZipFile(dest) as z:
        for name,expected in sums.items():
            with z.open(name) as f:assert hashlib.file_digest(f,'sha256').hexdigest()==expected,name
    with (run/'native-frames.sha256').open('w',encoding='ascii') as f:
        for name,h in sums.items():f.write(f'{h}  {name}\n')
    for p in shots:
        if digest(p)!=sums[p.name]:raise RuntimeError(f'frame changed during packaging: {p}')
        p.unlink()
    print(run.name,len(shots),flush=True)