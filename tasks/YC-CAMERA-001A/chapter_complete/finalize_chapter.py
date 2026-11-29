"""Build the human review index from native results. Keep previous project reports intact."""
import csv, json, hashlib, math, re, statistics
from pathlib import Path
root=Path(__file__).resolve().parent
task=root.parent
e=root/'evidence'
def recent(mode):
    good=[p for p in e.glob(mode+'-*') if (p/'result.log').is_file() and (p/'result.log').read_text().startswith('true')]
    return max(good,key=lambda p:p.stat().st_ctime)
def rows(path):
    with path.open(encoding='utf-8-sig',newline='') as f:return list(csv.DictReader(f))
def save(name,s):
    (task/name).write_text(s.strip()+'\n',encoding='utf-8')
def section(name,text,first=False):
    path=task/name
    begin='<!-- YC-CHAPTER-001 begin -->'
    end='<!-- YC-CHAPTER-001 end -->'
    old=path.read_text(encoding='utf-8-sig') if path.exists() else ''
    old=re.sub(re.escape(begin)+r'.*?'+re.escape(end)+r'\n*','',old,flags=re.S).strip()
    new=begin+'\n'+text.strip()+'\n'+end
    save(name,new+'\n\n'+old if first else old+'\n\n'+new)
def ev(mode,file):
    p=recent(mode)
    return f'[{file}](chapter_complete/evidence/{p.name}/{file})'
modes=['campaignTest','continueTest','branchTest','chapterUITest','introLive','chapterFilm','battleFilm','battleTest','interiors','villageTest','auditHD','auditFHD','auditQHD']
checks={k:recent(k) for k in modes}
battle_results=json.loads((checks['battleFilm']/'web-checks.json').read_bytes())
assert any(label=='native report closed' for label,_ in battle_results)
assert (checks['battleFilm']/'wall.csv').is_file()
assert all(r['result']=='pass' for r in rows(checks['interiors']/'interiors.csv'))
ps='powershell.exe -NoProfile -ExecutionPolicy RemoteSigned -File "$env:APPDATA\\IppClub\\DoraSSR\\守望·永昌\\tasks\\YC-CAMERA-001A\\chapter_complete\\run.ps1" chapter'
how=f"""# 第一章试玩 · 2026-11-28

在 Windows PowerShell 当前窗口粘贴这一行。若已有 Dora 试玩窗口，请先聚焦旧窗口按 F10 正常退出。

```powershell
{ps}
```

点「开始第一章」，序章后输入姓名，留空使用顾溯川。按 WASD 移动，Shift 跑，右键拖动转镜，滚轮调距。H 沿现有道路前往目标，再按 F 或 E 交谈；手动移动取消引路。P 打开章节菜单，M 舆图、B 行囊、T 当日任务；Esc 返回，演出中空格跳过。对话停在船家提问时可按 F 或点选回复。门边 F 开门、V 开窗。

战场选 1–4 队，Z/X/C 选主陆、侧翼、水岸，G 调动，Enter 开波，J 援护，Tab 看所选队，R 看全局。战报选继续或重返本场布阵前。第三日战后还要回报王叔杲才到章末。

命名、任务及奖赏等安全节点写入 chapter_complete/chapter-player.sav。标题「继续检查点」可恢复。探索中打开操作说明可确认重新开章。F10 退出。测试模式使用独立存档。只想看三波战场，可将启动命令末尾的 chapter 改为 battle。

运行依赖为本机 Dora SSR 1.10.2.10、同级 YC-012A 和上级镜头样片资源。启动器在子目录建私有引擎缓存并临时映射空闲盘符，退出释放。纯 PowerShell 试玩无需 Python；复验工具使用本机已有 Python、Pillow/NumPy/Shapely、Playwright/Edge 和 FFmpeg。

[章节验收与实测](CHAPTER_COMPLETION_MATRIX.md) · [全章演练录像](chapter_complete/delivery/chapter-flow-4x-silent.mp4) · [三波战场录像](chapter_complete/delivery/three-waves-silent.mp4)"""
section('README.md',how,True)
perf=[]
for k in ['auditHD','auditFHD','auditQHD']:
    p=checks[k];r=rows(p/'perf.csv');m=rows(p/'memory.csv')
    t=[float(u['ms']) for u in r];dr=[int(u['draw_calls']) for u in r]
    mem=max(int(u['working_bytes']) for u in m)/1048576
    private=max(int(u['private_bytes']) for u in m)/1048576
    perf.append(f"|{k[5:]}|{len(t)}|{1000/statistics.mean(t):.1f}|{sorted(t)[math.ceil(.95*len(t))-1]:.2f}|{min(dr)}–{max(dr)}|{mem:.1f} / {private:.1f}|")
perf_table='|档位|帧数|平均 FPS|P95 ms|Draw calls|峰值工作集 / 私有 MiB|\n|---|---:|---:|---:|---:|---:|\n'+'\n'.join(perf)
interiors=rows(checks['interiors']/'interiors.csv')
audit=rows(checks['auditFHD']/'walk.csv')
web=json.loads((checks['chapterUITest']/'ui-checks.json').read_bytes())
battleWeb=json.loads((checks['battleFilm']/'web-checks.json').read_bytes())
report=f"""# YC-CHAPTER-001 · 第一章试玩交付

**状态：隔离灰模候选已贯通，等浮风手动试玩。** Windows PowerShell 启动命令见 README 首节。地图为 1556 开放聚落，以 MAP-003 v02 / MAP-007 C 与 YC-012A 注册表驱动。未来城破只在虚构序章显示。正式入口、生产地图和原型目录均未作为本次写入目标。

## 流程与战场

实机从新游戏到结尾，串联默认命名、老船家、搬粮、宗祠、第一日教学、第二日防守、第三日上金三波、王叔杲回报和勘察区收尾。14 个主线节点，5 波，9301 次探索移动更新。本次完整脚本结果为伤员 17、物资损失 49、救援 13。另以不同操作走完三波，伤员 14、物资损失 61、救援 5。结算只记一次；可从结算回到战前恢复资源并重演。跨进程继续检查点已通过。详见 {ev('campaignTest','chapter.log')}、{ev('continueTest','chapter.log')}、{ev('branchTest','chapter.log')}。

第二天必做的练弓、修器、侦察不扣 AP。每天 3 AP 用于可选贡献，同一对象当天只奖一次。0 AP 仍可从敌情节点连续进入夜间防守。存档兼容既有章节格式；候选追加开门/开窗 ID，恢复时检查门槛可通行性。旧测试有一次误读到其他用例的战前检查点，隔离各测试槽后，独立新进程读章末成功。

部队选择、路线和 ETA、波间两条调度、行军途中不计战力、士气损耗、方向预警、冷却援护、低中高观察和战报均已走通。每个存活编队位按独立相位对所在防区施压。伤员、物资和救援使用真实状态机。尚无单兵锁敌、独立敌人 HP/护甲、概率命中与格挡、个体死亡统计或玩家动作 RPG。局部失利/险守及回溯为战后分支，历史总体战果固定。见 {ev('battleTest','chapter.log')}。

## 地图、相机与角色

三档缓冲均连续行走约 {float(audit[-1]['walk_h']):.2f}H，覆盖十区及两桥，逐个检查终点区域或桥面高度。六处建筑独立验证关门阻挡、开门进屋、恢复室内检查点、淡出、原路离开和关门；{sum(x['result']=='pass' for x in interiors)}/6 通过。包含宗祠、铁匠铺、粮仓、上下岸民居和街铺，尚未对其余建筑逐栋完整走查。见 {ev('auditFHD','walk.csv')}、{ev('interiors','interiors.csv')}。

顾溯川采用模型组交付 ACT-R1。Dora 枚举 28 段动作，移动、接触、对话、倒地、回溯、苏醒均有运行绑定。初拍时两个玉佩特写落在空地，定位到空节点转换给出的目标未跟随实际角色。现以源骨架逐帧采样的关节位置和原生 clip.elapsed 定位；复拍近景可见断环，Rewind F41 与 Wake F39 实际触发。船镜头后撤以容纳近岸和船体。宗祠、街市、码头、训练及章末机位均在真实地图运行。见 [修正后特写](chapter_complete/delivery/intro-06.png)、[实时序章](chapter_complete/delivery/prologue-realtime-silent.mp4)。

## UI 与交接

Edge 实际点击 Antigravity 原型并核对 Dora 状态回传，章节页 {len(web)} 项、战场 {len(battleWeb)} 项。原生行囊、舆图、任务、设置、暂停与结算可在同一游戏内操作；浏览器沿用原有行囊卡片和任务日志显示章节真实库存及目标。外部典籍、角色详情和非章节道具系统仍由 Antigravity 完善。建模组已直接交接。见 UI_FUNCTION_BINDINGS.md、MODEL_TEAM_HANDOFF_LOG.md、ASSET_REPLACEMENT_MANIFEST.csv、AUDIO_CUE_PLACEMENT.csv。

## 性能与录像口径

{perf_table}

三档均为原生 16:9 游戏缓冲；固定在巡查终点、先预热再连续取 120 帧。内存为该进程整个测试期间按约 0.5 秒采样的峰值。数据包含等待呈现的时间，其他 Dora 窗口同时存在；没有拆分 GPU/CPU 时间。该组数字不能外推出正式资产性能。

全章记录 1551 张原生帧，依模拟时间采样，以四倍速导出；序章另外按真实墙钟时间单独录制。战场视频按逐帧真实时间编码；音轨均为静音。第一次浏览器录制只到布阵，回放发现沙盘画布影响了可点击区域；章节适配层保留原画布节点，实际沙盘按现有父容器取尺寸。修正后需验证点击四队、调令、连续三波、援护与关闭战报才计为通过。详见 chapter_complete/delivery/SHA256.txt。原 TGA 和索引保存在相应 evidence 目录。自动化用了同一移动/碰撞/交互及战斗状态机，未测真人从头到尾的游玩时长或学习成本。15–20 分钟仍是设计目标。

## 待审重点

1. 真人第一次游玩能否从船家提示找到粮仓、理解波间余令和援护，再从战报回到章末。
2. 检查灰模 NPC 替换后的身高、对话视线、室内遮挡，并复核顾溯川的手、玉和动作接触。
3. Antigravity 完成声源和 UI 后，以同一档位复测混音、浏览器与原生数据一致性、完整帧时及手动一周目时长。
"""
section('REPORT.md',report,True)
features=[
('章首、命名、三日主线、结尾','原生脚本通过','campaignTest','chapter.log','真人耗时、剧情节奏待浮风'),
('0 AP、重复奖励、战局回溯','原生脚本通过','branchTest','chapter.log','仅章一状态机'),
('进程重启读档','实测通过','continueTest','chapter.log','波间不保存战斗实时姿态'),
('十区、两桥、出生点、连续行走','三档实测','auditFHD','walk.csv','其余任意离路路径未穷举'),
('门洞/可动窗/入室与近墙','六处建筑通过门槛与屋顶测试','interiors','interiors.csv','窗仅对有活动构件且够得着的点操作'),
('环绕、角色朝向解耦、射线缩距','原生样例实测','villageTest','chapter.log','真人长期手感未验'),
('电影接管、姿态恢复、选项、跳过','章节脚本和接口实测','chapterFilm','chapter.log','文案与美术待审'),
('顾溯川真实回溯/苏醒事件','实际动画时钟实测','introLive','intro.csv','无独立刀鞘和掌心挂点'),
('三防区、四队、部署、交战、援护、战报','原生和浏览器实测','battleFilm','web-checks.json','个体敌人、攻防与阵亡未建模'),
('UI 页面与焦点、章节数据','Edge→Dora 实测','chapterUITest','ui-checks.json','部分外部列表为设计示例'),
('三档帧时','HD/FHD/QHD 固定点实测','auditQHD','perf.csv','无单项 CPU/GPU 耗时'),
('音乐/音效点位','静音事件接入及预留','introLive','chapter.log','音频组交付后试听'),
('正式资产/真人体验','待审核','chapterFilm','result.log','素材审批、整章人工通关、15–20 分钟尚待验收')]
matrix='|功能|本轮状态|证据|边界／下一责任方|\n|---|---|---|---|\n'+'\n'.join('|'+a+'|'+b+'|'+ev(k,f)+'|'+d+'|' for a,b,k,f,d in features)
save('CHAPTER_COMPLETION_MATRIX.md','# 第一章验收矩阵 · 2026-11-28\n\n'+matrix+'\n\n游戏组负责实现与回归；浮风负责首次手动通关，泠朔复核策划，角色组交付人物，Antigravity 负责 UI 与音频。')
section('ACCEPTANCE.md','# YC-CHAPTER-001 实际验收\n\n'+matrix+'\n\n'+perf_table,True)
section('TASK_LOG.md','## 2026-11-28 第一章整合\n\n隔离章节存档；修正主线 AP；接收 ACT-R1；通过十区双桥、六处室内、三日演练、新进程读档、结算回溯。原生玉佩机位复拍通过。运行索引见 REPORT 与 chapter_complete/evidence。')
section('UI_CAMERA_ADAPTER.md','## 第一章及战略页联调\n\n见 UI_FUNCTION_BINDINGS.md。新增章节状态流及存读档确认，原型目录只读，试玩直接使用原生窗口。\n\n'+ev('chapterUITest','ui-checks.json')+' · '+ev('battleFilm','web-checks.json'))
section('BATTLE_TEST_PLAN.md','## 章节整合回归\n\n'+ev('battleFilm','web-checks.json')+' · '+ev('battleTest','chapter.log')+' · '+ev('branchTest','chapter.log')+'。战场录像见 chapter_complete/delivery/three-waves-silent.mp4。')
print({k:p.name for k,p in checks.items()})
