"""Build a relocatable candidate. Keep the first match in Dora's runtime search order."""
from pathlib import Path
import csv, hashlib, io, json, sys, zipfile
root=Path(__file__).resolve().parent
chapter=root.parent
tasks=chapter.parents[1]
project=tasks.parent
search=json.loads((root/'RuntimePaths.json').read_text(encoding='utf8'))
rig=project/'assets/characters/gu_suchuan_rig_v2'
folders=[root, *((root / name).resolve() for name in search), rig]
extensions={'.lua','.glb','.efk','.png','.wav','.ttf','.otf','.clip','.ktx','.jpg','.json'}
subdirs=set('scene_new v6models effects overview quality_models stages v3audio v3models v2models flags memory_props fx ui_assets props motion music sfx hero models Script battle'.split())
catalog_dirs={'catalog_arch','catalog_battle','catalog_life','scene_dressing','verge_plantings'}
subdirs.update(catalog_dirs)
music=tasks/'YC-AUDIO-001A'
audio_manifest=music/'ASSET_SHA256SUMS.txt'
if not audio_manifest.is_file():
 audio_manifest=music/'logs/SHA256SUMS.txt'
audio={line.split(None,1)[1].strip().replace(chr(92),'/') for line in audio_manifest.read_text(encoding='utf-8-sig').splitlines() if line.strip()}
binding_file=root/'APackActors.csv'
with binding_file.open(encoding='utf-8-sig',newline='') as file:
 bindings=list(csv.DictReader(file))
retired={f"quality_models/{actor}-{part}.glb"
         for actor in ('boatman','pei','de','uncle','vendor','smith','farmer','resident')
         for part in ('body','head','arm')}

# Review drivers for the V2-V5 launch modes retired from V6.
retired.update({
 'SecondReview.lua', 'SiegeReview.lua', 'V2Cases.lua',
 'V2Extra.lua', 'V2Motion.lua', 'V2Test.lua',
 'V3Cases.lua', 'V3Pointer.lua', 'V3Review.lua',
 'V4Review.lua', 'V5Review.lua',
})
retired.update(json.loads((root/"V6RetiredModels.json").read_text(encoding="utf8")))
title_file=root/'GameTitle.txt'
assets={binding_file.name:binding_file,title_file.name:title_file}
for folder in folders:
 for file in sorted(folder.iterdir()):
  candidates=[file] if file.is_file() else sorted(file.rglob('*')) if file.name in subdirs else []
  for p in candidates:
   if file.name=='battle' and not p.is_relative_to(file/'models'):continue
   if file.name in catalog_dirs and 'review' in p.relative_to(file).parts:continue
   if not p.is_file() or p.suffix.lower() not in extensions:continue
   rel=p.relative_to(folder).as_posix()
   if rel in retired:continue
   if folder==music and rel not in audio:continue
   if folder==project/'assets/audio' and rel not in {'SFX_WALL_RUN.wav','SFX_SWORD_PARRY.wav','SFX_WATER_STEP.wav'}:continue
   if folder.name=='gu_suchuan_rig_v2' and p.name not in ('gu_jian_template.glb','GuSuchuan-rig-v2.glb'):continue
   if p.name in {'asset-manifest.csv','RuntimePaths.json'}:continue
   if p.name=='manifest.json' and folder not in (root,chapter):continue
   assets.setdefault(rel,p)
for binding in bindings:
 path=binding['model']
 assets[path]=project/path
out=root/'distribution'
bundle=Path(sys.argv[1]) if len(sys.argv)>1 else out/'YongChang-V6.zip'
bundle.parent.mkdir(parents=True,exist_ok=True)
manifest=io.StringIO(newline='');w=csv.writer(manifest);w.writerow(['runtime_path','bytes','sha256','source'])
with zipfile.ZipFile(bundle,'w',compression=zipfile.ZIP_DEFLATED,compresslevel=3) as z:
 for name,p in sorted(assets.items()):
  data=p.read_bytes();z.writestr('playdata/'+name,data);w.writerow([name,len(data),hashlib.sha256(data).hexdigest(),p.relative_to(project).as_posix()])
 z.writestr('playdata/asset-manifest.csv',manifest.getvalue().encode('utf-8-sig'))
 z.write(root/'run.ps1','run.ps1')
 z.write(root/'README.md','README.md')
 for doc in ('SCENE_REBUILD_R03.md','scene-rebuild-asset-index.csv','V6RetiredModels.json'):
  z.write(root/doc,doc)
print(f'{len(assets)} runtime files, {bundle.stat().st_size:,} bytes')
