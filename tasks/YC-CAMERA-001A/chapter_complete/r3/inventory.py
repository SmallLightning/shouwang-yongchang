from pathlib import Path
import csv,hashlib,sys,re,wave
R=Path(__file__).resolve().parent
T=R.parent
A=T.parents[1]/'YC-AUDIO-001A'
def digest(p):
    with p.open('rb') as f: return hashlib.file_digest(f,'sha256').hexdigest()
def protected():
    for p in T.rglob('*'):
        if p.is_file() and not set(p.relative_to(T).parts).intersection({'r3','_runtime','__pycache__'}): yield p
def write(name,fields,rows):
    with (R/name).open('w',encoding='utf-8-sig',newline='') as f:
        w=csv.writer(f);w.writerow(fields);w.writerows(rows)
if __name__=='__main__':
    if sys.argv[1]=='baseline':
        assert not (R/'BASELINE_SHA256.csv').exists()
        write('BASELINE_SHA256.csv',['protected_path','sha256'],((p.relative_to(T).as_posix(),digest(p)) for p in protected()))
    elif sys.argv[1]=='verify':
        rows=list(csv.DictReader((R/'BASELINE_SHA256.csv').open(encoding='utf-8-sig')))
        for r in rows: assert digest(T/r['protected_path'])==r['sha256'],r
        assert {r['protected_path'] for r in rows}=={p.relative_to(T).as_posix() for p in protected()}
        print('protected files verified',len(rows))
    elif sys.argv[1]=='audio':
        catalog=(A/'docs/ASSET_CATALOG.md').read_text(encoding='utf-8-sig')
        mapping={}
        for line in (A/'logs/SHA256SUMS.txt').read_text(encoding='utf-8-sig').splitlines():
            sha,rel=line.strip().split(None,1)
            if not rel.endswith('.wav') or 'archive' in rel: continue
            p=A/rel;assert digest(p)==sha.lower(),rel
            with wave.open(str(p)) as f: assert (f.getframerate(),f.getsampwidth())==(48000,2)
            match=re.search(re.escape('`'+rel+'`')+r' \| `([^\x60]+)`',catalog)
            assert match,rel
            mapping[match[1]]=rel
        assert len(mapping)==53,len(mapping)
        (R/'AudioBindings.lua').write_text('-- MUS_THEME_WANG and MUS_THEME_BATTLE: v0.1_draft_replaceable. Bird ambience: disabled_by_policy.\nreturn {\n'+''.join('  '+k+'="'+v+'",\n' for k,v in sorted(mapping.items()))+'}\n',encoding='utf-8')