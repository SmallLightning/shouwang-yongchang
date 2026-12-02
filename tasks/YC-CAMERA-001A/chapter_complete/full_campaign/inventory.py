from pathlib import Path
import csv, hashlib, sys
R=Path(__file__).resolve().parent
T=R.parent
A=T.parents[1]/'YC-AUDIO-001A'
def sha(p):
    with p.open('rb') as f: return hashlib.file_digest(f,'sha256').hexdigest()
def files():
    for p in T.rglob('*'):
        if p.is_file() and not set(p.relative_to(T).parts).intersection({'full_campaign','_runtime','__pycache__'}): yield p
def baseline(check):
    dest=R/'BASELINE_SHA256.csv'
    if check:
        with dest.open(encoding='utf-8-sig') as f: saved=dict(csv.reader(f))
        actual={p.relative_to(T).as_posix():sha(p) for p in files()}
        assert saved==actual,[k for k in saved.keys()|actual.keys() if saved.get(k)!=actual.get(k)][:20]
        print('protected',len(actual))
    else:
        with dest.open('x',encoding='utf-8-sig',newline='') as f: csv.writer(f).writerows((p.relative_to(T).as_posix(),sha(p)) for p in files())
if __name__=="__main__":
    if sys.argv[-1] not in ("baseline","verify"):raise SystemExit("choose baseline or verify")
    baseline(sys.argv[-1]=="verify")
