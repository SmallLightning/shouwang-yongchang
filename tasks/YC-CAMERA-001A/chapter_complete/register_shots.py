"""Export the settings used by the chapter director, retaining earlier shot notes."""
from pathlib import Path
import re
base=Path(__file__).resolve().parent
src=(base/'CamShots.lua').read_text(encoding='utf8')
host=(base/'CamCampaign.lua').read_text(encoding='utf8')
pattern=r'\{"(\d+)",(\d+),"([^"]+)","([^"]+)",([\d.]+),(\{[^}]+\}),(\{[^}]+\}),(\{[^}]+\}),"([^"]+)","([^"]+)"\}'
clips=['Idle','Block','Death','Death','Rewind','Rewind','Idle','Idle','Wake','TalkListen','TurnToYard','TalkReply','Look','Idle','DoorTouch','TalkListen','TalkListen','TurnToYard','WangThink','TalkListen','Idle','按节点 Pickup/TalkReply/Inspect/Look/TalkListen']
music=['BATTLE','BATTLE','SILENCE','JADE','JADE','JADE','SILENCE','WATER_TOWN','WATER_TOWN','WATER_TOWN','WATER_TOWN','WATER_TOWN','WATER_TOWN','WANG','WANG','WANG','WANG','WATCH','SILENCE','WATCH','WATCH_CODA','区域主题']
sfx=['BATTLE_DISTANT','动作接触标记','倒地标记','JADE_CHARGE','REWIND_START / REWIND_RELEASE F41','REWIND_END','BOAT_TIMBER','BOAT_ROPE','EYES_OPEN F39','静音对白','静音对白','对白选项','脚步按接地','室外声区','DoorTouch 接触','室内声区','静音对白','转身标记','TRAINING_WOOD','战后静音对白','风环境预留','节点办事事件']
events=['新游戏','城门镜头结束','突破结束','倒地结束','玉佩启动结束','回溯广角结束','进入1556','船位建立结束','发现主角','首次接近船家','回应前','等选项/F','首次过主桥','首次见王沛','到门檐','宗祠入室','与王沛对谈','接受考验','校场示范','最后回报','引出未来筑堡','其余主线节点首次交谈']
assets=['CH01.FUTURE_GATE','CH01.FUTURE_GATE','player','player:Jade','CH01.FUTURE_FRAGMENTS','player:Jade','CH01.BERTH_BOAT','boat / CH01.BOAT_ROPE','player','player / boat','boat','boat / player','main_bridge','ancestral-main','ancestral-main_door','pei / de','pei','de','CH01.TRAINING_KIT','uncle','CH01.SURVEY_RODS','当前逻辑 NPC']
table=['# 第一章当前分镜 · YC-CHAPTER-001','',
'以下取当前章节覆盖层。每个编号连续运行；普通对白保持同机位。眼点和注视点均相对命名标记，单位 H，Y 向上。序章、交互剧情使用三次平滑插值，19 另叠弧移；正常结束或空格跳过均经 finishScene 恢复机位与输入。12 的选项等待不消耗 AP。声音为事件 ID 或事件组，全片静音。','',
'|Shot|触发／资产或演员|机位与运镜|秒|起眼 → 末眼／注视点|实际主角片段|音效／音乐主题|','|---|---|---|---:|---|---|---|']
for id,seq,mark,label,sec,a,b,c,act,cue in re.findall(pattern,src):
    j=int(id)-1
    override=re.search(r'angles\('+str(j+1)+r',(\{[^}]+\}),(\{[^}]+\}),(\{[^}]+\})\)',host)
    if override:a,b,c=override.groups()
    geom=a+'→'+b+'／'+c
    if j in (9,10,11):geom='依实际双人间距构造正侧基向量；CamCampaign.placement 动态取景'
    table.append(f'|{id}|{events[j]} · {assets[j]}|{label} · {mark}|{sec}|{geom}|{clips[j]}|{sfx[j]}／{music[j]}|')
table+=['','|战术观察节点|触发|目标与相机控制|动作、声音、收尾|','|---|---|---|---|',
'|B01 布阵|三次演练入场|区域中心缩远，保留探索姿态；玩家可立即平移、调距、转向|队列集结、BATTLE_PREP|',
'|B02 试探|开始第一波|当前镜头，自选 Tab 聚焦队伍|行军→接触、WAVE_START，按压力切 BATTLE_LOW/HIGH|',
'|B03 集中压力|波间后开始第二波|保留玩家观察方向|敌情预告、援护；波间音乐降级|',
'|B04 撤退与救援|开始第三波|保持自由观察|防区压力、撤离统计及 WAVE_END|',
'|B05 战后|战报确认|恢复入场探索姿态，前往王叔杲|结算一次、SILENCE，进入 20/21 号镜头|','',
'动作事件帧按 hero/CLIPS.json，播放进度取 Model3D.elapsed；未进入章节的 P1 片段仅登记。']
p=base.parent/'SHOT_LIST.md';old=p.read_text(encoding='utf-8-sig');start='<!-- CHAPTER_SHOTS -->';end='<!-- END_CHAPTER_SHOTS -->'
old=re.sub(re.escape(start)+r'.*?'+re.escape(end)+r'\s*','',old,flags=re.S)
p.write_text(start+'\n'+'\n'.join(table)+'\n'+end+'\n\n'+old,encoding='utf-8')
assert len(re.findall(pattern,src))==22
