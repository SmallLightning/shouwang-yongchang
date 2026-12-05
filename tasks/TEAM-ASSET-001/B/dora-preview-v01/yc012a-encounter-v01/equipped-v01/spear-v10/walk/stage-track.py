from pathlib import Path
import hashlib,json,runpy,sys
repo,stage,evidence=map(Path,sys.argv[1:])
base=repo/'asset_records/models/3D-VMD-008_v01/runtime-attachment-v01'
track=runpy.run_path(str(base/'equipment-follow/build-equipment-follow.py'))['write_track']
spec=runpy.run_path(str(base/'spear-shield-follow/build-spear-shield-follow.py'))['CASES']['spear'][1]
track.__globals__['PROPS']={'spear':spec}
track.__globals__['RATE']=240
target=stage/'C0_TRACK.lua'
actor=stage/'models/3D-SOL-002-v10.glb'
channels=track(actor,target)
sha=lambda path:hashlib.sha256(path.read_bytes()).hexdigest()
(evidence/'TRACK.json').write_text(json.dumps({'actor_sha256':sha(actor),'track_sha256':sha(target),
     'prop_sha256':sha(stage/'models/spear.glb'),'rate':240,'channels':channels},indent=2)+'\n',encoding='utf-8')
