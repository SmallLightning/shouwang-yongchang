"""Compare packed Grounding translations, shoe height and non-Walk identity."""
import hashlib
import json
import runpy
import sys
from pathlib import Path

import numpy as np

repo, work = map(Path, sys.argv[1:])
assets = repo / 'asset_records/models'
base = assets / '3D-SOL-002_v04/assembly/character.glb'
source = repo / 'tasks/TEAM-ASSET-001/B/dora-preview-v01/walk-contact-v01/forward-travel-v04'
walker = runpy.run_path(str(source/'build-moving-contact.py'))
helpers = runpy.run_path(str(assets/'3D-ENM-004_v01/appearance-v14-review/fit-coat-motion.py'))
model_type = helpers['Model']
asset_paths = {'BASE': base, 'LEGS': work/'legs/assembly/character.glb',
               'FULL': work/'full/assembly/character.glb'}
donor = model_type(source/'candidates/3D-SOL-002/moving-contact.glb')
modes = {key: model_type(path) for key,path in asset_paths.items()}
joints = modes['BASE'].doc['skins'][0]['joints']
assert len(joints) == 27
layers = {'Hips', *(f'{stem}{side}' for stem in ('Thigh','Shin','Foot') for side in 'LR')}

def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()
def mesh(model):
    primitive, = model.doc['meshes'][0]['primitives']
    attrs = primitive['attributes']
    return {name: model.acc(index) for name,index in attrs.items()} | {'indices': model.acc(primitive['indices'])}
def textures(model):
    result = []
    for image in model.doc['images']:
        view = model.doc['bufferViews'][image['bufferView']]
        start = view.get('byteOffset',0)
        result.append(hashlib.sha256(model.data[start:start+view['byteLength']]).hexdigest())
    return result
def channels(model, clip):
    return {model.nodes[node]['name']: group for node,group in model.curves(clip).items()}
def same(before, after):
    assert before.keys() == after.keys()
    err = 0.
    for kind,(t0,p0) in before.items():
        t1,p1 = after[kind]
        assert len(t0) == len(t1), (kind,len(t0),len(t1))
        assert np.max(np.abs(t0-t1)) < 1e-7
        if kind=='rotation':
            p1 = np.where((p0*p1).sum(axis=1,keepdims=True) >= 0,p1,-p1)
        err = max(float(np.max(abs(p0-p1))),err)
    return err

model=modes['BASE']
alt=model_type(work/'fixed-thigh/assembly/character.glb')
attrs=mesh(model)
assert all(np.array_equal(v,mesh(alt)[k]) for k,v in attrs.items())
assert alt.nodes==model.nodes and textures(alt)==textures(model)
shapes=runpy.run_path(str(assets/'3D-ENM-004_v01/locomotion-v32-review/build-profile.py'))['shoe_vertices'](model)
t=np.linspace(0,1,1920)
track=walker['positions'](alt,shapes,alt.curves('Walk'),t)
r,l=[track[side][:,:,1].min(axis=1) for side in 'RL']
intend=np.where((t<.5)|(t==1),r,l)
stride=[]
for i in range(len(t)-1):
 side='R' if (t[i]+t[i+1])*.5<.5 else 'L'
 pair=track[side][i:i+2]
 k=int(((pair[0]+pair[1])*.5)[:,1].argmin())
 stride.append(pair[1,k,2]-pair[0,k,2])
raw=np.array(stride)
walk=alt.curves('Walk')
seam=walker['seam_jump'](alt,walk)
print('fixed thigh',float(min(r.min(),l.min())),float(intend.max()),float(raw.min()),int((raw<-1e-7).sum()),float(np.abs(raw[raw<0]).sum()),float(raw.sum()),seam)
stats={'min_sole':float(min(r.min(),l.min())),'max_stance':float(intend.max()),'min_forward_step':float(raw.min()),'negative_steps':int((raw<-1e-7).sum()),'backtrack_distance':float(np.abs(raw[raw<0]).sum()),'total_distance':float(raw.sum()),'hips_seam':seam,'glb_sha256':sha(work/'fixed-thigh/assembly/character.glb')}
(work/'FIXED_THIGH.json').write_text(json.dumps(stats,indent=2)+'\n',encoding='utf-8')
profile=np.r_[0,np.cumsum(np.maximum(raw,0.))]
duration=np.linspace(0,1,481)
packed_profile=np.interp(duration,t,profile)
row=','.join(f'{z:.10f}' for z in packed_profile)
(work/'fixed-thigh/profile.lua').write_text(f'return {{rate=480,distance={float(profile[-1]):.10f},walk={{{row}}}}}\n'.replace('\\n','\n'), encoding='utf8')
(work/'fixed-thigh/TRAVEL_TABLE.json').write_text(json.dumps({'sample_rate':480,'distance':float(profile[-1]),'values':packed_profile.tolist()},indent=1)+'\n',encoding='utf-8')
negative=np.flatnonzero(raw < -1e-7)
split=np.split(negative,np.where(np.diff(negative)>1)[0]+1)
ranges=[{'start':float(t[group[0]]),'end':float(t[group[-1]+1]),'backtrack':float(-raw[group].sum())} for group in split if len(group)]
stats['backtrack_windows']=ranges
stats['dense_samples']=len(t)
stats['heights_dora']={'right':r.tolist(),'left':l.tolist()}
(work/'FIXED_THIGH.json').write_text(json.dumps(stats,indent=2)+'\n',encoding='utf8')
print(ranges)