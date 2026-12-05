"""Verify the corrected swing in native animation, skinned geometry, and same-time screenshots."""
import hashlib
import json
import re
import runpy
import sys
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont
import numpy as np

repo, work=map(Path,sys.argv[1:])
models=repo/'asset_records/models'
old=models/'3D-SOL-002_v06'
init=runpy.run_path(str(models/'3D-ENM-004_v01/appearance-v14-review/fit-coat-motion.py'))
Model=init['Model']
feet=runpy.run_path(str(models/'3D-ENM-004_v01/locomotion-v32-review/build-profile.py'))['shoe_vertices']
def read(p):
    return json.loads(p.read_bytes())
def sha(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()

native=read(work/'native/EXPORT.json')
assert native['version']=='5.2.2' and native['source_sha256']==sha(work/'assembly/model.bbmodel')
assert native['glb_sha256']==sha(work/'native/character.glb')
before,after=(Model(root/'assembly/character.glb') for root in (old,work))
expected={'ShinR','FootR'}
src=read(work/'assembly/model.bbmodel')
walk=next(clip for clip in src['animations'] if clip['name']=='Walk')
native_errors={}
def extract(actor, name):
    tracks=actor.curves('Walk')[actor.ids[name]]
    time,values=tracks['rotation']
    return time,values
for bone in expected:
    t,v=extract(after,bone)
    keys=next(track for track in walk['animators'].values() if track['name']==bone)['keyframes']
    times=np.array([k['time'] for k in keys])
    radians=np.deg2rad([float(k['data_points'][0]['x']) for k in keys])/2
    q=np.c_[np.sin(radians),np.zeros((len(t),2)),np.cos(radians)]
    v=np.where((v*q).sum(1,keepdims=True)>=0,v,-v)
    assert len(keys)==481 and np.max(abs(t-times))<1e-7
    native_errors[bone]=float(abs(v-q).max())
assert max(native_errors.values())<1e-7

def rotation_series(actor):
    time,q=extract(actor,'ShinR')
    return time,np.rad2deg(np.unwrap(2*np.arctan2(q[:,0],q[:,3])))
series={}
for name,actor in (('BASE',before),('POSE',after)):
    t,v=rotation_series(actor)
    span=(t>=.9)&(t<.992)
    diffs=abs(np.diff(v))
    spans=np.flatnonzero(span[:-1] & span[1:])
    segment=int(spans[np.argmax(diffs[spans])])
    first=np.flatnonzero((t[:-1]>=.91)&(t[:-1]<.94))
    second=np.flatnonzero((t[:-1]>=.952)&(t[:-1]<.975))
    series[name]={'time':t.tolist(),'degrees':v.tolist(),'max_step_full_cycle':float(diffs.max()),
                  'max_in_swing_window':float(diffs[segment]),'step_interval':[float(t[segment]),float(t[segment+1])],
                  'first_window_max':float(diffs[first].max()),'second_window_max':float(diffs[second].max())}
assert series['POSE']['max_in_swing_window']<3.4

old_contacts,new_contacts=(read(folder/'checks/WALK_CONTACTS.json') for folder in (old,work))
assert old_contacts['packed_sha256']==sha(old/'assembly/character.glb')
assert new_contacts['packed_sha256']==sha(work/'assembly/character.glb')
assert old_contacts['sample_count']==new_contacts['sample_count']==481
internal={'same_bone_attachment','same_knee_layers','same_shin_boot'}
def outside(a):
    return {name:row for name,row in a['actions']['Walk'].items() if row['category'] not in internal and row['volume_overlap']}
assert outside(old_contacts)==outside(new_contacts) and len(outside(new_contacts))==52
for category,bone in (('same_knee_layers','Thigh'),('same_shin_boot','Foot')):
    for side in 'LR':
        spans={i for name,pair in new_contacts['actions']['Walk'].items() if pair['category']==category and f'{bone}{side}/' in name
               for start,end in pair['volume_overlap'] for i in range(start,end+1)}
        assert len(spans)==481

scale=16/33.585
clearance={}
maximum_pitch_error=0.
for mode,actor in (('BASE',before),('POSE',after)):
    rt=feet(actor)['FootR']
    curve=actor.curves('Walk')
    t=np.linspace(436/480,475/480,626)
    lowest=[]
    for ts in t:
        transform=actor.world(curve,float(ts))[actor.ids['FootR']]
        if mode=='POSE':
            reference=before.world(before.curves('Walk'),float(ts))[before.ids['FootR']]
            maximum_pitch_error=max(maximum_pitch_error,float(abs(transform[:3,:3]-reference[:3,:3]).max()))
        lowest.append(float((rt@transform[1]).min()*scale))
    clearance[mode]={'lowest':min(lowest),'highest':max(lowest)}
assert clearance['POSE']['lowest'] > .0003 and maximum_pitch_error < 1e-6

log=(work/'DORA_STDOUT.txt').read_text(encoding='utf-8')
assert '[WALKFIT] BOOT 1.10.2.17' in log and '[WALKFIT] DONE 12 24' in log
inputs=read(work/'DORA_INPUTS.json')
assert inputs['BASE.glb']==old_contacts['packed_sha256'] and inputs['POSE.glb']==new_contacts['packed_sha256']
assert inputs['profile.lua']==sha(work/'profile.lua')
frames={}
for tag,t,w,h,speed,z in re.findall(r'\[WALKFIT\] FRAME (\w+) ([\d.]+) (\d+)x(\d+) speed=([\d.]+) z=([\d.]+)',log):
    p=work/'frames'/(tag+'.png')
    assert Image.open(p).size==(1152,648)==(int(w),int(h))
    frames[tag]={'time':float(t),'speed':float(speed),'z':float(z),'sha256':sha(p)}
assert len(frames)==24
for tag,info in frames.items():
    assert info['speed']==.1
    if tag.endswith('_BASE'):
        new=frames[tag[:-4]+'POSE']
        assert info['time']==new['time'] and info['z']==new['z']
metrics={'angles':series,'shoe_angle_matrix_residual':maximum_pitch_error,'swing_clearance':clearance,
         'unchanged_external_contacts':len(outside(new_contacts)),'native_track_error':native_errors,
         'frames':frames,'dora_inputs':inputs}
(work/'SWING_EVIDENCE.json').write_text(json.dumps(metrics,indent=1)+'\n',encoding='utf-8')

paper='#f4eee4'
ink='#243831'
board=Image.new('RGB',(1266,905),paper)
pen=ImageDraw.Draw(board)
def title(x,y,label,size,fill=ink):
    pen.text((x,y),label,font=ImageFont.truetype('C:/Windows/Fonts/msyh.ttc',size),fill=fill)
title(20,14,'长枪兵 · 右腿摆动过渡',32)
title(20,62,'曲线来自原生导出，实拍以 0.1 倍速度冻结同一动作时点。',18)
title(20,104,'右膝局部角度（°）',18)
left,right,top,bottom=86,1180,157,365
def coordinate(x,y):
    return left+(x-.9)/.10*(right-left),bottom-(y+48)/50*(bottom-top)
for t in (.90,.92,.94,.96,.98,1.0):
    x,_=coordinate(t,0)
    pen.line((x,top,x,bottom),fill='#d3cbc0')
    title(x-18,bottom+7,f'{t:.2f}s',14)
for angle in (-40,-30,-20,-10,0):
    _,y=coordinate(.9,angle)
    title(22,y-8,str(angle),14)
    pen.line((left,y,right,y),fill='#d8d1c7')
for group,color,label in (('BASE','#9a533a','v06'),('POSE','#1f6a58','v07')):
    times=series[group]['time']
    points=series[group]['degrees']
    pen.line([coordinate(t,k) for t,k in zip(times,points) if .9-1e-6<=t<=1],fill=color,width=3)
    title(1054,126 if group=='BASE' else 148,label,15,color)
for col, label in enumerate(('v06','v07')):
    title(23+col*624,419,label,20)
for index,(tag,label) in enumerate((('FIRST_CHANGE','第一处'),('SECOND_PEAK','第二处'))):
    y=451+index*200
    title(20,y,f'{label}  {frames[tag+"_BASE"]["time"]:.4f}s',16)
    for col,k in enumerate(('BASE','POSE')):
        img=Image.open(work/'frames'/(tag+'_'+k+'.png')).convert('RGB').crop((270,190,870,604))
        img.thumbnail((595,164),Image.Resampling.LANCZOS)
        board.paste(img,(28+col*624+(595-img.width)//2,y+24))
title(20,876,'两版都使用同一条步态前进曲线，左支撑脚保持原动作。',15)
board.save(work/'SWING_COMPARISON.png')
print({key:{n:r[n] for n in ('max_step_full_cycle','first_window_max','second_window_max','step_interval')} for key,r in series.items()})
print('swing floor',clearance,'angle residual',maximum_pitch_error,'outside_pairs',len(outside(new_contacts)))
