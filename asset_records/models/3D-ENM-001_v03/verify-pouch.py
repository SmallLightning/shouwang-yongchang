"""Verify the three-part clearance patch, preservation of animation data, and captured evidence."""
from collections import defaultdict
import hashlib,json,re,runpy,sys
from pathlib import Path

import numpy as np
from PIL import Image,ImageDraw,ImageFont

repo,work=map(Path,sys.argv[1:])
models=repo/'asset_records/models'
base=models/'3D-ENM-001_v02'
read=lambda p:json.loads(p.read_bytes())
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
editor=[read(folder/'assembly/model.bbmodel') for folder in (base,work)]
plan=read(work/'POUCH_PLAN.json')
changed=set(plan['transforms_bb'])
assert len(changed)==3
unmodified=[[element for element in data['elements'] if element['name'] not in changed] for data in editor]
assert unmodified[0]==unmodified[1] and len(unmodified[0])==111
assert editor[0]['groups']==editor[1]['groups']
assert editor[0]['animations']==editor[1]['animations']
assert sha(base/'assembly/atlas.png')==sha(work/'assembly/atlas.png')
glbkit=runpy.run_path(str(models/'3D-ENM-004_v01/appearance-v14-review/fit-coat-motion.py'))
def runtime(path):
    doc,buf=glbkit['glb'](path)
    acc=glbkit['accessor']
    skin=doc['skins'][0]
    joints=[doc['nodes'][node]['name'] for node in skin['joints']]
    bind=acc(doc,buf,skin['inverseBindMatrices'])
    channels={}
    for clip in doc['animations']:
        group={}
        for channel in clip['channels']:
            target=channel['target']
            sampler=clip['samplers'][channel['sampler']]
            group[doc['nodes'][target['node']]['name'],target['path']]=tuple(
                acc(doc,buf,sampler[key]) for key in ('input','output'))
        channels[clip['name']]=group
    attrs=doc['meshes'][0]['primitives'][0]['attributes']
    return joints,bind,channels,acc(doc,buf,attrs['POSITION'])

old,new=[runtime(folder/'assembly/character.glb') for folder in (base,work)]
assert old[0]==new[0] and len(new[0])==27
assert np.array_equal(old[1],new[1])
assert old[2].keys()==new[2].keys() and len(new[2])==8
for name,channels in old[2].items():
    assert channels.keys()==new[2][name].keys()
    for key,(times,values) in channels.items():
        actual_t,actual_v=new[2][name][key]
        np.testing.assert_allclose(times,actual_t,atol=1e-7,rtol=0)
        if key[1]=='rotation':
            actual_v=actual_v*np.where((values*actual_v).sum(axis=1,keepdims=True)<0,-1,1)
        np.testing.assert_allclose(values,actual_v,atol=5e-7,rtol=0)
assert len(old[3])==len(new[3])==2736
pouch={'belt folded wrap at left hip','small left pouch core','left pouch flap','fastening patch',
       'left plain loop side','left tool tag one','left tool tag two','left waist fastening dot',
       'left tool loop belt strap'}
audit=read(work/'checks/CANDIDATE.json')
old_audit=read(work/'checks/BASELINE.json')
assert audit['packed_sha256']==sha(work/'assembly/character.glb')
assert old_audit['packed_sha256']==sha(base/'assembly/character.glb')
count=audit['sample_count']
assert count==481 and len(audit['actions'])==8
retained={}
for clip,pairs in audit['actions'].items():
    protected=[n for n,v in pairs.items() if v['category'] in ('arm_clearance','leg_clearance') and v['volume_overlap']]
    assert not protected,(clip,protected)
    graph=defaultdict(set)
    for k,v in pairs.items():
        if v['category'] in ('pouch_stack','belt_attachment') and v['volume_overlap']==[[0,count-1]]:
            x,y=k.split(' | ')
            graph[x].add(y)
            graph[y].add(x)
    seen={'Hips/main waist belt'}
    todo=list(seen)
    while todo:
        peers=graph[todo.pop()]-seen
        seen.update(peers)
        todo.extend(peers)
    missing={'Hips/'+name for name in pouch}-seen
    assert not missing,(clip,missing)
    retired={}
    for kind in ('arm_clearance','leg_clearance'):
        rows=[v for v in old_audit['actions'][clip].values() if v['category']==kind]
        pix={i for row in rows for lo,hi in row['volume_overlap'] for i in range(lo,hi+1)}
        retired[kind]={'baseline_sample_points':len(pix),'candidate_sample_points':0}
    retained[clip]={'attached_parts':len(pouch),'clearance':retired}
cameradir=work/'camera'
dora=read(cameradir/'ACTION_INPUTS.json')
assert dora['BASE']['sha256']==sha(base/'assembly/character.glb')
assert dora['NEW']['sha256']==sha(work/'assembly/character.glb')
dora_capture=(cameradir/'DORA_STDOUT.txt').read_text(encoding='utf-8')
frames={}
for tag,clip,time in re.findall(r'\[ACTION\] FRAME (\w+) (\w+) ([\d.]+) 1080x720',dora_capture):
    file=cameradir/'frames'/f'{tag}.png'
    with Image.open(file) as im: assert im.size==(1080,720)
    frames[tag]={'clip':clip,'time':float(time),'sha256':sha(file)}
assert len(frames)==16 and '[ACTION] DONE 16' in dora_capture
for tag,item in frames.items():
    if tag.endswith('_BASE'):
        pair=frames[tag[:-4]+'NEW']
        assert (item['clip'],item['time'])==(pair['clip'],pair['time'])
bndir=work/'blockbench'
shots=[]
for key,folder in [('BASE',base),('NEW',work)]:
    shot=read(bndir/f'{key}_POSED_SHOTS.json')
    assert shot['source_sha256']==sha(folder/'assembly/model.bbmodel') and shot['version']=='5.2.2'
    assert shot['clip']=='CrossArms' and len(shot['shots'])==5
    shots.append(shot)
assert shots[0]['shots']==shots[1]['shots'] and shots[0]['t']==shots[1]['t']
rebuild=read(work/'REBUILD.json')
assert len(rebuild)==9
assert all(sha(work/x['path'])==x['sha256'] for x in rebuild)
(work/'RESULTS.json').write_text(json.dumps({'unchanged_editor_parts':111,'joints':27,'animations':8,
     'samples_per_clip':count,'vertices':2736,'attachments':retained,'dora_frames':frames},
     indent=2)+'\n',encoding='utf-8')
board=Image.new('RGB',(1216,465),'#f4eee4')
draw=ImageDraw.Draw(board)
font=lambda n:ImageFont.truetype('C:/Windows/Fonts/msyh.ttc',n)
draw.text((17,14),'左髋带环 · 交臂原生视口对照',font=font(27),fill='#26352e')
for i,(key,caption) in enumerate((('BASE','v02'),('NEW','v03'))):
    x=18+602*i
    draw.text((x,56),caption,font=font(17),fill='#26352e')
    with Image.open(bndir/'posed-frames'/f'{key}_THREEQ.png') as img:
        frame=img.convert('RGB')
        frame.thumbnail((590,385))
        board.paste(frame,(x,75))
board.save(work/'POUCH_COMPARISON.png')
print('protected clearance passed, connected parts across all clips:',len(pouch))
