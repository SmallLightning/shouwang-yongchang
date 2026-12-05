import json,runpy,sys
from pathlib import Path
import numpy as np

before,after,helper,certificate=map(Path,sys.argv[1:])
h=runpy.run_path(str(helper)); p=runpy.run_path(str(certificate))
result={}
for label,path in [("v22",before),("v23",after)]:
 m=h['Model'](path)
 handles=[m.ids[f'Hand{s}'] for s in ('L','R')]
 hip=m.ids['Hips']; track=m.curves('CrossArms')
 times=np.linspace(0,1,481)
 def wrist(t):
    w=p['hip_space_poses'](m,h,track,float(t),hip,handles)
    return np.array([w[k][:3,3]*16 for k in handles])
 centers=np.array([wrist(t) for t in times])
 result[label]={
    'left_wrist_key_at_0p22':wrist(.22)[0].tolist(),
    'left_wrist_key_at_0p78':wrist(.78)[0].tolist(),
    'hold_at_0p5':wrist(.5).tolist(),
    'max_absolute_x_by_side':np.max(abs(centers[:,:,0]),axis=0).tolist(),
    'sampled_wrist_path_length_by_side':np.linalg.norm(np.diff(centers,axis=0),axis=2).sum(axis=0).tolist(),
 }
print(json.dumps({"units":"Blockbench units in Hips coordinates","sample_points":481,"results":result},indent=2))
