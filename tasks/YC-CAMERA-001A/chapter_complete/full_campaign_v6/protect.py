import csv,hashlib,sys,os
from pathlib import Path
root=Path(__file__).resolve().parent
chapter=root.parent
project=chapter.parents[2]
paths={'chapter':chapter,'YC-012A':project/'tasks/YC-012A','MAP-003':project/'tasks/MAP-003','MAP-007':project/'tasks/MAP-007','ui':Path.home()/'.gemini/antigravity/scratch/yc-ui-research','dora-ui':Path.home()/'.gemini/antigravity/scratch/yc-dora-ui-test','source-map':project/'Data/Chapter01'}
def files():
 for key,parent in paths.items():
  for base,dirs,names in os.walk(parent):
   dirs[:]=sorted(d for d in dirs if d not in ('_runtime','__pycache__','node_modules','.git') and (Path(base)/d)!=root)
   for n in sorted(names):
    p=Path(base)/n
    with p.open('rb') as f:yield key+'/'+p.relative_to(parent).as_posix(),hashlib.file_digest(f,'sha256').hexdigest()
out=root/'BASELINE_SHA256.csv'
if sys.argv[1]=='snapshot':
 with out.open('x',encoding='utf8',newline='') as f:csv.writer(f).writerows(files())
else:
 with out.open(encoding='utf8') as f:prior=dict(csv.reader(f))
 current=dict(files())
 changed=[k for k in prior.keys()|current.keys() if prior.get(k)!=current.get(k)]
 assert not changed,changed
 (root/'baseline-check.txt').write_text(f'PASS {len(prior)} protected files',encoding='utf8')
