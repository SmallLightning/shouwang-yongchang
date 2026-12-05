import sys,shutil,hashlib,json
from pathlib import Path
repo,out,host=map(Path,sys.argv[1:4]);slug=sys.argv[4];base,new,ground=map(Path,sys.argv[5:8])
stage=host/'SmokeAssets'/slug
assert out.resolve().drive.upper()==stage.resolve().drive.upper()=='D:'
stage.mkdir(parents=False,exist_ok=False)
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
inputs={}
for key,p in [('ground',ground),('BASE',base),('NEW',new)]:
 q=stage/(key+'.glb');shutil.copyfile(p,q);assert sha(q)==sha(p);inputs[key]={'source':str(p),'sha256':sha(q)}
(out/'ACTION_INPUTS.json').write_text(json.dumps(inputs,ensure_ascii=False,indent=2),encoding='utf8')
(out/'scene.lua').write_text((out/'action-template.lua').read_text(encoding='utf8').replace('__STAGE__',slug),encoding='utf8')