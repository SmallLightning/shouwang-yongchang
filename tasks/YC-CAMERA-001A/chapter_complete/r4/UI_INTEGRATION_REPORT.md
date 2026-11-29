# R4 单窗口界面验收

本次按 Antigravity 的 Dora 原型移植样式，参考目录为 `%USERPROFILE%\.gemini\antigravity\scratch\yc-dora-ui-test`。功能页与战场四态另对照 `yc-ui-research/UI_SYSTEM_DESIGN_v1.md` 及 HTML 页面。相同底层组件应用到 R3 现有章节、摄像机和个体战斗状态。玩家入口直接在 Dora 内绘制和接收输入。

| 页面 | 接入的真实数据与操作 | FHD 原生帧 |
| --- | --- | --- |
| 封面、声明、命名 | 开始新章、读独立存档，命名留空用顾溯川 | [封面](review/ui-title.png) |
| 探索 | 日程、3 AP、粮草、当前主线、交互与沿路活动；从底栏或快捷键打开功能页 | [码头](review/ui-hud-dock.png) |
| 对话 | 14 步主线及九处可选互动使用章节文本；船家和主角使用各自的参考立绘，其余说话人以真实姓名标示 | [老船家](review/ui-dialogue-boatman.png) |
| 舆图 | 从同一帧玩家的 X/Z、Story 目标、九个路边点及批准底图得到位置。点击地标设置目标；候选围护范围以虚线区分 | [舆图](review/ui-map.png) |
| 行囊 | 六分类页签，粮草数与运输/修器/侦察进度进入物品详情，残时玉标为任务物品、不可丢弃 | [行囊](review/ui-inventory.png) |
| 暂停与设置 | 暗化当前游戏帧；读档、回标题、退出先确认。五分类提供已接入的画面、三路音量、灵敏度、任务提示、减弱动效设置 | [暂停](review/ui-pause.png) · [设置](review/ui-settings.png) · [声音](review/ui-settings-audio.png) |
| 典籍与角色 | 兵书、图鉴、任务日志和当前角色；任务定位可跳至舆图。宁村汤和信俗与永昌堡单独说明 | [典籍](review/ui-codex.png) |
| 战前与波间 | 真实路网、四队、三防区、选择、调动、行军 ETA、调令记录和开波 | [布阵](review/ui-battle-deploy.png) · [波间](review/ui-battle-intermission.png) |
| 交战与结算 | 原 3D 战场上显示压力、波次、击退、体力；按钮接入切换视角/援护，战报读取个体交战汇总，提供战前回溯与继续 | [交战](review/ui-battle-live.png) · [战报](review/ui-battle-settle.png) |

## 实现与检查

- `dora_voxel_ui.lua` 和两张立绘与权威实现逐字节相同。其余绘制层和页面由参考脚本接入真实数据；`CamChapterPanel.lua` 的按钮只调用一次 ImGui.Button，悬停粒子取实际按钮矩形。`voxel_ui_layer.lua` 负责绘制阶梯角、墨木与纸色阅读面、朱砂竖牌。文字和交互沿用 0 圆角 ImGui。
- `Atlas.lua` 与 `AtlasLines.lua` 使用 MAP-007 的工作坐标与 MAP-003 的河道/候选线关系。界面坐标仅用于投影。部署、行军、结果回溯等通过 `BattleTactics.lua` 调用战斗实例；设置通过 `UISettings.lua` 写入 R4 用户设置。
- 每档各采集 13 帧并转为同尺寸 PNG。对所有采样按钮以 `GetItemRectMin/Max` 实测 83 个矩形/档，三档共 249 个；逐页检查了越界及相互遮叠。五个功能页打开时同时施加移动、拖镜、交互输入，世界 tick、主线步数、角色坐标均保持。记录见 [viewport_checks.csv](viewport_checks.csv) 和各 review 运行目录的 rects.csv。
- 画面设置实际从 1280×720 切到 1920×1080，等满 15 秒自动恢复。再次申请并确认后取到 1920×1080 缓冲。三档截图分别来自 HD/FHD 窗口及 QHD 桌面全屏，由 Dora 回读缓冲。
- 视觉对照重点为阶梯角、面板比例、两张立绘、对话跟随按钮、纸白典籍与战场四态。游戏世界、章节数据、对白和部署阵容随存档改变。按钮矩形检查覆盖记录的帧；全部汉字换行、任意姓名和玩家主观视觉一致性仍以实机复核为准。

录像按可复验顺序打开单窗口页面，随后定位宗祠并进入第三日真实战斗。分镜由脚本驱动，视频保留现场时间和 Dora 单进程音轨。[视频与采样信息](review/single-window-audio.json)。

前台自动鼠标复验在本脚本启动的 Dora 客户区连续点击了九次，实际走过行囊/返回、暂停/设置/声音/返回、读档确认/取消以及继续游戏。测试逐次读取原生按钮矩形，等候页面布局稳定；窗口持有焦点时才发送按下与释放。隐藏窗口的旧尝试没有把系统鼠标事件送入 SDL，相关日志保留。[九步输入](evidence/pointerAudit-20911cfe/pointer-driver.log) · [界面状态与声音](evidence/pointerAudit-20911cfe/pointer.log)。
