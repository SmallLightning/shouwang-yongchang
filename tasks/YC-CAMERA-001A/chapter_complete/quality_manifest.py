"""Describe the actual resources loaded by the isolated R1 runtime."""
import json,re,struct,math
def bounds(path):
    data=path.read_bytes()
    d=json.loads(data[20:20+struct.unpack_from('<I',data,12)[0]])
    a=[d['accessors'][p['attributes']['POSITION']] for m in d['meshes'] for p in m['primitives']]
    return [[min(x['min'][i] for x in a) for i in range(3)],[max(x['max'][i] for x in a) for i in range(3)]]
def extend(root,task,contract,rows,where,local,digest,js,add):
    folder=root/'quality_models'
    instances={o['id']:o for o in contract['instances']}
    bindings=dict(re.findall(r'\["([^"]+)"\]=\{path="quality_models/([^"]+)"\}',(root/'visual_bindings.lua').read_text()))
    proxy={'boat':'boatman','pei':'pei','de':'de','uncle':'uncle','merchant':'vendor','smith':'smith','farmer':'farmer','keeper':'resident','instructor':'instructor'}
    for r in rows:
        id=r['logical_id'];owner=instances.get(id,{}).get('owner')
        if owner in contract['buildings']:
            b=contract['buildings'][owner]
            r['semantic_sockets']=js({k:b[k] for k in ('hinge','opening','roofSocket','threshold','doorStand','footprint','facing','WHD') if k in b})
        name=bindings.get(instances.get(id,{}).get('variant'))
        if id=='BERTH_BOAT':name='moored-skiff.glb';r['world_position']=js([49.8,0,53.8])
        if id in proxy:name=proxy[id]+'-body.glb'
        if name:
            path=folder/name
            r.update(source_path=local(path),placeholder_file=local(path),sha256=digest(path),version='YC-CHAPTER-001-R1')
    objects=json.loads((folder/'objects.json').read_bytes())
    lookup={o['id']:o for o in objects}
    for path in sorted(folder.glob('*.glb')):
        if path.name in bindings.values():continue
        key=path.stem;o=lookup.get(key);bb=bounds(path)
        size=[round(bb[1][i]-bb[0][i],5) for i in range(3)]
        if o:
            pos=o['pos'];region=o['region'];role=o['role']
            if o['owner']:region=where(pos[0],pos[2])
            socket=js({'parent':o['owner'],'part':role,'yaw':o['yaw'],'localBounds':bb})
            kind='decoration'
        elif key.startswith('tactical-'):
            pos=[0,0,0];region='BATTLE';role='static-batch';socket=js(bb);kind='batch'
        elif key=='hostile-bow':
            pos='各区进攻轴后列，按本波压力实例化';region='BATTLE';role='enemy';socket='局部足底';kind='enemy'
        else:
            who=key.rsplit('-',1)[0];actor=next((k for k,v in proxy.items() if v==who),who)
            point=contract['targets'].get('de' if actor=='instructor' else actor,{}).get('point')
            pos=[point[0],0,point[1]] if point else '由演员根节点求值'
            region=where(*point) if point else '章节';kind='npc';role='rigid-proxy';socket='head=.91H，arms=(±.16,.65,0)；转动为代理动作'
        add('R1.'+key,'r1/'+key,'PLACEHOLDER_'+('CHAR_' if kind in ('npc','enemy') else 'ENV_')+key,path,kind,region,pos,size,
            dict(version='R1',semantic_sockets=socket,replacement_status='placeholder',collision_profile='沿用逻辑宿主；无额外通行障碍',replacement_notes=role+'；世界坐标网格的原点为零，实际占据范围见局部 bounds。'))
    bp=contract['targets']['boat']['point']
    add('R1.boat-work-line','r1/boat-work-line','PLACEHOLDER_PROP_ROPE',root/'QualityVillage.lua','prop','dock',[bp[0],0,bp[1]],[.72,.49,.42],dict(version='R1',semantic_sockets='船家工位木桩；随右臂方向牵引的四段绳',audio_event_ids='SFX_BOAT_ROPE'))
    for r in rows:
        r['replacement_acceptance_status']='scene_verified' if r['logical_id']=='player' else 'not_replaced'
        r['expected_delivery']='带片段/挂点的 GLB' if r['asset_type'] in ('npc','player','squad','enemy') else '保持原点、足迹和分件的 GLB'
        r['evidence']='QUALITY_REWORK_REPORT.md；具体区域及实测范围见 plates.csv / interiors.csv / walk.csv'
        if not r['semantic_sockets']:r['semantic_sockets']='无独立语义挂点；沿用逻辑实例'
        if not r['audio_event_ids']:r['audio_event_ids']='区域声床见 AUDIO_CUE_PLACEMENT.csv；无独立发声'
        if not r['animation_set']:r['animation_set']='静态；由宿主控制可动分件'
        if not r['event_markers']:r['event_markers']='无逐帧音频标记，动作事件以演员片段表为准'
