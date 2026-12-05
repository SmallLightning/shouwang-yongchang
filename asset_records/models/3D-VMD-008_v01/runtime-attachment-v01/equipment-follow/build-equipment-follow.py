
"""Build an isolated third-person attachment trial using project GLBs."""
import bisect
import hashlib
import importlib.util
import json
import math
import sys
from pathlib import Path

here=Path(__file__).resolve().parent
spec=importlib.util.spec_from_file_location('follow_fixture',here.parent/'sidecar-follow/build-follow-fixture.py')
fixture=importlib.util.module_from_spec(spec)
spec.loader.exec_module(fixture)

RATE=120
ACTOR='3D-SOL-001_v01/assembly/character.glb'
PROPS={
    'bow':{
        'source':'3D-WPN-004_v01/3D-WPN-004_bow_DRAFT_v01.glb','bone':'HandL',
        'groups':['bow_stepped_body','bow_grip','bow_visual_string'],
        'asset_pivot':[-.001875,1.00625,0],
        'offset':[-.035,-.103,-.055],'angle':[12,-45,0],'scale':.69,
        'check_points':[[0,0,0],[-.23,.52,.03],[.02,-.55,-.02]],
    },
    'quiver':{
        'source':'3D-WPN-006_v01/3D-WPN-006_quiver_DRAFT_v01.glb','bone':'Chest',
        'groups':['quiver_body','visible_tail_markers'],
        'asset_pivot':[0,.355,0],
        'offset':[.065,-.035,.230],'angle':[0,-4,28],'scale':.92,
        'check_points':[[0,0,0],[.04,.33,.06],[-.04,-.31,-.035]],
    },
    'scabbard':{
        'source':'3D-WPN-002_v01/3D-WPN-002_saber_DRAFT_v01.glb','bone':'Hips',
        'groups':['saber_scabbard'],'asset_pivot':[.63875,1.403125,0],
        'offset':[.30,-.020,.122],'angle':[-10,-9,20],'scale':.59,
        'check_points':[[0,0,0],[-.12,-1.18,-.035],[.10,-.31,.02]],
    },
}
def product(a,b):
    x,y,z,w=a
    i,j,k,s=b
    return w*i+x*s+y*k-z*j,w*j-x*k+y*s+z*i,w*k+x*j-y*i+z*s,w*s-x*i-y*j-z*k

def axis(degrees,index):
    h=math.radians(degrees)/2
    value=[0.0,0.0,0.0,math.cos(h)]
    value[index]=math.sin(h)
    return value

def rotation_yxz(yaw,pitch,roll):
    return product(axis(yaw,1),product(axis(pitch,0),axis(roll,2)))

def chain_for(doc,bone):
    by_name={node['name']:i for i,node in enumerate(doc['nodes'])}
    parent={child:i for i,node in enumerate(doc['nodes']) for child in node.get('children',[])}
    chain=[by_name[bone]]
    while chain[-1] in parent:
        chain.append(parent[chain[-1]])
    return chain

def channels(doc,data,animation,chain):
    result={}
    for channel in animation['channels']:
        target=channel['target']
        if target['node'] not in chain:
            continue
        if target['path'] not in ('rotation','translation'):
            raise ValueError('Trial supports rotation and translation on the attachment chain')
        sample=animation['samplers'][channel['sampler']]
        assert sample.get('interpolation','LINEAR')=='LINEAR'
        times=[r[0] for r in fixture.read_float_rows(doc,data,sample['input'])]
        values=fixture.read_float_rows(doc,data,sample['output'])
        assert len(times)==len(values) and all(a<b for a,b in zip(times,times[1:]))
        result[target['node'],target['path']]=times,values
    return result

def value_at(samples,default,t,is_rotation):
    if samples is None:
        return default
    times,values=samples
    i=bisect.bisect_right(times,t)
    if i==0 or i==len(times):
        return values[0 if i==0 else -1]
    k=(t-times[i-1])/(times[i]-times[i-1])
    if is_rotation:
        return fixture.slerp(values[i-1],values[i],k)
    return tuple(a+(b-a)*k for a,b in zip(values[i-1],values[i]))

def add(a,b):
    return tuple(x+y for x,y in zip(a,b))

def sample_chain(nodes,chain,curves,t):
    sampled=[]
    for i in chain:
        node=nodes[i]
        assert 'matrix' not in node and node.get('scale',[1,1,1])==[1,1,1]
        q=value_at(curves.get((i,'rotation')),node.get('rotation',(0,0,0,1)),t,True)
        p=value_at(curves.get((i,'translation')),node.get('translation',(0,0,0)),t,False)
        sampled.append((p,q))
    return sampled

def point_world(sampled,local):
    # Transform each position through the hierarchy without composing rotations.
    for pos,q in sampled:
        local=add(fixture.rotate(q,local),pos)
    return local

def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()

def isolate_prop(original,target,group_names,pivot):
    model,data=fixture.read_glb(original)
    by_name={n['name']:n for n in model['nodes']}
    chosen=[]
    used=[]
    for name in group_names:
        node=by_name[name].copy()
        assert set(node)<={'mesh','name','translation'}
        node['translation']=[a-b for a,b in zip(node.get('translation',[0,0,0]),pivot)]
        used.append(model['meshes'][node['mesh']])
        node['mesh']=len(used)-1
        chosen.append(node)
    model.update(nodes=chosen,meshes=used,scenes=[{'nodes':list(range(len(chosen)))}],scene=0)
    fixture.write_glb(model,data,target)

def write_track(actor,generated):
    doc,data=fixture.read_glb(actor)
    clips={item['name']:item for item in doc['animations']}
    output={}
    channel_counts={}
    for name,spec in PROPS.items():
        chain=chain_for(doc,spec['bone'])
        props_rotation=rotation_yxz(*spec['angle'])
        points=[add(spec['offset'],fixture.rotate(props_rotation,[x*spec['scale'] for x in p])) for p in spec['check_points']]
        output[name]={}
        channel_counts[name]={}
        for clip in ('Idle','Walk'):
            curves=channels(doc,data,clips[clip],chain)
            channel_counts[name][clip]=len(curves)
            rows=[]
            prev=None
            for i in range(RATE+1):
                current=sample_chain(doc['nodes'],chain,curves,i/RATE)
                pos=point_world(current,spec['offset'])
                q=(0,0,0,1)
                for _,rot in current:
                    q=product(rot,q)
                if prev is not None and fixture.dot(q,prev)<0:
                    q=tuple(-x for x in q)
                prev=q
                samples=tuple(x for pt in points for x in point_world(current,pt))
                rows.append((*pos,*q,*samples))
            output[name][clip]=rows
    rows=['return {', f'rate={RATE},', 'config={']
    for name, cfg in PROPS.items():
        angles=','.join(str(x) for x in cfg['angle'])
        pts=','.join('{'+','.join(str(x) for x in point)+'}' for point in cfg['check_points'])
        rows.append(name+'={angle={'+angles+'}, points={'+pts+'}, scale='+str(cfg['scale'])+'},')
    rows+=['},', 'tracks={']
    for prop,clips in output.items():
        rows.append(prop+'={')
        for clip,rows_for_clip in clips.items():
            rows.append(clip+'={')
            rows.extend(' {'+','.join(f'{value:.9f}' for value in row)+'},' for row in rows_for_clip)
            rows.append('},')
        rows.append('},')
    rows+=['}', '}']
    generated.write_text('\n'.join(rows)+'\n',encoding='utf8')
    return channel_counts

def main(models,output):
    output.mkdir(parents=True,exist_ok=False)
    actor=models/ACTOR
    records={'actor':ACTOR,'actor_sha256':digest(actor),'fixture_only':True,'rate':RATE,'props':{}}
    for name,spec in PROPS.items():
        source=models/spec['source']
        isolated=output/(name+'.glb')
        isolate_prop(source,isolated,spec['groups'],spec['asset_pivot'])
        records['props'][name]={**spec,'original_sha256':digest(source),'isolated_sha256':digest(isolated)}
    track=output/'equipment_track.lua'
    records["chain_animation_channel_counts"]=write_track(actor,track)
    records['track_sha256']=digest(track)
    (output/'INPUTS.json').write_text(json.dumps(records,ensure_ascii=False,indent=2)+'\n',encoding='utf8')

if __name__=='__main__':
    main(*map(Path,sys.argv[1:]))
