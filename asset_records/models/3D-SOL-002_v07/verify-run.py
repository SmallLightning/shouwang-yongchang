"""Compare two identical root paths in the normal-speed native replay."""
import hashlib
import json
import re
import runpy
import sys
from pathlib import Path

from PIL import Image
import numpy as np

repo, out=map(Path,sys.argv[1:])
models=repo/'asset_records/models'
prior=models/'3D-SOL-002_v06/assembly/character.glb'
candidate=out/'assembly/character.glb'
folder=out/'full-speed'
owner=repo/'tasks/TEAM-ASSET-001/B/dora-preview-v01/walk-contact-v01/forward-travel-v04'
model=runpy.run_path(str(models/'3D-ENM-004_v01/appearance-v14-review/fit-coat-motion.py'))['Model']
replay=runpy.run_path(str(owner/'verify-forward-travel.py'))['native_replay']
vertices=runpy.run_path(str(models/'3D-ENM-004_v01/locomotion-v32-review/build-profile.py'))['shoe_vertices']
def sha(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()
log=(folder/'DORA_STDOUT.txt').read_text(encoding='utf-8')
assert '[WALKFIT] BOOT 1.10.2.17' in log
status=re.search(r'\[WALKFIT\] DONE (\d+) 27',log)
assert status
hashes=json.loads((folder/'DORA_INPUTS.json').read_bytes())
assert hashes['BASE.glb']==sha(prior) and hashes['POSE.glb']==hashes['SYNC.glb']==sha(candidate)
assert hashes['profile.lua']==sha(folder/'profile.lua')
paths={mode:[] for mode in ('BASE','POSE','SYNC')}
for number,mode,t,p in re.findall(r'\[WALKFIT\] PATH (\d+) (\w+) ([\d.]+) ([\d.]+)',log):
    paths[mode].append({'index':int(number),'elapsed':float(t),'z':float(p)})
assert all(len(row)==int(status[1]) for row in paths.values())
assert paths['BASE']==paths['SYNC']
results={}
for mode,rows in paths.items():
    actor=model(prior if mode=='BASE' else candidate)
    results[mode]=replay(actor,vertices(actor),rows)
for key in ('stance_max_height','sagittal_abs_slip','scheduled_foot_abs_slip'):
    assert abs(results['BASE'][key]-results['SYNC'][key])<1e-7
frames={}
for tag,t,w,h,index in re.findall(r'\[WALKFIT\] FRAME (\w+) ([\d.]+) (\d+)x(\d+) (\d+)',log):
    file=folder/'frames'/(tag+'.png')
    assert Image.open(file).size==(int(w),int(h))==(1152,648)
    frames[tag]={'time':float(t),'path_index':int(index),'sha256':sha(file)}
assert len(frames)==27
(folder/'DORA_REPLAY.json').write_text(json.dumps({'runtime':'1.10.2.17','speed':1,'path_sample_count':int(status[1]),
      'profiles_raw_digest':hashes['profile.lua'],'paths':paths,'frames':frames,'replay':results},indent=1)+'\n',encoding='utf-8')
print(results)
