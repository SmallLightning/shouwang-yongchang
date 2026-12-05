import sys,json,shutil,hashlib
from pathlib import Path
repo,out,host=map(Path,sys.argv[1:4]);slug=sys.argv[4];base,new,ground=map(Path,sys.argv[5:8]);stage=host/'SmokeAssets'/slug;assert new.resolve().drive.upper()==out.resolve().drive.upper()=='D:';stage.mkdir()
ins={}
for n,p in [('BASE',base),('NEW',new),('ground',ground)]:
 shutil.copyfile(p,stage/(n+'.glb'));ins[n]=hashlib.sha256(p.read_bytes()).hexdigest()
assert ins['BASE']==ins['NEW']
(out/'INPUTS.json').write_text(json.dumps(ins,indent=2),encoding='utf8');(out/'scene.lua').write_text((out/'action-template.lua').read_text(encoding='utf8').replace('__STAGE__',slug),encoding='utf8')