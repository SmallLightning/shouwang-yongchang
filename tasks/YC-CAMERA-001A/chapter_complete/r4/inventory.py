from pathlib import Path
import csv, hashlib, re, sys, wave
R=Path(__file__).resolve().parent
T=R.parent
A=T.parents[1]/'YC-AUDIO-001A'
def sha(p):
    with p.open('rb') as f: return hashlib.file_digest(f,'sha256').hexdigest()
def files():
    for p in T.rglob('*'):
        if p.is_file() and not set(p.relative_to(T).parts).intersection({'r4','_runtime','__pycache__'}): yield p
def baseline(check):
    dest=R/'BASELINE_SHA256.csv'
    if check:
        with dest.open(encoding='utf-8-sig') as f: saved=dict(csv.reader(f))
        actual={p.relative_to(T).as_posix():sha(p) for p in files()}
        assert saved==actual,[k for k in saved.keys()|actual.keys() if saved.get(k)!=actual.get(k)][:20]
        print('protected',len(actual))
    else:
        with dest.open('x',encoding='utf-8-sig',newline='') as f: csv.writer(f).writerows((p.relative_to(T).as_posix(),sha(p)) for p in files())
def audio():
    cat=(A/'docs/ASSET_CATALOG.md').read_text(encoding='utf-8-sig')
    index={}
    for line in (A/'logs/SHA256SUMS.txt').read_text(encoding='utf-8-sig').splitlines():
        h,rel=line.split(None,1)
        if not rel.endswith('.wav') or 'archive' in rel: continue
        p=A/rel;assert sha(p)==h.lower(),p
        with wave.open(str(p)) as f: assert f.getframerate()==48000 and f.getsampwidth()==2
        id=re.search(re.escape('`'+rel+'`')+r' \| `([^`]+)`',cat)[1]
        assert id not in index
        index[id]=rel
    assert len(index)==59
    (R/'AudioBindings.lua').write_text('return {\n'+''.join(f'  {k}="{v}",\n' for k,v in sorted(index.items()) if not k.endswith('_DRAFT'))+'}\n',encoding='utf-8')
    print('59 source WAVs verified; 57 current bindings; two historical drafts excluded')
if __name__=='__main__':
    if sys.argv[-1]=='audio':audio()
    else:baseline(sys.argv[-1]=='verify')
