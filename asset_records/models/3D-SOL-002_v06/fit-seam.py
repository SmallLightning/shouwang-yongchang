"""Compare near-seam pelvis clearance while retaining v05's fixed thigh and sole pitch."""
from pathlib import Path
import sys
import json
import numpy as np

repo, output = map(Path,sys.argv[1:])
previous = repo/'asset_records/models/3D-SOL-002_v05/fit-fixed-thigh.py'
template = previous.read_text(encoding='utf-8')
before, _, tail = template.partition('tracks = {name: []')
assert tail
scope={'__name__':'seam_profile'}
sys.argv=[sys.argv[0],str(repo),str(output)]
exec(compile(before,str(previous),'exec'),scope)
globals().update({k:v for k,v in scope.items() if not k.startswith('__')})
exec_ref = "tracks = {name: []"+tail
pose_code = exec_ref[:exec_ref.index("assembly=output/")]
tone = "    tracks['Hips'].append(hip - [0, lowering, 0])"
assert tone in pose_code
geometry = """
    hold, release = (.022, .075) if times[i] < .5 else (.020, .034)
    extra = relief * (1 - smoothstep((seam_distance[i] - hold) / (release - hold)))
    if extra:
        hip_angle, _, _, y, upper, lower = sides['R']
        assert hip_angle > 0
        # Keep the same shin branch. At the safe limit the local knee nears full extension.
        limit = -y - (upper+lower) * math.cos(hip_angle - math.radians(.15))
        extra = min(extra, max(0., limit-lowering))
        lowering += extra
"""
pose_code = pose_code.replace(tone,geometry+tone)
source_line="        found = min(expected,key=lambda new:abs(new-old_shin))"
pose_code=pose_code.replace(source_line,source_line+"\n        if extra and side == 'R':\n            assert theta < hip_angle + 1e-7\n            found = theta")
def candidate(relief):
    ns=scope | {'relief':relief}
    exec(compile(pose_code,str(previous),'exec'),ns)
    tracks=ns['tracks']
    mod={i:dict(channel) for i,channel in curves.items()}
    for name, values in tracks.items():
        if name=='Hips':
            mod[ids[name]]={'translation':(times,values)}
        else:
            mod[ids[name]]={'rotation':(times,np.array([walk['quaternion'](angle) for angle in values]))}
    verify=np.linspace(0,1,1920)
    poses=walk['positions'](model,shoes,mod,verify)
    drift=[]
    near=[]
    for i in range(len(verify)-1):
        phase=(verify[i]+verify[i+1])*.5
        name='R' if phase<.5 else 'L'
        other='L' if name=='R' else 'R'
        pair=poses[name][i:i+2]
        idx=((pair[0]+pair[1])*.5)[:,1].argmin()
        delta=pair[1,idx,2]-pair[0,idx,2]
        drift.append(delta)
        if np.max(poses[other][i:i+2,:,1].min(axis=1))<=.00030:
            near.append(i)
    raw=np.array(drift)
    minimum=float(min(v[:,:,1].min() for v in poses.values()))
    seam=walk['seam_jump'](model,mod)
    lowest_front=np.where(verify<.5,poses['R'][:,:,1].min(axis=1),poses['L'][:,:,1].min(axis=1))
    record={'relief_glb':relief,'backtrack':float(-raw[raw< -1e-7].sum()),'negative_frames':int((raw< -1e-7).sum()),
            'min_step':float(raw.min()),'stance_max':float(lowest_front.max()),
            'minimum_sole':minimum,'seam_velocity_delta':seam,'advance':float(np.maximum(raw,0).sum()),
            'low_swing_seconds':len(near)/1919}
    return record,tracks
results=[]
for margin in (.005,.006,.0065,.007,.0075,.008,.009):
    result,keys=candidate(margin)
    results.append(result)
    print(result)
    if result['negative_frames']==0 and result['minimum_sole']>-.00030:
        assembly=output/'assembly'
        assembly.mkdir(parents=True,exist_ok=False)
        walk['editor_candidate'](base/'model.bbmodel',assembly/'model.bbmodel','sol002-handoff-v06',times,keys,model)
        for name in ('atlas.png','packing.json'):
            shutil.copyfile(base/name,assembly/name)
        break
(output/'SEAM_CANDIDATES.json').write_text(json.dumps(results,indent=2)+'\n',encoding='utf-8')
