# 《守望·永昌》新聊天完整交接｜2026-11-28 R2

## 0. 身份、工作方式与当前接续点
用户浮风为项目负责人，助手泠朔负责中央设计、任务协调、提示词、验收和日志。Codex负责实际制作，不由泠朔直接修改游戏代码。用户说“发”“做”即直接派工，不再要求二次确认；任务内也不得要求常规阶段停工等浮风确认。未明确要求派工的验收先只读。不得虚构回执、运行结果或后台监控。
最新接续点：YC-CHAPTER-001-R2 已成功派发，尚未验收其成果。R1仅条件通过；浮风实际试玩后指出纯赶路太多、路上无内容、躺倒/睡眠/昏迷表现不自然、运镜仍差。新聊天优先查R2进展与原速证据，不重复派发。

## 1. 项目根目录与必读文件
Windows设备 LAPTOP-2M75U14S，Remote Desktop Commander deviceId 32df688d-85a7-456e-a04c-1b8b9014d81c。
根目录：C:\Users\章智皓\AppData\Roaming\IppClub\DoraSSR\守望·永昌
引擎 Dora SSR 1.10.2.10。
设计优先级：
1. docs/GAME_DESIGN.md
2. docs/CAMERA_DIRECTION_AND_CINEMATIC_GUIDE.md（仅次于总案，所有任务必须遵循）
3. docs/CHAPTER_01.md
4. docs/DECISIONS.md（新决策覆盖旧口径，D046/D047）
5. docs/PLACEHOLDER_ANIMATION_AUDIO_GUIDE.md
6. docs/MAP_DESIGN.md、MAP-003/MAP-007相关设计、docs/3D_ASSET_PRODUCTION_STANDARD.md、AGENTS.md
接续阅读 handoff/CURRENT_STATUS.md、logs/DEVLOG.md、logs/CAMERA_LOG.md、logs/AUDIO_LOG.md；旧检查点只作历史，不覆盖本文件。
当前任务目录 tasks/YC-CAMERA-001A/，实际试玩候选 chapter_complete/。
重点读 CHAPTER_MASTER_EXECUTION.md、QUALITY_REWORK_START_NOW.md、QUALITY_REWORK_REPORT.md、ACCEPTANCE_REVIEW_LINGSHUO_R1.md、PACING_CINEMATIC_R2_START_NOW.md、CHAPTER_COMPLETION_MATRIX.md、FIRST_PLAYTEST_GUIDE.md。

## 2. 游戏总纲
主题“守望”，12+易上手，精致小体素真实3D，探索+筹备+战略守护。核心循环：备（探索、情报、训练、资源）→守（布阵、自动交战、有限调度、援护）→结（伤亡、物资、救援、防区）→续（剧情、家园与历史）。
主角默认名顾溯川，玩家可命名；深色无挑染高马尾、暗红双飘带、靛蓝/月白衣装、不对称披肩、胸前断环残时玉、护腕。独立IP泠朔与本游戏无关。
序章为虚构未来城破，主角战败倒地，残时玉回溯至1556年水乡码头。
第一章《乡土初识·上金烽烟》：1556开放聚落，三日流程，认识船家/居民/王氏、考验、筹备、校场、夜防、上金三波，章末成为义师核心成员。1556不可提前出现已建成永昌堡。每天3 AP，主线不扣，支线不阻断。
第二章拟《烽火未息》：持续抗倭、人物牺牲、提出筑堡；第三章拟《永昌初筑》：施工建设与防护；第四章拟《守望传承》：文化生活与传承；尾声现代历史回响。后续章节名称、年份、细节以总案及后续确认决策为准，不视为已制作。
历史总体事件保持既定史实脉络，局部战果可变；虚构情节明确标识。汤和信俗为独立民俗文化脉络。暂不扩展后续章节，优先完成第一章可复用系统。

## 3. 镜头与UI已确认决策
D046：日常第三人称自由跟随，360度旋转、俯仰、缩放；观察方向与人物朝向解耦，移动且停止镜头操作后延迟回正，静止时不强制回正。第一人称不纳入正式玩法。
Rich电影化分镜；Hybrid控制权，演出正常结束/跳过恢复玩家镜头与输入。战术相机参考全面战争：战锤III，自由平移、旋转、俯仰、缩放，低中高观察，不默认抢控制权。
UI舆图 hybrid（2D地图+世界位置），行囊 full（网格+详情），暂停 overlay（世界背景叠层）。Gemini/Antigravity现有HUD视觉沿用：暖墨、月白、木色、朱砂、残时玉专属玉青。UI视觉、布局、按钮、动效由Antigravity自主决定，不限制固定遮挡比例、安全区、面板位置。Codex负责游戏状态、按钮接线、输入焦点，最终单窗口整合，不改Antigravity原型。
UI原型：C:\Users\章智皓\.gemini\antigravity\scratch\yc-ui-research\index.html
UI旧Codex讨论线程 01a21d04-33a9-7393-b821-82729428ff4f。用户亲自派Antigravity，助手给可复制提示词。

## 4. 团队与派工通道
主制作线程（原镜头组，现统筹整个第一章，不仅镜头）：01a20e73-6980-7240-85b8-5f0aceb67ca8
顾溯川建模/动作线程：01a2187c-0e5f-72f2-8028-29caa352572a
主线程主动联系建模线程索要模型/动作，不能让浮风人工传话；Antigravity负责UI及独立音乐音效资产。
已验证派工方式：Remote Desktop Commander 在该设备PowerShell运行：
```powershell
$dispatch = Join-Path $env:USERPROFILE 'Documents\ChatGPT\测试\diagnostics\codex_app_dispatch.py'
$target = '01a20e73-6980-7240-85b8-5f0aceb67ca8'
python -B $dispatch check-thread --thread $target
$prompt = Join-Path $env:APPDATA 'IppClub\DoraSSR\守望·永昌\tasks\YC-CAMERA-001A\具体任务书.md'
python -B $dispatch send-message --thread $target --prompt-file $prompt
```
先check-thread，确认threadId及sendToolAvailable；用户授权后直接send-message，核对实际threadId及退出码，记录DEVLOG。没有独立messageId不要虚构。超时先查目标历史是否收到，绝不盲目重发；远程工具返回running/call_id时用get_tool_result，不重做原调用。进程PID用read_process_output。不要退回旧CLI queue或反复让用户配置宿主环境。
最新R2派工：check-thread idle/sendToolAvailable=true，send-message返回匹配主线程ID，退出码0；DEVLOG追加已确认成功。任务书 PACING_CINEMATIC_R2_START_NOW.md。

## 5. 已有真实交付及边界
YC-012A为旧可玩基线；YC-CAMERA-001A/chapter_complete 为当前第一章隔离候选。不要覆盖正式入口、YC-012A、MAP-003/MAP-007生产源、Antigravity原型，不擅自提交/合并/推送。
R1报告：14主线节点、5波（含教学/夜防与第三日三波），自动走到章末9313 movement ticks；伤员17、物资损失49、救援13为该测试结果，非固定游戏结果。跨进程读档通过。十区两桥巡检555.16H、245.52模拟秒，不等同真人主线赶路时间。六处建筑门洞/室内测试通过，21栋未全穷举。
真实地图灰模已增加屋瓦、柱梁、道路纹理、河岸、桥栏、船只、摊位、作物、铁匠铺、训练器材和远山。实拍拼图仍空旷、材质浅、生活动态不足，树木低多边形；新增部分树/建筑没有新增逻辑碰撞体，需留意穿模。
战斗已实现三防区（主陆路、侧翼、水岸）、弓枪刀盾+预备队、路线ETA、波间两令、在途不计战力、援护、自动交战和结算；已有占位弓矢/枪线/盾防表现。个体敌人HP、独立锁敌/格挡、真实阵亡统计和玩家完整动作战斗尚未实现。不可把抽象状态机或聊天框当成最终战斗。
性能同HD脚本23.54→57.54 FPS；多数三档机位约60 FPS，FHD第三波低机位一次359.95ms慢帧/P99 126.73ms，独立重启复验59.98 FPS/P99 17.78ms。动态阴影关闭、当前规模，不代表最终模型性能。需前台长测。
顾溯川ACT-R1已由主线程主动向建模线程取得并接入，35关节、28 clips。运行副本 chapter_complete/hero/GuSuchuan-ACT-R1.glb，SHA256 11764fa3ded043f3f8bc28d3becde38ca9a538f4eac866c8110c2e8af2e19183。源 Documents/Codex/2026-11-26/gu-suchuan-blockbench/outputs/GuSuchuan-v03-ACT-R1。逻辑1H，等比.413054415，脚底+.039501042H，源-Z转180度。无独立刀鞘/掌心挂点；P1动作并非全部接入玩法；NPC为分件代理。以MODEL_TEAM_HANDOFF_LOG.md和hero/CLIPS.json为准。
R1资产登记382条唯一逻辑记录：381 not_replaced，1 scene_verified；不是382个独立正式模型。音频155 cue：138 silent_placeholder、17 reserved，无正式音轨。UI浏览器→Dora 11章节项、15战斗项联调，最终单窗口视觉尚未完成。
R1验收：条件通过，不批准正式合入；真人试玩已发现节奏/演出问题，不能继续宣称第一章体验通过。

## 6. 最新R2任务（最优先）
浮风原反馈：走路占比太大、路走太长、途中纯走会无聊；美术再好也不能替代内容；躺倒/睡觉或昏迷不真实，运镜不行。
派发要求：
- 原速记录主线各段移动、剧情、交互、战斗、等待和最长无内容时间，缩短重复往返、调整任务触点/集合点/合理近路，保留地图骨架。初始目标纯赶路约30%以内、10–20秒可感知内容、超过25–30秒纯走重点整改，均为调优建议，不是硬指标。
- 途中加入背景活动、可选短互动、有效信息：船家搬货、挑担人、货物散落、桥上船只、居民讨论敌情、乡兵训练、跨日变化、战前撤离。不要频繁弹窗、强制任务或制造新的跑腿。引路辅助而非默认自动行走。
- 检查奔跑真实绑定与步频。保留自由探索。
- 分开战败倒地、码头昏迷苏醒、日末睡眠（若实际有）：姿态支撑、重心、呼吸、视线、手撑坐起、船家察觉、对白因果。缺动作主线程直接联系建模，不要用刚体假装蒙皮。
- 精修全章运镜，尤其城破、回溯、苏醒、船家、宗祠；镜头有叙事目的、视线轴、停顿、动作同步、控制权连续，不机械推拉环绕，不频繁打断玩家。
- 交PAC​ING_AUDIT.csv（实际名称 PACING_AUDIT.csv）、WORLD_EVENT_MANIFEST.csv、修订SHOT_LIST、R2报告，原速连续路线和倒地/苏醒/睡眠实录，完整战斗、存档和焦点回归。新聊天必须查实际文件、截图/录像与测试证据，不能只读自报。
- 正式美术/音频未齐继续可替换占位。R2不代表已完成；不应重复发同一任务。

## 7. 资产、声音与验收标准
D047：占位模型/动作/声音明确PLACEHOLDER；稳定logical_id、asset_id、actor_id、squad_id、坐标、逻辑尺寸、pivot、脚底、碰撞、门洞、语义挂点、动作ID/事件帧、音频cue和镜头目标。正式替换不改逻辑，逐件验收 not_replaced→loaded_unverified→scene_verified→gameplay_accepted。
ASSET_REPLACEMENT_MANIFEST.csv/.md；AUDIO_CUE_PLACEMENT.csv/.md；MODEL_TEAM_HANDOFF_LOG.md；SHOT_LIST.md；UI_FUNCTION_BINDINGS.md。新场景事件同样登记，不只写“后续替换”。
Antigravity独立音频任务YC-AUDIO-001A由用户亲自派发，优先水乡、守望、残时玉主题，独立码头/物件/UI/训练音效，后接王氏/战场。实际音频成品状态需新聊天核查。旧水声嘈杂、鸟鸣机械不得复用为最终。无授权自然鸟鸣宁可缺省。AudioBindings.lua为接入点；ChapterAudioRouter.lua已有静音路由。音乐/音效按cue、区域、镜头和动作事件接入，真实试听后验收。
验收区分文件存在、静态证据、Codex实机记录、独立复测、浮风真人体验。截图不能证明运镜自然，自动脚本不能证明玩家不无聊。优先实机原速证据，不使用网络参考图冒充真实项目截图。
R1实拍目录 chapter_complete/delivery_r1/（regions-review.jpg、cinematic-review.jpg、battle-framing.jpg、ui-review.jpg、performance.csv，以及原速silent视频）。R2需先查新目录及报告，勿混用旧证据。
启动候选：
```powershell
powershell.exe -NoProfile -ExecutionPolicy RemoteSigned -File "$env:APPDATA\IppClub\DoraSSR\守望·永昌\tasks\YC-CAMERA-001A\chapter_complete\run.ps1" chapter
```
如已有Dora窗口先由用户退出，不擅自关闭。玩家存档和自动档分离。WASD、右拖、滚轮、R回正、F/E交互、H引路、M舆图、B行囊、P暂停、Esc返回、F10退出为R1说明，R2以最新README为准。
