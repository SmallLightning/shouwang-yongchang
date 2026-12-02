# YC-BATTLE-001A · 第一章战略战斗试玩报告

2026-11-28，Windows，Dora SSR 1.10.2.10。入口位于原项目的独立镜头任务目录。可直接运行 `run.ps1 battle` 进入第三天乡防，或运行 `run.ps1 chapter` 从第一章开场进入。首次选择一队后按 Tab 容易看清兵种与队形，按 R 回到三个防区的总览。

## 旧画面和本次改动

旧版第三天第二波确实推进到了交战，探索镜头却一直对着宗祠对话人物。旧版现场为 [原生 TGA](../evidence/campaignTest-4330cefc/038-wave-4.tga)。本次将战斗期间的镜头、世界标记和操作同时接到第一章游戏的同一份 battle 对象。两岸道路、河流、桥梁和聚落直接由章节宿主加载。高处可以看到预备驻地、三个防区和跨区行军路线，聚焦后能看到各队阵列、旗号、人数、交战动作和受损减员。

| 现场 | 实际验证 |
|---|---|
| [战前总览](../evidence/battleTest-b5def6ff/delivery/01-deploy.png) · [调令路线](../evidence/battleTest-b5def6ff/delivery/03-routes.png) | 四队可选。预备队至主陆路测试 ETA 26.39 秒，部署阶段不前进。弓队也被调离后，主陆路战力为 0。预备队第一波结束仍在途，第二波到达。 |
| [队形](../evidence/battleTest-b5def6ff/delivery/02-formation.png) · [援护](../evidence/battleTest-b5def6ff/delivery/04-aid.png) | 两条命令耗尽后再次调动被拒。交战时实际援护降低所选区压力，冷却期重复援护被拒。三波依次自动结算。 |
| [低空](../evidence/battleTest-b5def6ff/delivery/05-low.png) · [中空](../evidence/battleTest-b5def6ff/delivery/06-mid.png) | 战术相机观察高度约 6.49、24.31 和 65.23 场景单位，在同一场战斗中切换。窗口被地图 UI 占用期间拖动和滚轮受阻，松开后世界输入恢复。世界投影标注可直接点选部队。 |
| [战报](../evidence/battleTest-b5def6ff/delivery/07-report.png) | 该组指令产生综合损耗 75、伤员 14、物资损失 61、救援 5、援护 1 次。战后写入第 14 步；关闭报告、重复退出、回标题和读档检查未重复计入。 |
| [浏览器联调记录](../evidence/battleBrowserTest-1a808dc5/web-checks.json) · [页面结算](../evidence/battleBrowserTest-1a808dc5/web-settle.png) | Edge 实际点击原型控件，Dora 回传 15 项检查。四队选择、跨区调令、三次开波、援护、结算关闭均经过本地桥接。浏览器截图与原生游戏帧分别归档。 |
| [完整章节](../evidence/campaignTest-572752c2/chapter.log) · [跨进程读档](../evidence/continueTest-e5ade743/chapter.log) · [编辑器入口](../evidence/entryTest-bb11c111/entry.log) | 原生章节自动走完 14 节点和 5 波，共 9299 次移动更新。该路线最终累计伤员 17、物资损失 48、救援 13。新进程读回第 15 步结尾；独立入口挂载后运行 45 帧并退出。 |

## 录制及性能

[专项镜头录像](../evidence/battleTest-b5def6ff/delivery/three-waves.mp4) 按模拟时钟串联 205 张原生采样帧，覆盖布阵、行军、开波、援护、低空／中空观察、间歇和结算。保留逐帧 TGA、film.csv、等尺寸 PNG、[SHA-256](../evidence/battleTest-b5def6ff/delivery/SHA256SUMS.txt) 和 [专项日志](../evidence/battleTest-b5def6ff/chapter.log)。

性能另开同一三波场景的第一波，用同一总览轨迹，独立采集 150 个连续引擎帧间隔，不同时录像。缓冲为 1280×720。下表 FPS 为 1000／平均帧间隔，P95 取第 143 个有序样本。地图加载 224 个注册表视觉实例和 260 个静态碰撞物体。

| 本机专项 | 平均 FPS | 中位帧时 | P95 帧时 | Draw calls |
|---|---:|---:|---:|---:|
| 合并前 | 9.17 | 112.99 ms | 130.10 ms | 219–581 |
| 合并士兵、旗、选中框与防区圈后 | 22.64 | 44.20 ms | 56.95 ms | 154–371 |

原始数据见 [合并前](../evidence/battleTest-9f7eeeae/perf.csv) 和 [合并后](../evidence/battleTest-b5def6ff/perf.csv)。性能采样侧重战术总览，包含接入镜头的过渡。实测帧率仍低于 30 FPS，本轮未给出 FHD、QHD 或其他机器的实时性能结论。

## 实现与边界

新增 BattleTactics.lua、BattleField.lua、BattleLink.lua、BattleExercise.lua、battle-adapter.js、battle/make_units.py、battle/models/、battle/verify_controls.py、battle/archive.py、battle/encode_live.py。修改任务内 CamCampaign.lua、CamCampaignRun.lua、CamCampaignExercise.lua、CamChapterPanel.lua、run.ps1、ui_link.py 与 cam-adapter.js，将战场接到章节、存档与现有 UI。说明见 [实现](../BATTLE_IMPLEMENTATION.md)、[接口](../BATTLE_UI_SPEC.md) 与 [测试入口](../BATTLE_TEST_PLAN.md)。

敌方代理表达敌情强弱，底层沿用原抽象压力、士气和损耗模型。原系统单独记录伤员、物资损失和救援，阵亡缺少独立字段，因此界面不推算死亡人数。累计物资损失写入章节存档并进入结尾反馈；送粮任务的计数仍遵循原有规则。只有波次结算检查点，暂不支持恢复半波的行军时间。浏览器伴随页面与原生游戏是两个独立窗口。正式兵模、精细交战动画、个人前台鼠标手感仍待后续美术或人工试玩验收。
**连续实录。** [三波完整实机录像](../evidence/battleFilm-f8ab5e8a/battle-live.mp4)记录了另一次通过 Antigravity 实际按钮进行的战斗。Dora 每次更新战场后捕获帧缓冲，786 张原生画面跨度 67.742 秒，按 wall.csv 的实际时间戳编码。布阵、行军、三波自动交战、间歇和结算都保留在这段录像中。该场的操作与专项测试不同，损耗、救援数也有区别。[连续帧哈希](../evidence/battleFilm-f8ab5e8a/native-sha256.txt) · [浏览器操作与实机回传](../evidence/battleFilm-f8ab5e8a/web-checks.json)。

实施文件、模型与代表性证据的校验值汇总在 [交付清单](SHA256SUMS.txt)。
