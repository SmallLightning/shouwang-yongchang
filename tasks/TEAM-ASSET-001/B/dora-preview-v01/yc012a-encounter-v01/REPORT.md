# YC-012A 灰模编队接入试装

2026-12-05 · TEAM-ASSET-001-B。本轮在 Dora 1.10.2.17 的 D 盘隔离实例里对比原占位、直接替换、等高替换三种画面。测试复用 `main` 的提交 `941f7d2aff16e2e1220f3275f335c1162150edbf` 中 YC-012A 候选的战术视图、相机和分队逻辑。B 包人物取草稿 PR #20 的 `5094230a73f653a0e32413176f2a62206837d970` 装配 GLB。实际输入和 SHA-256 见 [INPUTS.json](INPUTS.json)。

## 游戏线对应点

- B 包 26 项均在 `main` 的规划表。团队灰模契约和 YC-012A 原契约当前各有 38 个 `byAsset` ID，两份均无 B 包 ID。弓、枪、刀盾三个角色的逻辑 W×H×D 仍为 TBD。可见的编队位置可以拿来试装，正式资产登记和替换规则待游戏线确认。 [B 包范围](https://github.com/SmallLightning/shouwang-yongchang/blob/941f7d2aff16e2e1220f3275f335c1162150edbf/tasks/TEAM-ASSET-001/B/ASSETS.md) · [团队契约](https://github.com/SmallLightning/shouwang-yongchang/blob/941f7d2aff16e2e1220f3275f335c1162150edbf/tasks/TEAM-ASSET-001/YC012A_TEAM_CONTRACT.json) · [原契约](https://github.com/SmallLightning/shouwang-yongchang/blob/941f7d2aff16e2e1220f3275f335c1162150edbf/tasks/YC-012A/ASSET_CONTRACT.json)
- 战术视图原来按队序使用 `pei`、`merchant`、`scout`、`de` 四个通用 GLB。对 1–3 队按原规则的弓队、枪队、刀盾队换入对应的 3D-SOL-001、002、003 候选，第 4 队继续用原 `de` 占位。每队用三名模型代表，人数另由原战斗状态记录。角色试装转向 180°。使用原战术编队、行军路线、指挥相机及 8 层地图几何。取景对象限于这些地图层和战术对象。 [战术视图](https://github.com/SmallLightning/shouwang-yongchang/blob/941f7d2aff16e2e1220f3275f335c1162150edbf/tasks/YC-012A/encounter_view.lua) · [相机](https://github.com/SmallLightning/shouwang-yongchang/blob/941f7d2aff16e2e1220f3275f335c1162150edbf/tasks/YC-012A/camera.lua) · [战斗状态](https://github.com/SmallLightning/shouwang-yongchang/blob/941f7d2aff16e2e1220f3275f335c1162150edbf/tasks/YC-012A/battle.lua)

## 宽高深和编队穿插

原占位三队均为 0.336×0.700×0.133H。直接替换沿用槽位的 0.7 倍，等高替换按 Dora 回读的模型局部高度设置均匀缩放，使展示高度与原占位相同。两种都保留原队内位置。表中横穿计数为该队三名角色中两两组合的三角表面严格横穿对数，使用日志的局部缩放、朝向和位置回放 GLB 默认姿势。

| 队伍 | 直接代入后 W×H×D，H | 横穿对数 | 等高后 W×H×D，H | 横穿对数 |
| --- | --- | ---: | --- | ---: |
| 弓队 | 0.569×1.520×0.374 | 53 | 0.262×0.700×0.172 | 0 |
| 枪队 | 0.556×1.518×0.304 | 0 | 0.257×0.700×0.140 | 0 |
| 刀盾队 | 0.599×1.553×0.326 | 340 | 0.270×0.700×0.147 | 0 |

等高版三个缩放系数分别为 `0.3223022`、`0.3227666` 和 `0.3154930`。试装按原 0.70H 视觉占位求得这些参数，正式兵种身高、碰撞和握点仍为另行确认的接口。横穿结果覆盖角色静态网格，没有加入手持物，也没有验证蒙皮步行动作、表面包含或连续碰撞。

## 同镜头实拍

每种画面有三队近景、编队全览和调动中的弓队，共 15 张。单队取 `Camera.new` 的初始化档位 `commandZoom=18` 并将中心置于该队位置。完整游戏的 `Game.new` 另将指挥初始档位设为 55。全览使用同一相机在其原支持范围内取 `commandZoom=105`。Dora 回调尺寸记作 1920×1080，落盘原图解码为 1280×720，像素证据使用落盘尺寸。

- [三队同机位对照](ENCOUNTER_COMPARE.png) · [等高全览原图](frames/OVERVIEW_MATCHED.png)
- 近景能区别三队的主要衣色。等高全览与原占位共 49 个像素发生变化。三队各自的变化落在约 5×6 像素的局部范围内，兵种细节仍难辨认。三种画面只替换角色本体，品类剪影还需在同镜头联检实际持具与游戏线确定的标识。见[弓队](frames/BOW_MATCHED.png)、[枪队](frames/SPEAR_MATCHED.png)、[刀盾队](frames/SHIELD_MATCHED.png)。
- 三套视图共用一次原战斗状态。弓队从第 1 防区调往第 2 防区，推进到 1.6 秒后，三套视图读回的弓队位置均为 `(88.6593857, 0.018, 55.2397537)`。该时点四队人数均为 6，命令数均由 2 降为 1，抵达剩余时间均为 16.967744 秒。本次调队只取原路线中的这个时点。 [调动原图](frames/MARCH_MATCHED.png) · [结果与原图哈希](RESULTS.json) · [Dora 日志](DORA_ENCOUNTER.txt)

## 复现和交付范围

1. `prepare-encounter.py <仓库> <新的 D 盘试景目录>` 从本地 Git 对象按固定提交导出并记录输入。两种替换试景由原视图 Lua 派生，仅对三队替换 GLB、试景转向和等高试景的缩放与脚底偏移插入代码，三种都额外记录读回值。
2. 以 `encounter-probe.lua` 进入该隔离 Dora 实例，将脚本中的 D 盘绝对路径指向所建试景目录。Dora 完成 15 张截图后退出。原图放到审阅目录的 `frames`，标准输出命名为 `DORA_ENCOUNTER.txt`。
3. `verify-encounter.py <仓库> <试景目录> <审阅目录>` 检查三种模式的队列位置、状态和 PNG，再复算 GLB 网格横穿与合图。

直接代入原缩放会放大角色，也会让弓队和刀盾队的静态角色网格横穿。等高方案通过这组角色本体的静态试装和调队对照，远景兵种辨识仍待复验。团队审图、正式挂具、资产登记、游戏线运行位置与最终验收仍按原流程确认。 [团队任务](https://github.com/SmallLightning/shouwang-yongchang/issues/2) · [送审草稿 PR #20](https://github.com/SmallLightning/shouwang-yongchang/pull/20)

[同地图持具复验](equipped-v01/REPORT.md)复用等高槽位试装三件原有装备。弓旋转 −15° 后消除静态同队横穿，原像素盲判在两档近景都只认出枪和盾。全览加装备只有 5 像素变化。

[完整调度面板复验](panel-v01/REPORT.md)确认游戏实际初始指挥缩放为 55。部署面板可显示兵种和调队状态。初始取景下刀盾队中心在面板后，经平移可从地图选中，选中箭头只在面板内显示。
