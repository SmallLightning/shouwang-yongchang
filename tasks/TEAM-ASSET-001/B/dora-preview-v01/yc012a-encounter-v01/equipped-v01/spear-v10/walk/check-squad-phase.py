"""Screen three displayed squad slots against independently phased walk poses."""
import itertools,json,runpy,sys
from pathlib import Path
import numpy as np

repo,stage,out=map(Path,sys.argv[1:])
root=repo/'asset_records/models'
attach=root/'3D-VMD-008_v01/runtime-attachment-v01'
check=runpy.run_path(str(attach/'equipped-walk-v04/check-equipped-crossings.py'))
check['positive_control']()
kit=check['load'](attach/'equipment-follow/build-equipment-follow.py')
math3d=runpy.run_path(str(root/'3D-ENM-004_v01/appearance-v14-review/fit-coat-motion.py'))
mesh,_=check['prop_geometry'](kit.fixture,math3d['accessor'],stage/'models/spear.glb')
m=math3d['Model'](stage/'models/3D-SOL-002-v10.glb')
cfg=json.loads((stage/'GEAR.json').read_bytes())['spear']
local_rotation=math3d['quaternion_matrix'](kit.rotation_yxz(*cfg['angle']))
grip=mesh@local_rotation.T*cfg['scale']+np.array(cfg['offset'])
walk=m.curves('Walk')
skin=check['skinned_triangles'](m)
base=check['pose_triangles'](skin,m.world({},0))
scale=.7/float(np.ptp(base[...,1]))
flip=np.array([-1,1,-1])*scale
foot=-float(base[...,1].min())*scale
phases=np.arange(31)/31
poses=[]
for time in phases:
    pose=m.world(walk,float(time))
    hand=pose[m.ids[cfg['bone']]]
    poses.append((check['pose_triangles'](skin,pose)*flip,(grip@hand[:3,:3].T+hand[:3,3])*flip))

keys=('gear_body','body_gear','gear_gear')
totals={}
for i,j in itertools.combinations((1,2,3),2):
    a=np.array([(i-2)*.33,foot,(i%2)*.18])
    b=np.array([(j-2)*.33,foot,(j%2)*.18])
    left=[(body+a,prop+a) for body,prop in poses]
    right=[(body+b,prop+b) for body,prop in poses]
    overlap={k:[] for k in keys}
    for ai,(x,g) in enumerate(left):
        for bi,(y,h) in enumerate(right):
            for k,pa,pb in zip(keys,(g,x,g),(y,h,h)):
                lo_a,hi_a=pa.min((0,1)),pa.max((0,1))
                lo_b,hi_b=pb.min((0,1)),pb.max((0,1))
                if np.any(lo_a>hi_b+1e-7) or np.any(lo_b>hi_a+1e-7):
                    continue
                n=len(check['overlaps'](pa,pb)[0])
                if n:
                    overlap[k].append([int(ai),int(bi),n])
    totals[f'{i}-{j}']={k:{'count':len(v),'max_triangle_pairs':max((i[2] for i in v),default=0),'phase_indices':v}
                       for k,v in overlap.items()}
    print(f'{i}-{j}', {k:d['count'] for k,d in totals[f'{i}-{j}'].items()},flush=True)
out.write_text(json.dumps({'phase_samples':phases.tolist(),'pair_count_each':len(phases)**2,
                            'slot_pairs':totals},indent=2)+'\n',encoding='utf-8')
