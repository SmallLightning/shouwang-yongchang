# 《守望·永昌》最新检查点 · 2026-11-28 · 镜头/动作/音频

## 本次用户明确要求
- 将镜头设计纳入项目日志和Markdown指导，作为所有后续对话/任务的长期依据，优先级仅次于游戏总设计案。
- 将顾溯川动作具体指导发送到最新主角模型相关Codex聊天线程：`01a2187c-0e5f-72f2-8028-29caa352572a`，并记录发送日志。
- 目前正式动作、其他模型、音效和音乐素材尚未全部提供；需要先形成可替换的示意模型动作指导、音效和音乐指导，供后续资产制作及音乐制作使用。

## 已创建/更新的正式文档
1. `docs/CAMERA_DIRECTION_AND_CINEMATIC_GUIDE.md`（293行）：YC-CAMERA-001镜头规范，第一章城破、回溯、码头苏醒、老船家、街市、宗祠、王氏考验、校场和战斗结尾分镜；第三人称自由探索、交互、电影演出、战役自由观察四模式；相机状态机、控制权、碰撞遮挡、验收与Dora API验证约束。
2. `docs/PLACEHOLDER_ANIMATION_AUDIO_GUIDE.md`：最新顾溯川视觉基准、可替换示意模型、主角/NPC/士兵动作库、动作事件帧、码头/街市/宗祠/校场/战场环境音、音乐主题动机、第一章分镜音频对应索引和音画同步规则。
3. `docs/GAME_DESIGN.md`：第4节美术与镜头已更新为第三人称自由镜头、电影化剧情、Hybrid控制权、战役自由观察；第一人称不纳入正式玩家视角。
4. `docs/DECISIONS.md`：D041、D042、D044标记Superseded；新增D046镜头方向和D047示意模型/动作/音频替换原则。
5. `AGENTS.md`：新增项目设计优先级，镜头规范明确排在总设计案之后；未来所有任务必须读取。
6. `handoff/CHAT_HANDOFF_MASTER.md`：加入设计优先级、镜头/动作音频文档链接，并更新过时镜头口径。
7. `handoff/NEW_CHAT_STARTER.md`：改为本次接续版本，指定本检查点和最新规范为必读。
8. 日志：`logs/DEVLOG.md`、`logs/SESSION_LOG.md`、`logs/CAMERA_LOG.md`、`logs/AUDIO_LOG.md`记录本轮设计与边界。

## 当前正式镜头方向（D046）
- 日常主镜头第三人称自由观察，水平360°旋转、俯仰、缩放。
- 镜头跟随主角，但与角色朝向解耦；玩家停止操作后延迟回正到主角身后；角色静止时不强制回正。
- 剧情演出Rich电影化分镜；控制权Hybrid；剧情结束恢复玩家镜头状态。
- 第一人称不纳入正式玩家视角。
- 战役总览参考《全面战争：战锤III》，战场范围内自由平移、旋转、俯仰、缩放。
- 战斗玩法和战斗UI尚未完成，本次不冻结战斗机制，只规定未来镜头方向。
- MAP-003空间布局不因自由镜头而擅自修改。

## 顾溯川动作参考边界
- 最新更新模型以Codex线程 `01a2187c-0e5f-72f2-8028-29caa352572a` 为准；深色无挑染高马尾、暗红双飘带、靛蓝/月白衣装、不对称披肩、胸前断环青玉、护腕。
- 既有CHAR-003-R1记录了待机/行走/E调查/V回溯的旧候选时长和帧数；YC-011A技术GLB有Walk/Roll/Dodge/Grip/Jump五个Clip。它们只是参考，不能假设当前更新模型已经具备这些动作。
- YC-011A记录的Walk脚底悬空、Roll穿地问题仍需在最新模型/动作中复核。
- Dora公开Model3D接口不能直接写内部skin joint；动作修订优先在Blockbench/DCC或离线生成阶段制作导出，必须真实验证。

## 音频边界
- AUD-001 v0.1曾被浮风反馈水声嘈杂、鸟鸣机械；v0.1保留归档，不得当最终。
- AUD-001 v0.2降低水声并移除机械鸟鸣，暂为待试听/循环接缝/游戏内混音验收。
- 新指南要求环境声分层、动作音效与事件帧同步、音乐让位对白、音效/音乐均有事件ID，正式资产完成后可按ID替换占位音频。

## Codex消息状态
- 已向线程 `01a2187c-0e5f-72f2-8028-29caa352572a` 提交“只读理解并确认”的动作说明；Codex CLI返回 Queued message ID：`01a21e10-addc-7af0-952a-f2e0d72ebd68`。
- CLI提示无法恢复线程（本机CLI无完整本地包/daemon未启动）；`codex remote-control start --json` 返回“this CLI has no complete local package”。因此当前状态是**已排队、尚未确认Codex已读取/回复**，不代表已执行或派发实现任务。不得重复排队同一消息。

## 本轮边界
- 本轮只做设计文档、项目规范、日志与Codex沟通。
- 未修改Dora正式游戏代码、正式入口、MAP-003、生产模型、正式动画、音效或音乐资产。
- 镜头参数、Dora API、碰撞遮挡、实际动作质量、音频素材与混音仍待实机/人工验收。
- 下一步由浮风决定是否给YC-CAMERA-001/动画音频制作单独派发实现任务。

## 最新派工状态（2026-11-28）
- YC-CAMERA-001A已通过Remote Desktop Commander + Codex桌面转接脚本正式发送到原线程 `01a20e73-6980-7240-85b8-5f0aceb67ca8`；check-thread确认sendToolAvailable=true，发送回执threadId与目标匹配，命令退出码0。
- 顾溯川动作补齐盘点已发送到建模线程 `01a2187c-0e5f-72f2-8028-29caa352572a`；check-thread确认status=idle、sendToolAvailable=true，发送回执threadId与目标匹配，命令退出码0。
- 动作线程任务文件：`tasks/YC-CAMERA-001A/HERO_ANIMATION_HANDOFF_PROMPT.md`。要求先盘点最新模型骨架/挂点/Clip与动作缺口，提交ANIMATION_AUDIT.md、ANIMATION_GAP_LIST.md、ANIMATION_PLAN.md，等待浮风确认后再制作。
- UI设计边界已调整：视觉与布局交由Antigravity自主设计，不预设面板位置、尺寸、遮挡比例或固定安全区；镜头任务不擅自修改现有UI原型/HUD代码。
- 发送回执只有匹配threadId，没有独立messageId；不虚构消息ID。当前仅确认消息成功提交到对应线程，尚未确认Codex已阅读、开工或完成。
- 详细回执见 `logs/DEVLOG.md`。
