"""Export chapter contracts from the map, current asset registry and ACT-R1 event sheet."""
import csv,hashlib,json,re
from pathlib import Path
from shapely.geometry import Point,shape
ROOT=Path(__file__).resolve().parent
TASK=ROOT.parent
BASE=TASK.parent/'YC-012A'
C=json.loads((BASE/'ASSET_CONTRACT.json').read_bytes())
MAP=json.loads((BASE/'source/MAP007.json').read_bytes())
CLIPS=json.loads((ROOT/'hero/CLIPS.json').read_bytes())
zones={k:shape(p) for k,p in C['mapBindings']['zones'].items()}
stamp='2026-11-28'
def js(x):return json.dumps(x,ensure_ascii=False,separators=(',',':'))
def digest(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def table(name,rows):
    with (TASK/name).open('w',encoding='utf-8-sig',newline='') as f:
        w=csv.DictWriter(f,fieldnames=list(rows[0]));w.writeheader();w.writerows(rows)
def where(x,z):
    return next((k for k,p in zones.items() if p.covers(Point(x,z))),'公共河道／街巷')
def local(p):
    import os
    return Path(os.path.relpath(p,TASK)).as_posix()
actors={'boat':'boatman','merchant':'vendor','farmer':'farmer','keeper':'resident','pei':'pei','de':'de','smith':'smith','uncle':'uncle'}
rows=[]
def add(aid,lid,alias,path,kind,region,pos,size,extras=None):
    actor=kind in ('npc','player','squad','enemy')
    row=dict(asset_id=aid,logical_id=lid,placeholder_id=alias,placeholder_file=local(path),production_file='',asset_type=kind,
        owner_team='角色建模组' if actor else '场景/道具建模组',scene_id='CH01_1556',region=region,world_position=js(pos),
        logical_size_H_WHD=js(size),scale=1,pivot='逻辑原点',forward_axis='+Z',ground_anchor='Y=0 / 逻辑地表',
        collision_profile='presentation-only',semantic_sockets='',animation_set='',event_markers='',material_texture_slots='见源文件 GLB materials / 程序色块',
        audio_event_ids='',camera_target=lid,framing_anchor='模型中点；交互读逻辑锚',replacement_status='graybox',source_path=local(path),version='YC-012A',
        sha256=digest(path),replacement_notes='按稳定 ID 替换显示；保留地图门洞、步行净空和触发器。',acceptance_method='同点载入，比较碰撞、标注及交互',
        evidence='chapter_complete/evidence（见本轮报告实测范围）',updated=stamp)
    row.update(extras or {});rows.append(row)
for obj in C['instances']:
    key=obj['id'];v=C['variants'][obj['variant']];b=C['buildings'].get(obj.get('owner'),{});pos=obj['position'];whd=v['sizeWHD'];src=BASE/v['gray']
    assert src.is_file(),src
    center=[pos[i]+(v['bounds'][0][i]+v['bounds'][1][i])/2 for i in range(3)]
    reg=where(center[0],center[2]);kind=obj['logical']
    extra=dict(collision_profile=obj.get('collisionRef') or 'none',pivot=v['origin'],forward_axis=v['front'],scale=v['scale'],
        semantic_sockets=js({k:b[k] for k in ('hinge','opening','roofSocket','doorStand','threshold','facing') if k in b}),
        framing_anchor=js(obj.get('interaction') or b.get('doorStand') or center))
    pre='CHAR' if kind in ('player','npc') else 'PROP' if kind in ('furniture','cargo') or obj.get('role') in ('door','window') else 'ENV'
    if kind=='npc':
        extra.update(animation_set='ACT-NPC-IDLE / TALK / POINT',audio_event_ids='SFX_DIALOGUE_SILENT',replacement_status='placeholder')
        if key in actors:
            src=TASK/'CamStage.lua';extra['replacement_notes']='实际显示刚体代理 '+actors[key]+'；注册表 NPC 保留逻辑位置及触发半径。'
    if key=='player':
        extra.update(production_file='',placeholder_file='CamStage.lua',version='ACT-R1 v03',scale=.413054415,forward_axis='-Z；视觉Y轴180°',replacement_status='candidate',
            semantic_sockets='Root,Head,Jade,HandL/R,FootL/R；无独立 WeaponGrip',ground_anchor='脚底局部抬升 .039501042 H',
            animation_set='hero/CLIPS.json · 28 clips',event_markers='0-based F/30',audio_event_ids='AUDIO_CUE_PLACEMENT.csv',collision_profile='控制器半径0.27H；走速2.45H/s',
            replacement_notes='当前候选文件见 source_path。不可加载时保留 CamStage 角色。生产版待审。')
        src=ROOT/'hero/GuSuchuan-ACT-R1.glb';whd=['绑定源可查',1,'绑定源可查']
    add(obj['asset_id'],key,'PLACEHOLDER_'+pre+'_'+key,src,kind,reg,pos,whd,extra)
for i,name in enumerate(('ARCHER','SPEAR','SHIELD','RESERVE'),1):
    for kind,file in [('squad','unit'),('flag','flag')]:
        add(('SQUAD_' if kind=='squad' else 'FLAG_')+name+'_01',kind+'_'+name,'PLACEHOLDER_CHAR_'+name if kind=='squad' else 'PLACEHOLDER_PROP_FLAG_'+name,TASK/f'battle/models/{file}{i}.glb',kind,'BATTLE',[[91.05191,0,52.13456],[71.07923,0,83.70902],[50.81284,0,66.96721],[143.77391,0,44.20423]][i-1],
            '见 GLB POSITION min/max',{ 'version':'YC-BATTLE-001A','animation_set':'队列移动/接战反馈','collision_profile':'独立战区、ETA、人数及士气','camera_target':'squad.'+str(i),'audio_event_ids':'SFX_DIRECTION_ALERT / SFX_AID_ZONE'})
for key,kind,region,pos in [('ANVIL','PROP','smith',[124.49,.78,47.99]),('YARD_TARGETS','PROP','yard',[139.52,.98,42.27]),('REEDS','ENV','dock',[45.35,.19,52.10]),('SURVEY_RODS','PROP','survey',[35.22,.92,86.99]),('BOAT_ROPE','PROP','dock',[53.42,.625,61.47])]:
    add('CH01.'+key,key,'PLACEHOLDER_'+kind+'_'+key,ROOT/'ChapterProps.lua','decoration',region,pos,'各分件见 ChapterProps.lua',{ 'version':'YC-CHAPTER-001','replacement_status':'placeholder'})
for key,file,scene in [('FUTURE_GATE','CamStage.lua','FUTURE'),('FUTURE_FRAGMENTS','CamStage.lua','FUTURE'),('JADE_GLOW','CamDirector.lua','FUTURE'),('TRAINING_KIT','CamStage.lua','yard'),('BERTH_BOAT','CamCampaign.lua','dock'),('ENEMY_PRESSURE','BattleField.lua','BATTLE')]:
    path=ROOT/file if (ROOT/file).exists() else TASK/file
    add('CH01.'+key,key,('PLACEHOLDER_FX_' if key in ('FUTURE_FRAGMENTS','JADE_GLOW') else 'PLACEHOLDER_PROP_')+key,path,'stage',scene,'脚本内对应命名锚','见源参数',{ 'scene_id':scene,'replacement_status':'placeholder'})
for k,kind,src,aid,pos in [
    ('instructor','npc',TASK/'CamStage.lua','CH01.TRAINING_DOUBLE',[C['targets']['de']['point'][0]+1.4,0,C['targets']['de']['point'][1]]),
    ('enemy-proxy','enemy',TASK/'battle/models/unit5.glb','CH01.ENEMY_WAVE','相对各防区压力锚'),
    ('selection','fx',TASK/'battle/models/selection.glb','CH01.SELECTION','当前选中队伍')]:
    add(aid,k,('PLACEHOLDER_FX_' if kind=='fx' else 'PLACEHOLDER_CHAR_')+k,src,kind,'BATTLE' if kind!='npc' else 'yard',pos,'模型/脚本原局部单位',{'replacement_status':'placeholder'})
for i in range(1,4):
    add('CH01.ZONE_'+str(i),'zone'+str(i),'PLACEHOLDER_FX_ZONE_'+str(i),TASK/f'battle/models/zone{i}.glb','fx','BATTLE','march 原驻点','半径4.3 H')
from quality_manifest import extend
extend(ROOT,TASK,C,rows,where,local,digest,js,add)
table('ASSET_REPLACEMENT_MANIFEST.csv',rows)
# Zone bounds follow MAP-007 H polygons. Indoor zones use building bounds.
zoneMap={'DOCK':'dock','MARKET':'market','FARMLAND':'farm','SMITHY':'smith','ANCESTRAL_HALL_OUT':'ancestral','TRAINING_GROUND':'yard','FUTURE_FORT':'survey'}
areg={k:list(zones[v].bounds) for k,v in zoneMap.items()}
areg['ANCESTRAL_HALL_IN']=list(shape(C['buildings']['ancestral-main']['footprint']).bounds)
areg['BATTLE_FRONT']=[[91.05191,52.13456],[71.07923,83.70902],[50.81284,66.96721]]
areg['BATTLE_REAR']=[143.77391,44.20423]
areg['VILLAGE']=list(shape(C['mapBindings']['dryBoundary']).bounds)
aud=[]
def cue(id,scene,trigger,pos='listener-relative',loop=False,active=False,fade=0,priority=45,duck='对白下 -6 dB',step=''):
    aud.append(dict(cue_id=id,scene_id=scene,shot_id_or_step=step,trigger_event=trigger,world_position_or_bounds=js(pos) if not isinstance(pos,str) else pos,
        fade_in_s=fade,fade_out_s=fade,loop=loop,priority=priority,dialogue_ducking=duck,placeholder_asset='PLACEHOLDER_'+id,production_asset='',
        owner='Antigravity 音频',status='silent_placeholder' if active else 'reserved',routing_status='dispatch' if active else 'reserved',playback_verified=False,suggested_level_db='-24…-16 环境' if loop else '-20…-10 单次',
        source='ChapterIntegration / HeroActor，或待接事件',replacement_notes='AudioBindings.lua 映射经审核本地文件；独立混音与空间衰减待音频验收。',updated=stamp))
for k,pos in areg.items():
    for edge in ('ENTER','EXIT'):
        cue('SFX_ZONE_'+edge+'_'+k,'AUD_ZONE_'+k,'按实际逻辑区、室内优先和战斗阶段切换 '+edge,pos,active=True)
themes={'WATCH':'标题／王氏考验／结尾','BATTLE':'虚构城破','SILENCE':'主角倒地／码头初醒／校场／战后','JADE':'玉佩与回溯','WATER_TOWN':'码头／街市／乡路','WANG':'宗祠入场、见面','BATTLE_PREP':'战前及波间','BATTLE_HIGH':'交战压力超过6','BATTLE_LOW':'交战其余压力','WATCH_CODA':'收束至勘察区'}
for k,trigger in themes.items():cue('MUS_THEME_'+k,'CH01',trigger,loop=k!='SILENCE',active=True,fade=1.2,priority=70)
actual=set()
for c in CLIPS:
    for frame,event in c['events'].items():
        if event.startswith('FOOT_') and event.endswith('_CONTACT'):continue
        if event in actual:continue
        actual.add(event);cue('SFX_'+event,'HERO',c['clip']+' F'+frame+' / 30 Hz','角色脚底／语义挂点',active=True)
for name in ('HERO_FOOTSTEP_STONE','HERO_FOOTSTEP_WOOD','HERO_FOOTSTEP_SOIL'):
    cue('SFX_'+name,'HERO','Walk / Run F0 左、F5 右，按落脚材质选择','FootL/R',active=True)
for name in ('TASK_COMPLETE','UI_PAGE_OPEN','UI_CONFIRM','WAVE_START','WAVE_END','DIRECTION_ALERT','AID_ZONE','ARROW_RELEASE','SPEAR_SWING','SHIELD_HIT','WOOD_DOOR','WOOD_WINDOW'):
    cue('SFX_'+name,'CH01',name+' 状态变更','当前逻辑动作位置，界面为 listener-relative',active=True)
for k in ('HERO_CLOTH','NPC_FOOTSTEP','BOAT_ROPE','BOAT_TIMBER','PAPER','BASKET','WOOD_CRATE','COIN','ANVIL','BELLOWS','GRAIN_BAG','WATER','REED_WIND','NATURAL_BIRD','DISTANT_MARKET','VILLAGERS','BATTLE_DISTANT','BOW_STRING','ARROW_IMPACT','METAL_CONTACT','JADE_IDLE','JADE_CHARGE','JADE_RESONANCE','REWIND_START','REWIND_LOOP','REWIND_END','UI_HOVER','UI_PRESS','UI_CANCEL','UI_ERROR','ITEM_SELECT','BLOCK_CONTACT'):
    wired={'GRAIN_BAG','WOOD_CRATE','ANVIL','PAPER','BATTLE_DISTANT','JADE_CHARGE','REWIND_START','REWIND_END','BOAT_TIMBER','BOAT_ROPE','WATER','DISTANT_MARKET','REED_WIND','BELLOWS','VILLAGERS'}
    cue('SFX_'+k,'CH01',k+(' 镜头/区域/任务事件' if k in wired else ' 接触、区域声床或 UI 回调；待逐项绑定'),active=k in wired,loop=k in {'WATER','DISTANT_MARKET','REED_WIND','BELLOWS','VILLAGERS','BATTLE_DISTANT'})
cue('SFX_TRAINING_WOOD','TRAINING_GROUND','校场声床、镜头19演练',active=True)
for i in range(1,23):cue(f'SFX_SHOT_{i:02}','CH01','分镜进入；定位该镜头音轨；默认为静音',active=True,step=f'SHOT_{i:02}')
for i in range(2,16):cue(f'SFX_STORY_{i:02}','CH01','故事节点递增',active=True,step=f'STEP_{i:02}')
for action in ('SQUAD','ZONE','MOVE','START','AID','FOCUS','OVERVIEW'):cue('SFX_UI_BATTLE_'+action,'BATTLE','成功执行 '+action,active=True)
table('AUDIO_CUE_PLACEMENT.csv',aud)
# Regions and current legal viewpoints derive from the actual audit walk.
it=json.loads((ROOT/'audit_route.json').read_bytes())
plan=['# 第一章灰模区域与通行','', '沿用 MAP-007 C。源图面 X/Y 等比映射为世界 X/Z，Y 轴向上。1556 只加载开放聚落；未来围护仅保留审批来源。','',
'| 区域 | 实走终点 X/Z (H) | 总览建议眼点 X/Y/Z | 人物机位 |','|---|---|---|---|']
for a in it: plan.append('| '+a['id']+' | %.2f / %.2f | '%(a['x'],a['z'])+' / '.join('%.2f'%n for n in a['eye'])+' | 终点 Follow + 脚底 .65 H 注视 |')
plan+=['','测试路径见 chapter_complete/audit_route.json。路径按已有水域、桥面与建筑障碍计算，再从码头以相机相对输入实际连续行走。镜头建议眼点可用于复验；三档表中实拍 overview 采用 Follow 回拉。','',
'|建筑实例|区域|朝向|占地宽／高／深H|门洞净宽×净高 H|门前站位 X/Z|','|---|---|---|---|---|---|']
for id,b in C['buildings'].items():plan.append('|'+id+'|'+where(*b['center'])+'|'+b['facing']+'|'+js(b['WHD'])+'|'+js(b['opening'])+'|'+js(b['doorStand'])+'|')
plan+=['','开门依赖已注册 door 部件。没有活动门的背景建筑保留其原可进入性。分件、铰链、屋顶挂点、家具及各逻辑触发器逐实例记录在资产表。勘察空地不加载未来城门。','',
'|批准路线|原核心长度 H|设计行走秒（未含交谈）|','|---|---:|---:|']
for k,r in MAP['routes'].items():plan.append(f"|{k}|{r.get('coreH','—')}|{r.get('coreSeconds','—')}|")
(TASK/'MAP_GREYBOX_PLAN.md').write_text('\n'.join(plan)+'\n',encoding='utf-8')
print('assets',len(rows),'cues',len(aud),'zones',len(it),'buildings',len(C['buildings']))