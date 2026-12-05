"""Measure incidental mounted prop crossings over the current exported Walk clip."""
import hashlib,json,runpy,sys
from pathlib import Path
import numpy as np

repo,stage,work=map(Path,sys.argv[1:])
root=repo/'asset_records/models'
p=root/'3D-VMD-008_v01/runtime-attachment-v01'
tool=runpy.run_path(str(p/'equipped-walk-v04/check-equipped-crossings.py'))
tool["positive_control"]()
helper=tool["load"](p/'equipment-follow/build-equipment-follow.py')
math3d=runpy.run_path(str(root/'3D-ENM-004_v01/appearance-v14-review/fit-coat-motion.py'))
mount=json.loads((stage/'GEAR.json').read_bytes())['spear']
actor=stage/'models/3D-SOL-002-v10.glb'
prop=stage/'models/spear.glb'
mesh,labels=tool['prop_geometry'](helper.fixture,math3d['accessor'],prop)
m=math3d['Model'](actor)
phases=np.linspace(0,1,481)
result=tool['inspect'](m,{'spear':(mesh,labels,mount)},math3d['quaternion_matrix'],helper.rotation_yxz,phases)
out={"result":result,"samples":len(phases),"clip":"Walk","actor_sha256":hashlib.sha256(actor.read_bytes()).hexdigest(),
     "prop_sha256":hashlib.sha256(prop.read_bytes()).hexdigest()}
(work/'WALK_CONTACT.json').write_text(json.dumps(out,indent=2)+'\n',encoding='utf-8')
row=result['body']['spear']
print("Walk",row['crossing_frames'],row['allowed_grip_frames'],row['crossings_by_bone_and_group'])
