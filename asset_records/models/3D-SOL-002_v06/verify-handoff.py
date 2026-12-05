"""Recompute the native shoe trajectories and build phase tables for both versions."""
import hashlib
import json
from pathlib import Path
import runpy
import sys
import numpy as np

repo, work = map(Path,sys.argv[1:])
assets=repo/'asset_records/models'
original=assets/'3D-SOL-002_v05/fixed-thigh/assembly/character.glb'
candidate=work/'assembly/character.glb'
helpers=runpy.run_path(str(assets/'3D-ENM-004_v01/appearance-v14-review/fit-coat-motion.py'))
model_type=helpers['Model']
vertices=runpy.run_path(str(assets/'3D-ENM-004_v01/locomotion-v32-review/build-profile.py'))['shoe_vertices']
walker=runpy.run_path(str(repo/'tasks/TEAM-ASSET-001/B/dora-preview-v01/walk-contact-v01/forward-travel-v04/build-moving-contact.py'))
def hash_file(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()

def clip(editor):
    return next(clip for clip in editor['animations'] if clip['name']=='Walk')
baseline=assets/'3D-SOL-002_v05/fixed-thigh/assembly/model.bbmodel'
start=json.loads(baseline.read_bytes())
end=json.loads((work/'assembly/model.bbmodel').read_bytes())
expected={'Hips','ShinL','ShinR','FootL','FootR'}
now=clip(end)
changed={}
changes=0
for uid, track in now['animators'].items():
    old=clip(start)['animators'][uid]
    if old==track:
        continue
    assert len(track['keyframes'])==len(old['keyframes'])==481
    assert track['name'] in expected
    assert [k['time'] for k in track['keyframes']]==[k['time'] for k in old['keyframes']]
    times=[k['time'] for x,k in zip(track['keyframes'],old['keyframes']) if x['data_points']!=k['data_points']]
    changed[track['name']]=times
    changes+=len(times)
    now['animators'][uid]=old
assert len(changed)==len(expected) and changes>0
assert end==start
assert hash_file(baseline.parent/'atlas.png')==hash_file(work/'assembly/atlas.png')
reference, fixed = map(model_type,(original,candidate))
assert reference.nodes==fixed.nodes and reference.doc['skins']==fixed.doc['skins']
def arrays(model):
    primitive=model.doc['meshes'][0]['primitives'][0]
    return {label:model.acc(idx) for label,idx in primitive['attributes'].items()} | {
        'indices':model.acc(primitive['indices']),
        'bind':model.acc(model.doc['skins'][0]['inverseBindMatrices']),
    }
revised_arrays=arrays(fixed)
assert all(np.array_equal(v,revised_arrays[k]) for k,v in arrays(reference).items())
def expect_tracks(model):
    return {name:{model.nodes[idx]['name']:paths for idx,paths in model.curves(name).items()}
            for name in [clip['name'] for clip in model.doc['animations']]}
a,b=map(expect_tracks,(reference,fixed))
assert a.keys()==b.keys() and len(a)==7
for clip_id,tracks in a.items():
    assert tracks.keys()==b[clip_id].keys()
    for bone,channels in tracks.items():
        if clip_id=='Walk' and bone in expected:
            continue
        for order,(t,x) in channels.items():
            t1,y=b[clip_id][bone][order]
            assert np.array_equal(t,t1) and np.array_equal(x,y)
def measure(path, fps):
    model=model_type(path)
    t=np.linspace(0,1,fps+1)
    curves=model.curves('Walk')
    feet={key:np.unique(np.round(row,9),axis=0) for key,row in vertices(model).items()}
    frames=walker['positions'](model,feet,curves,t)
    phases=(t[:-1]+t[1:])*.5
    low={key:frames[key][:,:,1].min(axis=1) for key in 'LR'}
    w=np.where(t<.5,low['R'],low['L'])
    raw=[]
    for i,phase in enumerate(phases):
        side='R' if phase<.5 else 'L'
        points=frames[side][i:i+2]
        idx=np.mean(points,axis=0)[:,1].argmin()
        raw.append(points[1,idx,2]-points[0,idx,2])
    signed=np.array(raw)
    ids=np.flatnonzero(signed< -1e-7)
    groups=np.split(ids,np.where(np.diff(ids)>1)[0]+1)
    windows=[{'from':float(t[g[0]]),'to':float(t[g[-1]+1]),'distance':float(-signed[g].sum())}
             for g in groups if len(g)]
    head,tail=(model.world(curves,k) for k in (0.,1.))
    stance_swing=np.minimum(low['L'],low['R'])
    swing=np.where(t<.5,low['L'],low['R'])
    result=dict(samples=len(t),minimum_step=float(signed.min()),negative_count=int(len(ids)),
                reverse_windows=windows,backtrack=float(-signed[ids].sum()),
                floor=float(stance_swing.min()),support_max=float(w.max()),
                lowest_swing_times=[float(t[swing<=.00030][0]),float(t[swing<=.00030][-1])],
                swing_near_floor_total_intervals_s=float(np.count_nonzero(np.maximum(swing[:-1],swing[1:])<=.00030)/fps),
                positions_matrices_seam_max=float(max(np.abs(a-b).max() for a,b in zip(head,tail))),
                hips_seam_60hz=walker['seam_jump'](model,curves))
    travel=np.r_[0,np.cumsum(np.maximum(signed,0.))]
    return result, np.interp(np.linspace(0,1,481),t,travel)
stats={}
profiles={}
for name,path in (('BASE',original),('NEW',candidate)):
    stats[name], _=measure(path,1920)
    stats[name+'_DENSE'], profiles[name]=measure(path,7680)
    stats[name]['phase_path_distance_each_cycle']=float(profiles[name][-1])
assert stats['NEW_DENSE']['negative_count']==0
assert stats['NEW_DENSE']['floor']>-.00030 and stats['NEW_DENSE']['support_max']<.00015
assert stats['NEW_DENSE']['positions_matrices_seam_max']<1e-7 and stats['NEW_DENSE']['hips_seam_60hz']<1e-6
lua=['return {rate=480,']
for key,row in profiles.items():
    values=','.join(f'{x:.10f}' for x in row)
    lua.append(f'{key}={{distance={row[-1]:.10f},walk={{{values}}}}},')
lua.append('}')
(work/'profile.lua').write_text('\n'.join(lua)+'\n',encoding='utf-8')
(work/'FOOT_HANDOFF.json').write_text(json.dumps({'statistics':stats,'changed_keyframes':changes,
   'first_last_changes':{key:[min(times),max(times)] for key,times in changed.items()},
   'digests':{'baseline':hash_file(original),'candidate':hash_file(candidate)}},indent=2)+'\n',encoding='utf-8')
for name,s in stats.items():
    print(name,s)
