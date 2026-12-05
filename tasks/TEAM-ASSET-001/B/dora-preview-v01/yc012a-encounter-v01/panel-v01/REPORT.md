# YC-012A 原调度面板与编队对应复验

2026-12-05 · TEAM-ASSET-001-B。在 D 盘隔离实例加载 `main` 的 `941f7d2aff16e2e1220f3275f335c1162150edbf` 中 262 个 YC-012A 运行文件。使用原地图、剧情状态、调度面板和战斗逻辑，试景中三队展示件用首轮 B 包弓、枪、盾角色与已有静态配装。原剧情状态依次推进到第 1 日校场演练。Dora 1.10.2.17 读取 224 个地图视觉项和 260 个静态碰撞体。 [运行对象和 SHA-256](PANEL_INPUTS.json) · [Dora 原始日志](DORA_PANEL.txt)

## 实际进入游戏的指挥缩放

完整 `Game.new` 将指挥初始缩放设为 **55**，日志也读回 55。相机模块单独初始化时的 18 已在此前报告中更名为隔离近景档。此次保留 55，初始取景中心选 `(93, 64)` 以覆盖演练区域，平移取景时仍使用同一档位。 [相机模块](https://github.com/SmallLightning/shouwang-yongchang/blob/941f7d2aff16e2e1220f3275f335c1162150edbf/tasks/YC-012A/camera.lua) · [游戏初始化](https://github.com/SmallLightning/shouwang-yongchang/blob/941f7d2aff16e2e1220f3275f335c1162150edbf/tasks/YC-012A/game.lua#L7-L17) · [此前近景试装](../REPORT.md)

## 面板和地图点选

测试程序调用原生 ImGui 绘制，再用包装函数让指定按钮返回激活，从而触发原面板回调。地图测试在探针中复现 `entry.lua` 的固定点击排除条件，并调用 Dora 原生射线与原 `ordersAt`。画面和状态是实机输出，输入是测试程序驱动。 [面板源](https://github.com/SmallLightning/shouwang-yongchang/blob/941f7d2aff16e2e1220f3275f335c1162150edbf/tasks/YC-012A/panel.lua#L51-L63) · [输入逻辑](https://github.com/SmallLightning/shouwang-yongchang/blob/941f7d2aff16e2e1220f3275f335c1162150edbf/tasks/YC-012A/entry.lua#L38-L45) · [实机探针](panel-probe.lua)

| 操作 | 结果 | 证据 |
| --- | --- | --- |
| 部署页选中枪队 | 面板标明兵种、人数及防区，选中指示移到枪队。 | [含面板原截图](full/B_SPEAR_BUTTON_FULL.tga) |
| 地图选弓队 | 取屏幕约 `(728,289)` 经引擎射线还原，输入通过原排除条件，选中弓队。 | [射线和状态读回](RESULTS.json) |
| 初始取景点选刀盾队 | 队中心约 `(265,172)` 落在面板下，原输入规则拦下地图点选。用面板按钮可选中该队。 | [含面板原截图](full/C_SHIELD_SELECTED_FULL.tga) · [对应世界原图](world/C_SHIELD_SELECTED.png) |
| 平移后地图选刀盾队 | 用原相机平移逻辑把刀盾队移到画面中心。屏幕 `(640,360)` 对应原路线槽位，地图点选成功。 | [平移后的完整截图](full/D_SHIELD_CENTERED_FULL.tga) |
| 下达调往主陆路 | 调度次数由 2 降到 1，刀盾队显示行军约 21.1 秒。开始本波后，状态推进 1.6 秒，编队画面已沿原路线移动。 | [下令截图](full/E_SHIELD_ORDERED_FULL.tga) · [交战截图](full/F_SHIELD_MOVING_FULL.tga) |

[完整场景对照图](PANEL_MAP_COMPARE.png)中的框圈用于标出队伍位置。切换弓、枪、刀盾三队选择时，三张世界原图逐像素一致。枪队和刀盾队的完整画面差异为 1,593 像素，落在面板按钮区内，地图上没有对应的选中提示。交战页的原面板换为防区压力及援护按钮。55 档下仅凭地图上的角色形状，仍难将远处编队与面板上的兵种对应起来。

下令后，原逻辑在测试时间 1.6 秒记录的路线进度为 3.920H。原 `Game:tick` 先更新视图再推进战斗状态，该张实拍的编队位置对应前一测试时点 1.5 秒、沿路线 3.675H。用 `march[3][1]` 复算与实拍读回一致。 [状态与截图核对](RESULTS.json) · [原游戏循环](https://github.com/SmallLightning/shouwang-yongchang/blob/941f7d2aff16e2e1220f3275f335c1162150edbf/tasks/YC-012A/game.lua#L140-L179)

## 复现和验收范围

1. `prepare-panel-trial.py <仓库> <新的 D 盘试景目录> <本地候选暂存目录>` 从固定 Git 对象提取游戏所需文件并附上首轮 B 包试件。
2. 在 D 盘的隔离 Dora 实例运行 `panel-probe.lua`，脚本路径指向实际试景目录。收集 6 张含面板的 `full` TGA、6 张 `world` PNG 和 `DORA_PANEL.txt`。
3. `verify-panel-trial.py <本目录> <试景目录>` 重建对照图，校验原始文件、输入规则、选择状态和行军路径。

本轮覆盖原部署页的兵种阅读、调队回调及地图点选的实际射线通路。地图远景辨识和面板选中状态的地图提示仍需设计与验收。正式角色挂件、实体鼠标操作和完整关卡流程仍按游戏线标准复验。

[地图队名提示试装](map-label-v01/REPORT.md)复用完整面板和原队列，在 55 档标明被面板挡住的选中队，在 105 档显示四支队伍编号并验证提示随原路线移动。正式标记仍由游戏线验收。
