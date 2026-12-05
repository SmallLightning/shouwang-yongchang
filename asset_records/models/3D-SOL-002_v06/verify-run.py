"""Link the authored seam fix to the checked native animation and Dora running frames."""
import hashlib
import json
import re
import runpy
import sys
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont
import numpy as np

repo, root = map(Path,sys.argv[1:])
models=repo/'asset_records/models'
previous=models/'3D-SOL-002_v05/fixed-thigh'
owner=repo/'tasks/TEAM-ASSET-001/B/dora-preview-v01/walk-contact-v01/forward-travel-v04'
model=runpy.run_path(str(models/'3D-ENM-004_v01/appearance-v14-review/fit-coat-motion.py'))['Model']
native_replay=runpy.run_path(str(owner/'verify-forward-travel.py'))['native_replay']
foot_vertices=runpy.run_path(str(models/'3D-ENM-004_v01/locomotion-v32-review/build-profile.py'))['shoe_vertices']
scale=16/33.585
def sha(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()
def read(p):
    return json.loads(p.read_bytes())

def support_pairs(checks):
    return {key:row for key,row in checks['actions']['Walk'].items() if row['volume_overlap']}

baseline, new = (read(p/'WALK_CONTACTS.json') for p in (previous,root/'checks'))
assert baseline['packed_sha256']==sha(previous/'assembly/character.glb')
assert new['packed_sha256']==sha(root/'assembly/character.glb')
assert baseline['sample_count']==new['sample_count']==481
a,b=map(support_pairs,(baseline,new))
allow={'same_bone_attachment','same_knee_layers','same_shin_boot'}
outside=lambda x:{n:y for n,y in x.items() if y['category'] not in allow}
starts,ends=outside(a),outside(b)
assert starts.keys()==ends.keys() and len(ends)==52
for part,old in starts.items():
    assert ends[part]['volume_overlap']==old['volume_overlap']
    assert abs(ends[part]['max_penetration_BB']-old['max_penetration_BB'])<.0001
joins={}
for side in 'LR':
    joins[side]={}
    for kind in ('same_knee_layers','same_shin_boot'):
        def track(values):
            return {i for key,record in values.items()
                    if record['category']==kind and (f'Thigh{side}/' in key or f'Foot{side}/' in key)
                    for first,last in record['volume_overlap'] for i in range(first,last+1)}
        joins[side][kind]=[len(track(values)) for values in (a,b)]
        assert joins[side][kind]==[481,481]

inputs=read(root/'DORA_INPUTS.json')
assert inputs['BASE.glb']==baseline['packed_sha256']
assert inputs['POSE.glb']==inputs['SYNC.glb']==new['packed_sha256']
assert inputs['profile.lua']==sha(root/'profile.lua')
before,after=map(model,(previous/'assembly/character.glb',root/'assembly/character.glb'))
native=read(root/'native/EXPORT.json')
assert native['version']=='5.2.2'
assert native['source_sha256']==sha(root/'assembly/model.bbmodel')
assert native['glb_sha256']==sha(root/'native/character.glb')
data=read(root/'assembly/model.bbmodel')
changed_tracks={'Hips','ShinL','ShinR','FootL','FootR'}
errors={}
walk=next(clip for clip in data['animations'] if clip['name']=='Walk')
for track in walk['animators'].values():
    name=track['name']
    if name not in changed_tracks:
        continue
    keys=track['keyframes']
    fields=after.curves('Walk')[after.ids[name]]
    kind,=fields
    t,v=fields[kind]
    origin=np.array([key['time'] for key in keys])
    points=np.array([[float(k['data_points'][0][axis]) for axis in 'xyz'] for k in keys])
    assert len(t)==481 and np.max(abs(t-origin))<1e-7
    if kind=='rotation':
        radians=np.deg2rad(points[:,0])/2
        comparison=np.c_[np.sin(radians),np.zeros((len(t),2)),np.cos(radians)]
        v=np.where((v*comparison).sum(1,keepdims=True)>=0,v,-v)
    else:
        comparison=points/16+after.nodes[after.ids[name]]['translation']
    errors[name]=float(abs(comparison-v).max())
assert set(errors)==changed_tracks and max(errors.values())<1e-7

log=(root/'DORA_STDOUT.txt').read_text(encoding='utf-8')
assert '[WALKFIT] BOOT 1.10.2.17' in log
count=re.search(r'\[WALKFIT\] DONE (\d+) 27',log)
assert count
paths={m:[] for m in ('BASE','POSE','SYNC')}
for index,key,t,z in re.findall(r'\[WALKFIT\] PATH (\d+) (\w+) ([\d.]+) ([\d.]+)',log):
    paths[key].append(dict(index=int(index),elapsed=float(t),z=float(z)))
assert all(len(v)==int(count[1]) for v in paths.values())
assert all(a['elapsed']==b['elapsed']==c['elapsed'] and a['index']==b['index']==c['index']
           for a,b,c in zip(*paths.values()))
scenes={name:(before if name=='BASE' else after) for name in paths}
live={mode:native_replay(scenes[mode],foot_vertices(scenes[mode]),rows) for mode,rows in paths.items()}
frames={}
for name,t,width,height,index in re.findall(r'\[WALKFIT\] FRAME (\w+) ([\d.]+) (\d+)x(\d+) (\d+)',log):
    f=root/'frames'/(name+'.png')
    assert Image.open(f).size==(int(width),int(height))==(1152,648)
    frames[name]={'time':float(t),'path_index':int(index),'sha256':sha(f)}
assert len(frames)==27
for name,row in frames.items():
    if name.endswith('_BASE'):
        assert all(frames[name[:-4]+k]['time']==row['time'] for k in ('POSE','SYNC'))
authored=read(root/'FOOT_HANDOFF.json')
# Use a shared circular frame sample for the chart. Right-foot toe/heel contact remains on the same sole edge here.
chart_times=np.linspace(0,.044,221)
lines={}
for label,actor in (('v05',before),('v06',after)):
    shoe=foot_vertices(actor)['FootR']
    tracks=actor.curves('Walk')
    z=[]
    for t in chart_times:
        transform=actor.world(tracks,t)[actor.ids['FootR']]
        points=(shoe@transform.T)*scale
        z.append(float(points[points[:,1].argmin(),2]))
    values=np.array(z)
    lines[label]=values-values[0]
payload={'editor_runtime_component_error':errors,'native_version':native['version'],
         'paired_shape':{'outside_pairs':len(ends),'seams':joins},
         'asset_hashes':inputs,'frame':frames,'path':paths,'metrics':live,
         'curve_chart':{'time_seconds':chart_times.tolist(),'low_right_sole_z_relative':{k:v.tolist() for k,v in lines.items()}}}
(root/'DORA_HANDOFF.json').write_text(json.dumps(payload,ensure_ascii=False,indent=1)+'\n',encoding='utf-8')

ink='#203631'
paper='#f4eee4'
def text(draw,x,y,label,size,color=ink):
    draw.text((x,y),label,fill=color,font=ImageFont.truetype('C:/Windows/Fonts/msyh.ttc',size))
board=Image.new('RGB',(1264,894),paper)
d=ImageDraw.Draw(board)
text(d,18,16,'长枪兵 · 循环开头的支撑脚',30)
text(d,18,61,'同一套裤鞋。两列各使用该版步态前进曲线，实拍冻结在相同动作时点。',17)
text(d,18,101,'新一圈右鞋最低点沿步行方向的位移（Dora 试景单位）',18)
rect=(80,164,1177,367)
ymin=-.014
ymax=max(.012,max(np.max(line) for line in lines.values())+.001)
def pt(t,y):
    return rect[0]+t/.044*(rect[2]-rect[0]),rect[3]-(y-ymin)/(ymax-ymin)*(rect[3]-rect[1])
d.line((*pt(0,0),*pt(.044,0)),fill='#8c877e',width=1)
for t in (0,.01,.02,.03,.04):
    xx,_=pt(t,0)
    d.line((xx,rect[1],xx,rect[3]),fill='#d8d0c4',width=1)
    text(d,xx-9,378,str(round(t*1000)),14)
for y in (-.01,0,.01):
    _,yy=pt(0,y)
    text(d,19,yy-8,f'{y:+.02f}',13)
for name, color in (('v05','#9a533a'),('v06','#226957')):
    d.line([pt(t,y) for t,y in zip(chart_times,lines[name])],fill=color,width=3)
    text(d,1024,131 if name=='v05' else 151,name,15,color)
text(d,1100,378,'毫秒',14)
for col, title in enumerate(('v05 · 循环原样','v06 · 提前留出膝弯余量')):
    text(d,26+col*620,419,title,20)
for row, (tag, name) in enumerate((('AFTER_LOOP','循环开头'),('NEXT_STEP','交接后'))):
    y=454+row*195
    text(d,20,y,f'{name}  {frames[tag+"_BASE"]["time"]:.3f}s',16)
    for j, mode in enumerate(('BASE','SYNC')):
        screen=Image.open(root/'frames'/(tag+'_'+mode+'.png')).convert('RGB').crop((244,187,950,560))
        screen.thumbnail((582,162),Image.Resampling.LANCZOS)
        board.paste(screen,(23+j*620+(582-screen.width)//2,y+26))
text(d,20,851,'曲线来自实际 GLB 鞋底顶点，实拍显示原生 Dora 运行。',15)
board.save(root/'HANDOFF_COMPARISON.png')
print('poses',len(frames),'checks',len(ends),joins,'frame_replay',live)
