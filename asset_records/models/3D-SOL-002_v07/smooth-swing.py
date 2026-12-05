"""Replace two isolated right-knee transitions and preserve ankle orientation."""
import json
import shutil
import sys
from pathlib import Path

import numpy as np

repo, out = map(Path, sys.argv[1:])
source = repo/'asset_records/models/3D-SOL-002_v06/assembly'
assembly = out/'assembly'
assert out.resolve().drive.upper()=='D:'
assembly.mkdir(parents=True)
model = json.loads((source/'model.bbmodel').read_bytes())
walk = next(clip for clip in model['animations'] if clip['name']=='Walk')
tracks={bone['name']:bone for bone in walk['animators'].values()}
names=('ShinR','FootR')
existing={}
time=None
for name in names:
    keys=tracks[name]['keyframes']
    t=np.array([key['time'] for key in keys])
    q=np.array([[float(key['data_points'][0][axis]) for axis in 'xyz'] for key in keys])
    assert len(t)==481 and np.all(q[:,1:]==0)
    assert time is None or np.array_equal(time,t)
    time=t
    existing[name]=q[:,0].copy()

shin=existing['ShinR'].copy()
def hermite(first, last, rise, fall):
    h=last-first
    u=np.arange(h+1)/h
    a,b=existing['ShinR'][[first,last]]
    shin[first:last+1]=((2*u**3-3*u**2+1)*a + (u**3-2*u**2+u)*h*rise
                       +(-2*u**3+3*u**2)*b +(u**3-u**2)*h*fall)
def incoming(i):
    values=existing['ShinR']
    return values[i]-values[i-1]
def outgoing(i):
    values=existing['ShinR']
    return values[i+1]-values[i]

hermite(436,454,incoming(436),outgoing(454))
hermite(457,467,incoming(457),0.)
hermite(467,475,0.,outgoing(475))
assert max(shin)<=1e-6
delta=shin-existing['ShinR']
new={'ShinR':shin,'FootR':existing['FootR']-delta}
changes={}
for name in names:
    changed=np.flatnonzero(np.abs(new[name]-existing[name])>1e-9)
    for i in changed:
        tracks[name]['keyframes'][i]['data_points'][0]['x']=repr(float(new[name][i]))
    changes[name]={'count':len(changed),'first':float(time[changed[0]]),'last':float(time[changed[-1]])}
(assembly/'model.bbmodel').write_text(json.dumps(model,ensure_ascii=False,separators=(',',':')),encoding='utf-8')
for file in ('atlas.png','packing.json'):
    shutil.copyfile(source/file,assembly/file)
(out/'SWING_PLAN.json').write_text(json.dumps({
    'base':'3D-SOL-002_v06','clip':'Walk','changed_keys':changes,
    'cubic_windows':[[float(time[a]),float(time[b])] for a,b in ((436,454),(457,467),(467,475))],
    'original_toe_pitch_preserved':True,
    'maximum_right_shin_step_deg_before_after':[float(np.abs(np.diff(r)).max()) for r in (existing['ShinR'],shin)],
},indent=2)+'\n',encoding='utf-8')
