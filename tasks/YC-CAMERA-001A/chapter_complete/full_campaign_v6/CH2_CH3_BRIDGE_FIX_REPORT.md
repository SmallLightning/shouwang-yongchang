# 第二至第三章转场与军队跨河修复

本地分支 `fix/v6-playtest`。验证环境为 Windows Dora SSR 1.10.2.10。

## 章节转场

玩家现有日志和修复前从序章启动的实机回归都抓到了 `RigidLocomotion.lua:26` 的 `attempt to index a nil value (local 'model')`。调用来自旧版 `CampaignWorld.lua:298`。第一章结算后，剧情进入第二章的 `alert` 阶段，巡逻兵开始活动。战斗资产更新后，`QualityVillage.citizen` 可返回持枪整模，模型在 `actor.model`。巡逻代码仍把旧代理的 `actor.body` 传给移动动画，并访问旧代理的 `actor.right`。第三章第 25 节点的工地守卫也会访问仅旧代理拥有的头部和手臂。

`CampaignWorld.lua` 现按模型类型更新巡逻动作。持枪整模使用项目已有的 `BattleCatalogModels.pose`，旧代理继续使用原动作。工地守卫只有使用旧代理时才控制分件姿态。修复前的证据在 [玩家日志](evidence/campaign-5171882b/result.log) 和 [原生复现栈](evidence/journey-b094ed12/result.log)。

Dora 原生回归从序章推进全部 32 个节点、18 波战斗。第二章三波战斗结算经确认后进入殉国追记、筑堡提议、第三章勘线、工地对话与防守、第四章巡城；第 4 至第 8 日的日历均完整播放，实测场景依次切换 `alert → works → raised → fort → modern`。随后新进程读取了第 20→21 和第 26→27 节点等断点，并恢复尾声与留驻家园存档。[全流程运行日志](evidence/journey-cd6bb0cf/journey.log) · [跨进程读档日志](evidence/reload-a2c29694/journey.log)

## 军队跨河

通过运行版地形逐段采样 `march.lua` 与 `FortMarch.lua` 的双向路线。旧路线中心线已经没有落在无桥水面上的点；旧队形使用出发区固定朝向展开，真实士兵脚点有 2,573 次落在无桥水面。修复后，三列纵队沿路线切线排列，后列沿同一条折线跟进。战斗地面约束阻止调动中的士兵踏入无桥水面，主石桥驻地的队列保持在栏杆内。筑堡后的六条涉西木桥桥头线路将转角移到桥端岸侧，并据实重算了 ETA 距离。主堡门 `4→1` 的四点近路及原 20.40H 调度距离保留。

| 原生采样 | 修复前 | 修复后 |
| --- | ---: | ---: |
| 阶段 | 4 | 5 |
| 双向路线用例 | 48 | 60 |
| 路线中心样点 | 226,882 | 261,104 |
| 中心线无桥落水 | 0 | 0 |
| 行军士兵脚点 | 1,109,280 | 1,244,064 |
| 行军士兵无桥落水 | 2,573 | 0 |

中心线每段按不超过 0.025H 采样。原生战斗状态机以 0.04 秒步长推进隔离行军，记录所有被测队伍的实际脚点。两张矩阵各 12 个有方向的防区组合，修复后覆盖 `open / alert / works / raised / fort`。返回预备区的三个方向用路表驱动，因为游戏调令只允许三个正式防区作为目的地。

40 个含主石桥全跨的路线用例均观察到士兵从桥面通过。独立行军用例里，部分从城墙站位出发或经过桥口的士兵在营队 ETA 结束前仍未经过两端桥面标记，共 112 次士兵与路线组合。表中脚点结论覆盖行军采样，逐兵准点到岗仍有缺口。

证据见 [修复前脚点](evidence/ch2-ch3-bridge/before/marching-allies.csv)、[修复后中心线](evidence/ch2-ch3-bridge/after/route-centers.csv)、[修复后士兵脚点](evidence/ch2-ch3-bridge/after/marching-allies.csv) 和 [逐例核验日志](evidence/ch2-ch3-bridge/after/checks.txt)。

## 本地复验

在 V6 目录执行以下命令启动独立的行军复验。游戏试玩入口为同目录 `run.ps1 -Mode chapter2`。

```powershell
powershell.exe -NoProfile -ExecutionPolicy Bypass -File .\scene_dressing\run-audit.ps1 -ChapterBridge
```

本次提交物局限于本地试玩副本中的剧情更新、行军、核验脚本和报告。UI、音频、立绘和 `V6Scene.lua` 战斗时布景碰撞排除经检查保留。
