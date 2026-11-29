# YC-CHAPTER-001-R1 第一章整改报告

**可试玩。** Dora 1.10.2.10 从序章、码头命名走到第三日战后回报与结尾，另起进程读回结尾。ending wounded=17 suppliesLost=49 rescued=13; 9313 movement ticks; 5 waves played。此行是自动路线的状态机结果，并非真人首通时间。真人首次体验、NPC 表演自然度和正式音频仍待验收。

## 启动与录像

使用 Windows PowerShell，指令见 FIRST_PLAYTEST_GUIDE.md。玩家档 chapter-player.sav 和自动测试档分开。全部改动位于任务候选，正式入口没有接线。完整三日跑图日志为 [campaignTest](chapter_complete/evidence/campaignTest-4757e607/chapter.log)，独立进程读档为 [continueTest](chapter_complete/evidence/continueTest-5a937dae/chapter.log)。

- [32 张机位图索引](chapter_complete/delivery_r1/regions-review.jpg)，[四区同一导航机位旧新对照](chapter_complete/delivery_r1/follow-comparison.jpg)。拼版为审阅缩略图，PNG 为真实 TGA 同尺寸转存。固定构图为摆拍，连续行走另见 [auditFHD](chapter_complete/evidence/auditFHD-500b5021/walk.csv)。
- [抽帧审阅图](chapter_complete/delivery_r1/cinematic-review.jpg)、[序章与玉佩](chapter_complete/delivery_r1/intro-silent.mp4)、[船家动作及对话](chapter_complete/delivery_r1/boatman-silent.mp4)、[宗祠入场及反打](chapter_complete/delivery_r1/hall-silent.mp4)、[探索镜头操作与回正](chapter_complete/delivery_r1/orbit-silent.mp4)。
- [布阵到结算实机录像](chapter_complete/delivery_r1/battle-silent.mp4)、[Antigravity 原型与 Dora 合屏](chapter_complete/delivery_r1/battle-ui-silent.mp4)。合屏左侧为帧缓冲，右侧为 Edge 实际原型。按同机时间匹配，逐帧误差在 matched-wall.json。点击由 Playwright 执行。所有媒体均为 silent preview。

## 问题、修改与证据

| 级别 | 场景 | 复现 | 原因 | 修改 | 验证 | 证据 | 状态 |
|---|---|---|---|---|---|---|---|
| P0 | 场景地表与路缘 | 从码头沿岸走到石桥并回望。旧 Follow 中地面均一。 | 表面缺少尺度纹理，原地表未反映路网与房屋。 | build_quality.py、district_ground.py、quality_landscape.py | 同点 Follow 原图与完整走图 | follow-comparison.jpg / walk.csv | 技术通过，地图边缘与空地仍待美术审阅 |
| P0 | 码头／街市 | 旧码头仅见简易船板；看摊面、换至摊后观察。 | 泊位、铺面与生活道具缺少独立结构。 | moored-skiff、dock-stairs-net-lines、market-*-wares | 检查船沿/座板/桨、栈桥台阶与固定摊位，复走主路 | skiff-close.png / market-trade-close.png | 可复现；主线入口距铺面仍有空地 |
| P0 | 田仓／铁匠铺 | 进入库房和炉边，检查同一机位近远层。 | 原占位较大、工作台缺功能物。 | farm-crops-irrigation、granary-stocks、smith-chimney-bellows | 田垄、作物、粮筐、炉/砧及过门复验 | crop-row-wide.png / forge-work-wide.png / interiors.csv | 粮仓部分筐被原家具挡住，非全角度可见 |
| P0 | 宗祠／校场／勘察区 | 从门前看宗祠，进入室内；随后前往校场和勘察地。 | 住宅与礼制建筑轮廓接近；训练地缺少人员尺度。 | 屋瓦、檐下柱梁、文书、训练架列队、survey-canvas | 原生广角及近景、入室开合 | ancestral-wide.png / hall-table-wide.png / yard-wide.png / survey-close.png | 仍为灰模；勘察区保持开放 |
| P0 | 镜头穿遮与对话 | 沿门框进出、绕桥；对比宗祠镜16与17。 | 旧反打把王沛移回室外锚；近墙隐藏阈值过硬。 | CamCampaign.lua、game.lua、QualityVillage.lua | 同室反打、平滑恢复、实体门及屋顶淡出 | hall-silent.mp4 / interiors.csv | 六处入室通过；未穷举21栋及任意视角 |
| P0 | 船家／主角 | 重看码头07–12，检查整缆、察觉、回身和问答。 | 旧静态方块代理与主角缺少表演对应。 | QualityVillage.lua、CamCampaign.lua、ACT-R1 | 实机原速采样，含动作时钟、发言预览、摄影机姿态 | boatman-silent.mp4 / intro-silent.mp4 | 船家为分件代理，四段绳随工作手方向牵引；手指接触和自然度待人工 |
| P0 | 敌我接敌／战术标注 | 中低机位观察攻防并点选重叠队标。 | 朝向固定与抽象符号难以对应接敌；重叠文本遮挡选择。 | BattleField.lua、BattleTactics.lua、battle.lua | 按真实接触槽驱动弓矢、枪线、盾队受压；援护、ETA、战报退出 | battle-silent.mp4 / web-checks.json | 通过状态回归；兵种为编队代理，远程和真实个体伤害仍简化 |
| P0 | 战斗帧时间 | 相同 HD 部署测试，随后第三波低中高机位。 | 静态几何重复提交；战斗仍更新探索显示及多余射线。 | batch_battle_world.py、QualityVillage.lua、BattleTactics.lua | 同一硬件与脚本前后对比，另测连续帧、峰值内存 | performance.csv | 仅本机当前规模；三分位和样本数见表 |
| P0 | 界面、焦点和长文本 | 开舆图/行囊/对话并拖镜；以长姓名命名后重开。 | 原窗口自动扩宽；隐藏标注影响拾取；跨页快捷键争用。 | CamChapterPanel.lua、CamCampaignRun.lua、battle-adapter.js | 42字姓名、三档焦点、原型DOM点击回传原生状态 | qualityUi*/、ui-checks.json、battle-ui-silent.mp4 | 界面为原型与原生宿主联调；未做真人可读性打分 |
| P0 | 资产与静音事件 | 比对实例路径与实际加载件；空音频映射检查。 | 旧登记缺少替换验收状态；connected易被误读。 | quality_manifest.py、ChapterAudioRouter.lua、register_chapter.py | 逐源 SHA256 重算、唯一ID、演出与战斗日志 | 两份 CSV、chapter.log | 正式音频未交付；待替换、听验 |
| P1 | 首次游玩 | 请新玩家从标题无攻略游玩。 | 自动输入不能衡量自主理解和节奏。 | FIRST_PLAYTEST_GUIDE.md | 观察者记录首次停顿、误操作、耗时 | 首次试玩空表 | 待浮风安排真人首次试玩 |

## 运行与测量

程序化地表取原 MAP-007 道路及建筑足迹，按 12 纹素/H 生成土草过渡与接地色。独立路缘/草簇、桥栏、屋面瓦列、室内陈设和水面纹层可在新入口观察。静态组详见 quality_models/objects.json；树、建筑没有新增逻辑碰撞体。原 H 尺度、桥阶、门槛、交互触点继续使用 YC-012A 数据。逐座门洞/门前站位与室内测量见 [buildings.csv](chapter_complete/delivery_r1/buildings.csv)。
   
十区与两桥以相机相对输入连续实走 555.16 H；模拟 245.52 秒。[auditHD](chapter_complete/evidence/auditHD-3daa800d/walk.csv)、[auditFHD](chapter_complete/evidence/auditFHD-500b5021/walk.csv)、[auditQHD](chapter_complete/evidence/auditQHD-58a4664b/walk.csv)。六处实测开门、走入、近墙渐隐、存读档、回到室外与关门，分别为 ancestral-main、smith-main、granary-main、south-house-01、north-house-01、market-row-01。屋顶剩余 alpha 约 0.08。其余建筑保留接口与尺寸记录。[interiors](chapter_complete/evidence/interiors-fad7cec3/interiors.csv)、[villageTest](chapter_complete/evidence/villageTest-7fa081c9/chapter.log)。

战斗性能单机复测。主机报告 Intel Core Ultra 7 255HX，同时枚举 Intel Graphics 和 RTX 5090，未逐帧测量各 GPU 用时。前三行沿用同一个 BattleExercise，150 个连续帧间隔；后十八行逐机位120帧，满编首波及有减员的第三波实际开始后 1.44–3.60 模拟秒，同战况比较，通过 App.runningTime 计真实连续帧间隔。上屏帧缓冲逐次断言；没有在采样中抓屏。峰值内存为独立 Dora 进程每 500 ms 采样的工作集，含启动与全部机位。战场使用静态几何合批，动态编队、门窗及玩家逻辑独立；动态阴影关闭。整机队列与操作系统负载会影响尾部延迟。

| 测试 | FPS | P95 ms | P99 ms | 绘制调用中位 | 最大三角数 | 进程峰值 MiB |
|---|---|---|---|---|---|---|
| 原报告 HD | 22.64 | 56.64 | 64.44 | 370 | 13932 | 未记录 |
| 改前复现 HD | 23.54 | 53.45 | 56.99 | 375 | 13992 | 259.5 |
| 改后同脚本 HD | 57.54 | 21.42 | 23.1 | 172 | 113531 | 285.2 |
| HD 满编首波 low | 59.99 | 16.85 | 16.94 | 43 | 55450 | 300.8 |
| HD 第三波 low | 59.99 | 16.82 | 16.88 | 106 | 81433 | 300.8 |
| HD 满编首波 middle | 59.98 | 16.89 | 17.12 | 56 | 60945 | 300.8 |
| HD 第三波 middle | 60.0 | 16.87 | 17.19 | 120 | 85296 | 300.8 |
| HD 满编首波 high | 60.0 | 16.91 | 16.99 | 170 | 113411 | 300.8 |
| HD 第三波 high | 59.99 | 16.76 | 16.82 | 162 | 112351 | 300.8 |
| FHD 满编首波 low | 59.97 | 16.98 | 17.28 | 43 | 55450 | 285.6 |
| FHD 第三波 low | 43.72 | 19.54 | 126.73 | 106 | 81433 | 285.6 |
| FHD 满编首波 middle | 60.0 | 16.84 | 16.98 | 56 | 60945 | 285.6 |
| FHD 第三波 middle | 59.99 | 16.79 | 16.87 | 120 | 85296 | 285.6 |
| FHD 满编首波 high | 60.0 | 16.83 | 16.97 | 170 | 113411 | 285.6 |
| FHD 第三波 high | 59.96 | 16.91 | 17.0 | 162 | 112351 | 285.6 |
| QHD 满编首波 low | 59.96 | 16.99 | 17.1 | 43 | 55450 | 299.8 |
| QHD 第三波 low | 59.98 | 16.93 | 17.36 | 106 | 81433 | 299.8 |
| QHD 满编首波 middle | 60.0 | 16.82 | 16.91 | 56 | 60945 | 299.8 |
| QHD 第三波 middle | 59.98 | 17.03 | 17.58 | 120 | 85296 | 299.8 |
| QHD 满编首波 high | 60.0 | 16.89 | 17.14 | 170 | 113411 | 299.8 |
| QHD 第三波 high | 59.99 | 16.8 | 16.87 | 162 | 112351 | 299.8 |
| FHD 第三波 low 独立重启复验 | 59.98 | 16.88 | 17.78 | 106 | 81433 | 303.5 |

[战场机位对照](chapter_complete/delivery_r1/battle-framing.jpg)、[原始统计索引](chapter_complete/delivery_r1/performance.csv)。FHD 第三波低机位首次采集中出现单帧 359.95 ms，P99 达 126.73 ms。慢帧仍约 105–106 次绘制，峰值缺少 CPU/GPU 分段证据。同配置独立重启后测得 59.98 FPS，P99 17.78 ms。该异常保留为间歇卡顿，持续稳帧尚待前台长时复测。没有 GPU 时间戳或逐项消融，这组对比只说明合并实施的净效果。低中高视图 PNG 的命名为 battle-HD/FHD/QHD-low/middle/high。不同机位可见代理数、三角形和每帧调用见对应 perf.csv。

## 地图、战场和 UI 的剩余质量差距

路边草木、屋顶与工作台已具备空间厚度，外围地面和远山在部分自由旋转角度仍呈灰模轮廓。室内桌案和货箱部分复用原尺度，低机位可能遮住较小道具。校场展示刚体训练动作；弓矢、枪刺、举盾由真实编队接触时钟触发，交战仍按小队和防区压力结算。缺少逐箭物理命中、每个敌兵独立 HP/格挡、全组精细动作及真实阵亡计数。波间余令、ETA、己方减员与救援分别来自实际状态机。高机位重叠优先显示选中队伍，其余小队可点击世界锚或原型队卡选择。尚待人工判断远距可读性与UI拥挤程度。

## 可复现实验

从 Windows PowerShell 进入本机候选目录执行。首次试玩只需启动第一条命令；造模及取证命令用于维护和独立复核。Dora 位于 C:/Daily_Software/Dora SSR，原灰模契约与入口按同一任务树的 ../YC-012A 相对位置读取。建模脚本使用 Python 3.12.10、NumPy 2.5.4、Pillow 13.0.0、Shapely 2.2.0 及项目既有 glTF 工具。FFmpeg 9.0.2 负责编码，Edge 与 Playwright 1.65.2 用于原型联调。生成器总种子 62711，世界地表纹理种子 146；本轮资产均为程序化制作。

```powershell
Set-Location "$env:APPDATA\IppClub\DoraSSR\守望·永昌\tasks\YC-CAMERA-001A\chapter_complete"
powershell.exe -NoProfile -ExecutionPolicy RemoteSigned -File .\run.ps1 chapter
```

从同一目录运行 build_quality.py、batch_battle_world.py、make_hostile.py、register_chapter.py 可重新导出程序化灰模和表格。run.ps1 的 campaignTest / continueTest 必须按顺序运行。qualityReel 拍定点与剧情；qualityHD / qualityFHD / qualityQHD 采战斗帧时；qualityUiHD / qualityUiFHD / qualityUiQHD 复测 UI；verify_battle_ui.py --film 联调三波；verify_pages.py 复测探索页面。取证产生新的 evidence 子目录。rework_media.py plate movies battle interface 转存与编码，rework_report.py 生成汇总与 SHA-256。所有脚本限于本候选或任务文档。人工玩家、验收脚本和浏览器联调均使用分别命名的存档。

## 主角、音频与界面

顾溯川直接使用建模线程 ACT-R1，原件 SHA-256 为 11764fa3ded043f3f8bc28d3becde38ca9a538f4eac866c8110c2e8af2e19183；缩放 0.413054415，局部脚底抬升 0.039501042 H，视觉朝向绕 Y 轴转 180°。06 镜可读胸口断环与单侧红披肩，03 镜能分辨脚尖及倒地轴向。当前模型提供 28 个片段：Idle, Walk, Run, Start, Stop, Turn, Look, TalkListen, TalkReply, Inspect, Pickup, DoorTouch, Wake, Death, Rewind, WangThink, WangReply, TurnToYard, Draw, Attack01, Block, Dodge, Roll, Jump, Hit, Down, GetUp, Grip。船家、王氏与居民使用分件代理，和正式蒙皮分开登记。序章日志验证回溯 F41、苏醒 F39 的实际事件。对照07/08两镜时发现主角曾提前站起，现冻结现场 Wake 首帧，09镜播放同一片段；IntroLive 检查了两镜的实际片段与 elapsed。近景披肩/飘带在所有动作的穿插率未量化，手指、视线和绳结的精确接触仍需建模与表演复核。

资产表 382 个唯一逻辑记录，状态 {'not_replaced': 381, 'scene_verified': 1}。可复用目录 ID 可被多个不同建筑实例引用。音频 155 个唯一 cue，状态 {'silent_placeholder': 138, 'reserved': 17}；没有实际音轨进入本轮验收。分镜进入、故事推进、脚步接触、交战、布阵和 UI 命令已区分为静音派发和预留。音频组提供授权文件后按同 ID 填入 AudioBindings.lua，并录制带系统音轨的新版本，对照对白压低、循环、淡入退出与水声密度实听。

Antigravity 战斗页面完成 15 项原生回传检查（[battleFilm](chapter_complete/evidence/battleFilm-280dd03a/web-checks.json)），探索/设置等页面 11 项（[chapterUITest](chapter_complete/evidence/chapterUITest-fa0001e9/ui-checks.json)）。长姓名保持全值进档，HUD 使用缩略显示；长对白按现有窗口可用宽度换行。原生三档压力测试见 [qualityUiHD](chapter_complete/evidence/qualityUiHD-13487551/chapter.log)、[qualityUiFHD](chapter_complete/evidence/qualityUiFHD-6fdbfa04/chapter.log)、[qualityUiQHD](chapter_complete/evidence/qualityUiQHD-55d72873/chapter.log)。[长姓名、长台词与结算界面复核图](chapter_complete/delivery_r1/ui-review.jpg)。页面层次与样式仍由 Antigravity 负责。

**复核重点**　首次游玩是否能自行找到粮仓和回报点；从常用战术高度辨认真实威胁与在途部队；船家发现主角、宗祠反打和穿门过程是否顺畅。使用 FIRST_PLAYTEST_GUIDE.md 的空表。灯光、稀疏的外围背景、树冠遮挡、屋后通行空间和战场远机位的小标签仍可从人工反馈中定位具体机位。

[三日全流程四倍速回放](chapter_complete/delivery_r1/chapter-4x-silent.mp4) 来自独立进程真实 Dora 运行，按模拟时间加速，自动控制角色；首次游玩另行记录。
