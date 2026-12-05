import sys,hashlib,shutil,json
from pathlib import Path
work,host,cfg=map(Path,sys.argv[1:4]);slug=sys.argv[4];stage=host/'SmokeAssets'/slug;stage.mkdir(exist_ok=False)
d=json.loads(cfg.read_bytes());assert set(d)==set('ground BASE EDGE SASH FINAL OLD_BODY_ID OLD_ALONE BODY_ID ALONE'.split());o={}
for key,src in d.items():
 src=Path(src);dst=stage/(key+'.glb');shutil.copyfile(src,dst);h=hashlib.sha256(src.read_bytes()).hexdigest();assert hashlib.sha256(dst.read_bytes()).hexdigest()==h;o[key]=dict(path=str(src),sha256=h)
(work/'INPUTS.json').write_text(json.dumps(o,ensure_ascii=False,indent=2),encoding='utf8');(work/'scene.lua').write_text((work/'waist-template.lua').read_text(encoding='utf8').replace('__STAGE__',slug),encoding='utf8')